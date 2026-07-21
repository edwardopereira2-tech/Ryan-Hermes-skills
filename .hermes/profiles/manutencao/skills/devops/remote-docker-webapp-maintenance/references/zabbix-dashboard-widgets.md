# Zabbix 7 dashboard widget maintenance via Docker/MySQL

Use this reference when a user asks to adjust host membership in Zabbix dashboard widgets on a remote Docker-based Zabbix install and UI/API access is slower than a safe database edit.

## Context from a successful session

Task class: edit a Zabbix dashboard named like `Disponibilidade Física - Operação` where `tophosts` widgets hold monitored host lists.

Observed Zabbix schema:

- `dashboard(dashboardid, name, ...)`
- `dashboard_page(dashboard_pageid, dashboardid, name, ...)`
- `widget(widgetid, type, name, x, y, width, height, dashboard_pageid)`
- `widget_field(widget_fieldid, widgetid, type, name, value_hostid, ...)`
- Host membership in Top hosts widgets appears as `widget_field.name = hostids.N` with `value_hostid = <hostid>`.
- Host enabled/disabled is still controlled by `hosts.status` (`0` enabled/monitored, `1` disabled).

Example result from the session:

- Widget `Disponibilidade Física - TBS` had `widgetid=97465` and already contained `TBS_TW_15 DF` as `hostids.12`, but that host was disabled. Enabling required `UPDATE hosts SET status=0 WHERE hostid=10793`.
- Widget `Disponibilidade Física - PTMP/PTP` had `widgetid=97466`; removing `PTP_ JUSANTE P SHELTER DF` and `PTP_ SHELTER P JUSANTE DF` required deleting their `widget_field` host membership rows only, not disabling the hosts globally.

## Safe workflow

1. Discover containers and ports:

```bash
ssh <alias> 'docker ps --format "table {{.Names}}\t{{.Image}}\t{{.Ports}}"'
```

2. Locate Zabbix DB credentials from compose/env only as needed; do not print secrets in the final answer.

3. Inspect relevant dashboard/widgets:

```bash
ssh <alias> 'docker exec <mysql-container> mysql --default-character-set=utf8mb4 -u<db_user> -p"$DB_PASS" <db_name> -t -e "
SELECT d.dashboardid,d.name,dp.dashboard_pageid,dp.name page
FROM dashboard d JOIN dashboard_page dp USING(dashboardid)
WHERE d.name LIKE \"%Disponibilidade%\" OR dp.name LIKE \"%Disponibilidade%\";

SELECT w.widgetid,w.type,w.name,w.x,w.y,w.width,w.height,w.dashboard_pageid
FROM widget w
JOIN dashboard_page dp USING(dashboard_pageid)
JOIN dashboard d USING(dashboardid)
WHERE d.name=\"<dashboard name>\"
ORDER BY w.y,w.x;
"'
```

4. Inspect widget fields and map host IDs to host names:

```bash
ssh <alias> 'docker exec <mysql-container> mysql --default-character-set=utf8mb4 -u<db_user> -p"$DB_PASS" <db_name> -t -e "
SELECT widgetid,widget_fieldid,type,name,value_hostid
FROM widget_field
WHERE widgetid IN (<widget_ids>)
ORDER BY widgetid,name,widget_fieldid;

SELECT hostid,host,name,status
FROM hosts
WHERE hostid IN (<hostids>) OR host LIKE \"%<target>%\" OR name LIKE \"%<target>%\"
ORDER BY hostid;
"'
```

5. Back up the exact affected tables before editing. Avoid one `mysqldump --where` across multiple tables when the predicate references columns absent from some tables. Dump tables separately with table-specific `--where` clauses, and use `--no-tablespaces` if the DB user lacks PROCESS privilege:

```bash
ssh <alias> 'set -e
TS=$(date +%Y%m%d_%H%M%S)
DIR=/home/<user>/zabbix_backup_dash_$TS
mkdir -p "$DIR"
docker exec <mysql-container> mysqldump --no-tablespaces -u<db_user> -p"$DB_PASS" <db_name> widget --where="widgetid IN (<widget_ids>)" > "$DIR/widget.sql"
docker exec <mysql-container> mysqldump --no-tablespaces -u<db_user> -p"$DB_PASS" <db_name> widget_field --where="widgetid IN (<widget_ids>)" > "$DIR/widget_field.sql"
docker exec <mysql-container> mysqldump --no-tablespaces -u<db_user> -p"$DB_PASS" <db_name> hosts --where="hostid IN (<affected_hostids>)" > "$DIR/hosts.sql"
echo "$DIR"
'
```

6. Apply the minimal change:

- To add a host that is already present but disabled: enable the host with `hosts.status=0`.
- To remove a host from one widget only: delete matching `widget_field` rows for that `widgetid` and `value_hostid`; do not disable the host unless explicitly asked.
- To add a missing host to a Top hosts widget: insert a new `widget_field` row with `type=3`, `name='hostids.<next_index>'`, and `value_hostid=<hostid>`. Check `ids` / current max IDs first and follow the local Zabbix ID allocation pattern.

7. Reload Zabbix server config cache after DB-backed config changes:

```bash
ssh <alias> 'docker exec <zabbix-server-container> zabbix_server -R config_cache_reload 2>&1 || true'
```

8. Verify with SQL, not just a UI assumption:

```bash
ssh <alias> 'docker exec <mysql-container> mysql --default-character-set=utf8mb4 -u<db_user> -p"$DB_PASS" <db_name> -t -e "
SELECT w.name AS widget,wf.name AS field,h.hostid,h.host,h.status
FROM widget w
JOIN widget_field wf ON wf.widgetid=w.widgetid
JOIN hosts h ON h.hostid=wf.value_hostid
WHERE w.widgetid IN (<widget_ids>) AND wf.name LIKE \"hostids.%\"
ORDER BY w.widgetid, CAST(SUBSTRING_INDEX(wf.name,\".\",-1) AS UNSIGNED);
"'
```

## Pitfalls

- `mysqldump --where` is applied per table. A predicate with `hostid` fails on `widget` because `widget` has no `hostid` column; dump affected tables separately.
- If `mysqldump` reports lack of PROCESS privilege for tablespaces, add `--no-tablespaces`.
- MySQL CLI may print password warnings; do not surface raw passwords in final answers.
- Host already listed in a widget may still not be monitored if `hosts.status=1`.
- Removing a host from a widget is different from disabling/deleting the host globally.
