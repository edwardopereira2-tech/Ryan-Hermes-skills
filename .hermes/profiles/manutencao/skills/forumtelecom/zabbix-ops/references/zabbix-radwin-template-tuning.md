# Radwin TBS/TMU template tuning for Zabbix slowness

Use when Radwin TBS/TMU templates create high Zabbix load through 1s/2s polling, external-script/API failures, SNMP `noSuchName`/`No Such Instance`, or dependent items becoming unsupported from invalid JSON/NaN values.

## Safe workflow

1. **Read before write**: collect counts by template, inherited enabled/disabled items, unsupported inherited items, fast delays, and top `item_rtdata.error` patterns.
2. **Scope narrowly**: separate:
   - Radwin OID/return-value cleanup (`radwin.*`, `rss.hbs.*`, `suconnected`, `uas.errors`) from generic switch/interface LLD items.
   - Template-level delay tuning from host-specific disabling.
   - Master/API issues from dependent-item preprocessing issues.
3. **Backup before mutation**: use targeted `mysqldump` of `items` and/or `item_preproc` rows selected by `itemid` before any direct DB update.
4. **Apply minimal reversible change**:
   - First reduce aggressive delays (`1s`, `2s`, `5s`, `10s`, `15s`) to `30s` or `60s` on template items and inherited items when immediate relief is needed.
   - For TBS API dependent items, set preprocessing failure handling to discard value instead of unsupported when the upstream API returns text/invalid JSON.
5. **Reload and validate**: run `zabbix_server -R config_cache_reload`, then verify delay counts, `item_preproc.error_handler`, and remaining enabled unsupported items.

## Useful SQL patterns

### Find Radwin TBS/TMU template summary

```sql
SELECT t.hostid,t.host,t.name,
       COUNT(ti.itemid) template_items,
       SUM(ti.status=0) template_items_enabled,
       SUM(ti.status=1) template_items_disabled,
       COUNT(di.itemid) inherited_items,
       SUM(di.status=0) inherited_enabled,
       SUM(di.status=1) inherited_disabled,
       SUM(di.status=0 AND r.state=1) inherited_enabled_unsupported
FROM hosts t
LEFT JOIN items ti ON ti.hostid=t.hostid
LEFT JOIN items di ON di.templateid=ti.itemid
LEFT JOIN hosts dh ON dh.hostid=di.hostid AND dh.status=0
LEFT JOIN item_rtdata r ON r.itemid=di.itemid
WHERE t.status=3
  AND t.host IN ('Radwin TBS SNMP Template Eduardo Pereira','Radwin TMU SNMP Template Eduardo Pereira')
GROUP BY t.hostid,t.host,t.name;
```

### Identify fast template items

```sql
SELECT t.host template, ti.itemid, ti.name, ti.key_, ti.type, ti.value_type, ti.delay, ti.status,
       COUNT(di.itemid) inherited_total,
       SUM(di.status=0) inherited_enabled,
       SUM(di.status=0 AND r.state=1) enabled_unsupported
FROM hosts t
JOIN items ti ON ti.hostid=t.hostid
LEFT JOIN items di ON di.templateid=ti.itemid
LEFT JOIN item_rtdata r ON r.itemid=di.itemid
WHERE t.status=3
  AND t.host IN ('Radwin TBS SNMP Template Eduardo Pereira','Radwin TMU SNMP Template Eduardo Pereira')
  AND ti.status=0
  AND ti.delay IN ('1s','2s','5s','10s','15s','30s')
GROUP BY t.host,ti.itemid,ti.name,ti.key_,ti.type,ti.value_type,ti.delay,ti.status
ORDER BY FIELD(ti.delay,'1s','2s','5s','10s','15s','30s'), enabled_unsupported DESC, inherited_enabled DESC, ti.name;
```

### Disable only Radwin items with impossible OID/return values

Use only after listing and excluding generic switch/interface LLD noise.

```sql
SELECT i.itemid,h.host,i.name,i.key_,i.type,i.value_type,i.delay,i.status,
CASE
 WHEN r.error LIKE '%No Such Instance%' OR r.error LIKE '%noSuchName%' THEN 'OID inexistente'
 WHEN r.error LIKE '%Value of type "string"%' OR r.error LIKE '%NaN%' THEN 'Retorno inválido'
 ELSE 'Outro'
END problem_type,
LEFT(r.error,220) error
FROM item_rtdata r
JOIN items i ON i.itemid=r.itemid
JOIN hosts h ON h.hostid=i.hostid
WHERE h.status=0 AND i.status=0 AND r.state=1
  AND (i.key_ LIKE '%radwin%' OR i.name LIKE '%Radwin%' OR i.key_ LIKE '%rss.hbs.%' OR i.key_='suconnected' OR i.key_='uas.errors')
  AND (r.error LIKE '%No Such Instance%' OR r.error LIKE '%noSuchName%' OR r.error LIKE '%Value of type "string"%' OR r.error LIKE '%NaN%')
ORDER BY problem_type,h.host,i.name;
```

