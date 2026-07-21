# Zabbix performance diagnosis workflow

Use this when the user says Zabbix is slow, dashboards are slow, latest data is slow, or polling is delayed.

## Goal

Separate frontend latency from backend collection/database pressure. Do **read-only** checks first; do not tune pollers, housekeeping, DB settings, or templates until evidence identifies the bottleneck.

## Quick read-only checklist

1. Confirm where Zabbix runs: Docker containers, systemd services, exposed ports.
2. Measure basic host health:
   - `uptime`
   - `free -h`
   - `df -h`
   - `ps -eo pid,ppid,comm,%cpu,%mem,etime,args --sort=-%cpu | head -30`
3. If Docker is used:
   - `docker ps --format 'table {{.Names}}\t{{.Image}}\t{{.Status}}\t{{.Ports}}'`
   - `docker stats --no-stream --format 'table {{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}\t{{.MemPerc}}\t{{.NetIO}}\t{{.BlockIO}}\t{{.PIDs}}'`
4. Test frontend baseline from the Zabbix server and from the operator workstation:
   - `curl -sk -o /dev/null -w 'zabbix_web %{http_code} %{time_total}\n' --max-time 10 http://127.0.0.1:8080`
   - `curl -sk -o /dev/null -w 'grafana %{http_code} %{time_total}\n' --max-time 10 http://127.0.0.1:3000/api/health`
5. Read Zabbix server process states:
   - `docker exec zabbix-server sh -lc "ps -eo args | grep '/usr/sbin/zabbix_server:' | grep -v grep | sed 's/.*zabbix_server: //' | sort"`
6. Count noisy log classes over a recent window:
   - external script timeouts
   - SNMP item failures / temporarily disabled interfaces
   - Radwin/API collector errors
   - active check unknown host messages
   - value type mismatch errors
7. Query DB health and scale:
   - DB version
   - `Threads_running`, `Slow_queries`, `Innodb_row_lock%`, `max_connections`
   - enabled item count
   - unsupported item count
   - enabled hosts
   - history rows generated in the last hour

## MySQL examples

Inside the DB container:

```bash
mysql -N -u"$MYSQL_USER" -p"$MYSQL_PASSWORD" "$MYSQL_DATABASE" -e '
SELECT CONCAT("DB_VERSION\t", mandatory) FROM dbversion LIMIT 1;
SHOW GLOBAL STATUS LIKE "Threads_running";
SHOW GLOBAL STATUS LIKE "Slow_queries";
SHOW GLOBAL STATUS LIKE "Innodb_row_lock%";
SHOW GLOBAL VARIABLES LIKE "max_connections";
SELECT "items_enabled", COUNT(*) FROM items WHERE status=0;
SELECT "unsupported_items", COUNT(*) FROM item_rtdata WHERE state=1;
SELECT "hosts_enabled", COUNT(*) FROM hosts WHERE status=0;
SELECT "history_uint_1h", COUNT(*) FROM history_uint WHERE clock > UNIX_TIMESTAMP()-3600;
SELECT "history_1h", COUNT(*) FROM history WHERE clock > UNIX_TIMESTAMP()-3600;
SELECT "top_unsupported_error", LEFT(error,160), COUNT(*)
FROM item_rtdata
WHERE state=1 AND error<>""
GROUP BY LEFT(error,160)
ORDER BY COUNT(*) DESC
LIMIT 10;
SELECT "top_enabled_item_types", type, COUNT(*)
FROM items
WHERE status=0
GROUP BY type
ORDER BY COUNT(*) DESC
LIMIT 20;
'
```

## Log counting pattern

```bash
docker logs --since=30m zabbix-server 2>&1 | awk '
/Failed to execute command .*radwin_hsu_monitor/ {ext++}
/SNMP agent item/ && /failed/ {snmp++}
/temporarily disabling SNMP/ {snmpdisable++}
/resuming SNMP/ {snmpresume++}
/Radwin API error/ {api++}
/cannot send list of active checks/ {active++}
/Value of type/ {valuetype++}
END {
  print "external_script_timeouts",ext+0;
  print "snmp_item_failures",snmp+0;
  print "snmp_temporarily_disabled",snmpdisable+0;
  print "snmp_resumed",snmpresume+0;
  print "radwin_api_errors",api+0;
  print "active_check_unknown_host",active+0;
  print "value_type_errors",valuetype+0;
}'
```

Top noisy hosts:

```bash
docker logs --since=30m zabbix-server 2>&1 \
  | sed -n 's/.*host "\([^"]*\)".*/\1/p' \
  | sort | uniq -c | sort -nr | head -20
```

## Interpretation guide

| Evidence | Likely cause | First action |
|---|---|---|
| Frontend root/API health fast, dashboards slow | Backend query/history load, not basic network/frontend | Inspect dashboard time range, item count, history volume, DB slow queries |
| Many `Failed to execute command ... Timeout while executing a shell script` | External checks blocking pollers | Convert per-item scripts to collector + trapper, increase interval, reduce scope, set sane timeout |
| Many SNMP failures / temporary disable/resume | Device/network/SNMP timeout pressure | Identify top hosts, test latency/packet loss, reduce SNMP item frequency, tune timeout/pollers only after pruning |
| Preprocessing queue thousands | Too many dependent/preprocessed values or bad input | Find noisy templates/items, fix bad preprocessing/type mismatches, reduce input volume |
| `Value of type string is not suitable for Numeric` | Wrong item value type or bad preprocessing | Convert/discard invalid values; use text item/value mapping when appropriate |
| Housekeeper deletes millions and runs for minutes | Retention/history volume too high | Shorten history for high-frequency items, keep trends, consider partitioning/TimescaleDB/Postgres for scale |
| MySQL CPU high with high history rows/hour | DB ingest/query pressure | Reduce item count/frequency before tuning DB; review retention and indexes |

## Reporting pattern

Report findings as:

1. **Resumo direto** — main suspected bottleneck.
2. **Evidence** — CPU/RAM/disk, container stats, log counts, DB counts, frontend latency.
3. **What is not the bottleneck** — e.g. frontend root responds fast.
4. **Prioritized remediation** — order by highest impact and lowest risk.

Avoid changing production Zabbix configs in the diagnostic pass unless the user explicitly authorizes it.
