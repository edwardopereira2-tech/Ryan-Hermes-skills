# Zabbix performance cleanup patterns: Radwin, Cisco switches, Grafana

Use this when a Zabbix/Grafana stack is slow and prior diagnostics show high `unsupported` counts, external script timeouts, SNMP `No Such Instance`/`noSuchName`, preprocessing queue growth, or Grafana query spikes.

## Safety model

- Prefer read-only evidence first: Docker stats/logs, Zabbix logs, MySQL counts, unsupported item grouping, template/host rankings.
- Before changing Zabbix DB rows directly, create narrow backups with `mysqldump ... --where="itemid IN (...)"` for affected `items` and/or `item_preproc` rows.
- After DB edits, reload config cache:
  ```bash
  docker exec zabbix-server zabbix_server -R config_cache_reload
  ```
- Validate with SQL counts after every change.
- Redact credentials from external script log lines; do not print `.env` secrets.

## Core status collection

Useful high-signal checks:

```bash
# System/container health
uptime; free -h; df -h
docker ps --format 'table {{.Names}}\t{{.Image}}\t{{.Status}}\t{{.Ports}}'
timeout 12 docker stats --no-stream --format 'table {{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}\t{{.MemPerc}}\t{{.NetIO}}\t{{.BlockIO}}'

# Frontend/API health
curl -sk -o /dev/null -w 'zabbix http=%{http_code} time=%{time_total}\n' http://127.0.0.1:8080
curl -sk -o /dev/null -w 'grafana http=%{http_code} time=%{time_total}\n' http://127.0.0.1:3000/api/health

# Runtime signals
docker logs --since=30m zabbix-server 2>&1 | egrep 'poller|preprocessing|housekeeper|slow query|timeout|unsupported|forced reloading'
docker logs --since=30m grafana 2>&1 | egrep -i 'error|warn|slow|query|zabbix|datasource|plugin|timeout'
```

## MySQL read-only ranking queries

```sql
SELECT 'COUNTS','hosts_enabled',COUNT(*) FROM hosts WHERE status=0 AND flags IN (0,4)
UNION ALL SELECT 'COUNTS','items_enabled',COUNT(*) FROM items i JOIN hosts h ON h.hostid=i.hostid WHERE h.status=0 AND i.status=0
UNION ALL SELECT 'COUNTS','items_disabled',COUNT(*) FROM items i JOIN hosts h ON h.hostid=i.hostid WHERE h.status=0 AND i.status=1
UNION ALL SELECT 'COUNTS','unsupported_enabled_items',COUNT(*) FROM items i JOIN hosts h ON h.hostid=i.hostid JOIN item_rtdata r ON r.itemid=i.itemid WHERE h.status=0 AND i.status=0 AND r.state=1;

SELECT 'UNSUPPORTED_BY_ERROR', LEFT(r.error,180), COUNT(*)
FROM item_rtdata r JOIN items i ON i.itemid=r.itemid JOIN hosts h ON h.hostid=i.hostid
WHERE h.status=0 AND i.status=0 AND r.state=1
GROUP BY LEFT(r.error,180) ORDER BY COUNT(*) DESC LIMIT 25;

SELECT 'HOSTS_UNSUPPORTED_TOP', h.host,h.name,COUNT(*) unsupported
FROM item_rtdata r JOIN items i ON i.itemid=r.itemid JOIN hosts h ON h.hostid=i.hostid
WHERE h.status=0 AND i.status=0 AND r.state=1
GROUP BY h.hostid,h.host,h.name ORDER BY unsupported DESC LIMIT 25;

SELECT 'TEMPLATE_LOAD_TOP', t.host,t.name,COUNT(DISTINCT h.hostid) hosts,
       COUNT(di.itemid) inherited_enabled,
       SUM(CASE WHEN r.state=1 THEN 1 ELSE 0 END) unsupported
FROM hosts t JOIN items ti ON ti.hostid=t.hostid JOIN items di ON di.templateid=ti.itemid JOIN hosts h ON h.hostid=di.hostid LEFT JOIN item_rtdata r ON r.itemid=di.itemid
WHERE t.status=3 AND h.status=0 AND di.status=0
GROUP BY t.hostid,t.host,t.name ORDER BY inherited_enabled DESC LIMIT 20;
```

## Radwin external-script/API cleanup

Symptoms:

- `radwin_hsu_monitor.sh` timeouts in logs.
- Master item delay too aggressive (e.g. `1s`).
- Dependent items become unsupported with invalid JSON, `TypeError`, `NaN`, or “múltiplos links encontrados”.