Then backup selected `itemid`s and update:

```sql
UPDATE items SET status=1 WHERE itemid IN (<ids>) AND status=0;
```

### Reduce fast Radwin template + inherited items to 30s

MySQL temporary table pitfall: do **not** use the same temp table twice in a `UNION` query (`Can't reopen table`). Create from template rows, then `INSERT` inherited rows.

```sql
DROP TEMPORARY TABLE IF EXISTS radwin_tpl;
CREATE TEMPORARY TABLE radwin_tpl AS
SELECT hostid,host FROM hosts
WHERE status=3
  AND host IN ('Radwin TBS SNMP Template Eduardo Pereira','Radwin TMU SNMP Template Eduardo Pereira');

DROP TEMPORARY TABLE IF EXISTS fast_template_items;
CREATE TEMPORARY TABLE fast_template_items AS
SELECT ti.itemid, ti.key_, ti.name, ti.delay, t.host template
FROM items ti JOIN radwin_tpl t ON t.hostid=ti.hostid
WHERE ti.status=0 AND ti.delay IN ('1s','2s','5s','10s','15s');

DROP TEMPORARY TABLE IF EXISTS fast_all_items;
CREATE TEMPORARY TABLE fast_all_items AS
SELECT itemid FROM fast_template_items;
INSERT INTO fast_all_items
SELECT di.itemid FROM items di JOIN fast_template_items f ON f.itemid=di.templateid;

UPDATE items SET delay='30s'
WHERE itemid IN (SELECT itemid FROM fast_all_items);
```

### Prevent TBS API dependents from becoming unsupported on bad JSON

For Zabbix preprocessing, `item_preproc.error_handler=1` means **discard value on preprocessing error**. Use for dependent items that parse Radwin TBS API/master output and should skip bad samples instead of becoming unsupported.

```sql
DROP TEMPORARY TABLE IF EXISTS tbs_dep_template_items;
CREATE TEMPORARY TABLE tbs_dep_template_items AS
SELECT ti.itemid,ti.key_,ti.name
FROM items ti JOIN radwin_tpl t ON t.hostid=ti.hostid
WHERE t.host='Radwin TBS SNMP Template Eduardo Pereira'
  AND ti.status=0
  AND (
    ti.key_ LIKE 'radwin.capacity.%'
    OR ti.key_ LIKE 'radwin.modulation.%'
    OR ti.key_ LIKE 'radwin.throughput.%'
    OR ti.key_ LIKE 'radwin.rssi.hsuview.%'
  );

DROP TEMPORARY TABLE IF EXISTS tbs_dep_all_items;
CREATE TEMPORARY TABLE tbs_dep_all_items AS
SELECT itemid FROM tbs_dep_template_items;
INSERT INTO tbs_dep_all_items
SELECT di.itemid FROM items di JOIN tbs_dep_template_items f ON f.itemid=di.templateid;

UPDATE item_preproc
SET error_handler=1, error_handler_params=''
WHERE itemid IN (SELECT itemid FROM tbs_dep_all_items)
  AND error_handler<>1;
```

## Validation

```sql
-- no selected fast template items should remain under 30s
SELECT t.host, ti.delay, COUNT(*)
FROM items ti JOIN radwin_tpl t ON t.hostid=ti.hostid
WHERE ti.status=0 AND ti.delay IN ('1s','2s','5s','10s','15s')
GROUP BY t.host,ti.delay;

-- TBS API dependents should all use error_handler=1
SELECT ip.error_handler, COUNT(*)
FROM item_preproc ip
WHERE ip.itemid IN (SELECT itemid FROM tbs_dep_all_items)
GROUP BY ip.error_handler;
```

Always report backup paths, changed row counts, cache reload result, and remaining unsupported counts. Note that `item_rtdata.state` may take several collection cycles to clear even after preprocessing changes; structural validation of delays/preprocessing can succeed before runtime unsupported counts drop.