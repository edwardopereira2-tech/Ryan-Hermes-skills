# Zabbix performance: Radwin external script overload

Use this when a Zabbix server is slow and logs show Radwin/API, external script, SNMP, preprocessing, or MySQL pressure.

## Symptoms observed

- Zabbix frontend may answer quickly, but dashboards/latest data are slow.
- `zabbix-server` and `zabbix-db` consume high CPU.
- Zabbix logs show many lines like:
  - `Failed to execute command "/usr/lib/zabbix/externalscripts/radwin_hsu_monitor.sh ...": Timeout while executing a shell script.`
  - `Radwin API error: TypeError: cannot read property 'data' of null`
  - `SNMP error: (noSuchName) There is no such variable name in this MIB.`
  - `Value of type "string" is not suitable for value type "Numeric ..."`
- `preprocessing manager` has queued values.
- Housekeeper may delete large history/trends batches and add I/O pressure.

## Safe diagnosis pattern

1. Check server/container pressure without changing anything:

```bash
docker stats --no-stream
ps -eo pid,ppid,comm,%cpu,%mem,etime,args --sort=-%cpu | head -30
```

2. Parse recent Zabbix logs for external-script and SNMP hotspots:

```bash
docker logs --since=2h zabbix-server 2>&1 \
  | egrep -i 'radwin_hsu_monitor|SNMP agent item|Radwin API error|Value of type|preprocessing|housekeeper|timeout' \
  | tail -300
```

3. Query affected item counts from MySQL/MariaDB, redacting credentials in output:

```sql
SELECT 'COUNTS', 'enabled_hosts', COUNT(*) FROM hosts WHERE status=0;
SELECT 'COUNTS', 'enabled_items', COUNT(*)
FROM items i JOIN hosts h ON h.hostid=i.hostid
WHERE h.status=0 AND i.status=0;
SELECT 'COUNTS', 'unsupported_items', COUNT(*)
FROM item_rtdata r JOIN items i ON i.itemid=r.itemid JOIN hosts h ON h.hostid=i.hostid
WHERE h.status=0 AND i.status=0 AND r.state=1;
```

4. Rank templates by inherited load:

```sql
SELECT t.host template_host, t.name template_name,
       COUNT(DISTINCT h.hostid) linked_hosts,
       COUNT(i.itemid) inherited_enabled_items,
       SUM(r.state=1) inherited_unsupported_items
FROM hosts t
JOIN items ti ON ti.hostid=t.hostid
JOIN items i ON i.templateid=ti.itemid AND i.status=0
JOIN hosts h ON h.hostid=i.hostid AND h.status=0
LEFT JOIN item_rtdata r ON r.itemid=i.itemid
WHERE t.status=3
GROUP BY t.hostid,t.host,t.name
ORDER BY inherited_enabled_items DESC
LIMIT 50;
```

## Radwin master item pitfall

If this key exists with `delay='1s'`, it can overload Zabbix badly when radios/API targets timeout:

```text
radwin_hsu_monitor.sh[{HOST.CONN},{$RADWIN.WEB.USER},{$RADWIN.WEB.PASSWORD}]
```

This item usually acts as a **master item** collecting Radwin/HSU monitor data via external script/API; dependent items derive throughput, modulation, RSSI, capacity, etc. A 1-second interval across many hosts can create hundreds of timeouts per hour and tie up pollers.

## Safe mitigation pattern: change delay 1s -> 60s

Only do this after reading current state and creating a targeted backup. Prefer API if available; if working directly in DB, reload Zabbix config cache afterward.

```bash
KEY='radwin_hsu_monitor.sh[{HOST.CONN},{$RADWIN.WEB.USER},{$RADWIN.WEB.PASSWORD}]'
TS=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR=/home/cbmtech/zabbix-backups
mkdir -p "$BACKUP_DIR"

# Targeted backup of affected item rows.
docker exec zabbix-db sh -lc 'mysqldump -u"$MYSQL_USER" -p"$MYSQL_PASSWORD" "$MYSQL_DATABASE" items --where="key_=\"radwin_hsu_monitor.sh[{HOST.CONN},{\$RADWIN.WEB.USER},{\$RADWIN.WEB.PASSWORD}]\""' \
  > "$BACKUP_DIR/items-radwin-hsu-monitor-before-delay-60s-$TS.sql"
chmod 600 "$BACKUP_DIR/items-radwin-hsu-monitor-before-delay-60s-$TS.sql"

# Verify before.
docker exec zabbix-db sh -lc 'mysql -N -B -u"$MYSQL_USER" -p"$MYSQL_PASSWORD" "$MYSQL_DATABASE" -e "SELECT delay, COUNT(*) FROM items WHERE key_=\"radwin_hsu_monitor.sh[{HOST.CONN},{\$RADWIN.WEB.USER},{\$RADWIN.WEB.PASSWORD}]\" GROUP BY delay;"'

# Apply only rows currently at 1s.
docker exec zabbix-db sh -lc 'mysql -N -B -u"$MYSQL_USER" -p"$MYSQL_PASSWORD" "$MYSQL_DATABASE" -e "UPDATE items SET delay=\"60s\" WHERE key_=\"radwin_hsu_monitor.sh[{HOST.CONN},{\$RADWIN.WEB.USER},{\$RADWIN.WEB.PASSWORD}]\" AND delay=\"1s\"; SELECT ROW_COUNT();"'

# Reload config cache.
docker exec zabbix-server zabbix_server -R config_cache_reload

# Verify after.
docker exec zabbix-db sh -lc 'mysql -N -B -u"$MYSQL_USER" -p"$MYSQL_PASSWORD" "$MYSQL_DATABASE" -e "SELECT delay, COUNT(*) FROM items WHERE key_=\"radwin_hsu_monitor.sh[{HOST.CONN},{\$RADWIN.WEB.USER},{\$RADWIN.WEB.PASSWORD}]\" GROUP BY delay;"'
```

Expected result: affected rows move from `delay_1s` to `delay_60s`, reducing script execution pressure by roughly 60x. Wait 15-30 minutes before judging log improvement because old queued/recent executions may still appear briefly.

## What to report

- What the master item does, in plain language.
- Number of rows/items changed.
- Before/after delay counts.
- Backup path.
- Whether `config_cache_reload` succeeded.
- Recent timeout count after a waiting window.

## Follow-up priorities

1. Investigate Radwin API targets with repeated timeouts.
2. Fix unsupported OIDs/noSuchName by model-specific templates or disabling invalid items.
3. Fix value type mismatches like numeric unsigned items receiving `-1`, `-2`, or `NaN`.
4. Review templates with high inherited item counts and unsupported ratios.