Safe sequence:

1. Find master item by key:
   ```sql
   SELECT i.itemid,h.host,i.name,i.key_,i.type,i.delay,i.status,COALESCE(r.state,''),LEFT(COALESCE(r.error,''),180)
   FROM items i JOIN hosts h ON h.hostid=i.hostid LEFT JOIN item_rtdata r ON r.itemid=i.itemid
   WHERE i.key_='radwin_hsu_monitor.sh[{HOST.CONN},{$RADWIN.WEB.USER},{$RADWIN.WEB.PASSWORD}]'
   ORDER BY h.host;
   ```
2. Backup affected `items` rows.
3. Change the master item and inherited rows from `1s` to `60s` if the script is generating timeout load:
   ```sql
   UPDATE items
   SET delay='60s'
   WHERE key_='radwin_hsu_monitor.sh[{HOST.CONN},{$RADWIN.WEB.USER},{$RADWIN.WEB.PASSWORD}]'
     AND delay='1s';
   ```
4. For TBS dependent items (`radwin.capacity.*`, `radwin.modulation.*`, `radwin.throughput.*`, `radwin.rssi.hsuview.*`), prefer `item_preproc.error_handler=1` (discard value on preprocessing error) rather than letting invalid API/JSON responses keep items unsupported:
   ```sql
   UPDATE item_preproc
   SET error_handler=1, error_handler_params=''
   WHERE itemid IN (...template dependent itemids + inherited itemids...)
     AND error_handler<>1;
   ```
5. If many template items are still at `1s`/`2s`/`5s`, reduce non-critical intervals to `30s` first. Validate again after several collection cycles.

Important: if unsupported counts persist immediately after changing preprocessing, do not assume the change failed. Zabbix may keep the old unsupported state until new valid/discarded data cycles occur; if the master still returns invalid JSON, dependents may not have fresh values.

## Cisco switch unsupported cleanup

Symptoms:

- Unsupported concentrated in a few large Cisco switches.
- Errors: `No Such Instance`, `noSuchName`, or `Cannot find index of ... Receive/Transmit Power Sensor`.
- Calculated `net.if.util.*` items fail because base `net.if.in/out` is unsupported.

Safe host-level cleanup for production switches:

1. Target only hosts already identified as high-noise.
2. Create `host_disable_items` for active items with permanent errors:
   ```sql
   SELECT DISTINCT i.itemid
   FROM hosts h JOIN items i ON i.hostid=h.hostid JOIN item_rtdata r ON r.itemid=i.itemid
   WHERE h.status=0 AND i.status=0 AND r.state=1
     AND h.host IN ('Switch COR','Switch BSS','SW-CCT Host BSS BAR','SW BSS-FOX')
     AND (r.error LIKE '%No Such Instance%' OR r.error LIKE '%noSuchName%' OR r.error LIKE '%Cannot find index%');
   ```
3. Also include calculated dependents that are only broken because base traffic items are unsupported:
   ```sql
   SELECT DISTINCT i.itemid
   FROM hosts h JOIN items i ON i.hostid=h.hostid JOIN item_rtdata r ON r.itemid=i.itemid
   WHERE h.status=0 AND i.status=0 AND r.state=1
     AND r.error LIKE '%Cannot evaluate function: item%not supported%'
     AND (i.key_ LIKE 'net.if.util.%' OR i.type=15);
   ```
4. Backup those `items` rows, disable with `UPDATE items SET status=1 WHERE itemid IN (...)`, reload config cache, then validate that permanent unsupported count reaches 0.

Template-level follow-up:

- If `Cisco Switch by Eduardo Pereira` creates SFP RX/TX sensors on ports without optical sensors, disable or fix the prototypes/items:
  - `cisco.sensor.value.rx[{#PORT}]`
  - `cisco.sensor.value.tx[{#PORT}]`
- Prefer LLD filters long-term so invalid VLAN/StackPort/SFP items are not recreated.

## Grafana interpretation

- `/api/health` fast and empty recent Grafana error logs mean Grafana service is healthy.
- High Grafana CPU with healthy logs usually means a heavy dashboard/query/range/refresh, not a Grafana daemon fault.
- Next step is dashboard-specific query inspection rather than restarting Grafana.

## Reporting style

Summarize before/after counts and specific changes:

- total unsupported before/after;
- top affected hosts/templates;
- backup paths;
- exact `changed_rows`;
- config-cache reload result;
- remaining bottleneck and next action.
