# Zabbix SNMP template cleanup/audit workflow

Use this when a user asks to reduce SNMP requests by finding duplicate, broken, or low-value items in a Zabbix template.

## Durable lessons

- Separate “visual cleanup” from “request reduction”. Dependent items (`type=18`) do not generate direct SNMP requests; removing them may declutter history/graphs but does not reduce SNMP polling load.
- Count direct SNMP load from enabled SNMP agent items/prototypes inherited by real hosts, not only from the template row count. A template with 46 direct SNMP items across 31 hosts can become 1,000+ active inherited polling items.
- Zabbix template changes may not immediately propagate to inherited items when editing the DB directly. If using DB updates, update both:
  - template `items` rows, and
  - inherited host `items` rows where `hi.templateid = ti.itemid`.
  Then reload config cache.
- Prefer disabling first over deleting. Disabling is reversible and safer for operational monitoring.
- Do not reduce intervals for coordinates if a dashboard/map depends on near-real-time location. Treat latitude/longitude/satellite metrics as operational if the user says the map uses them.
- Static inventory data such as model, firmware, serial, sysDescr, sysContact, sysLocation, and sysName usually belongs at `24h` or inventory, not 1m/15m.
- A direct SNMP item with `noSuchName`/`No Such Object` across most inherited hosts is a strong disable candidate, especially when the OID branch belongs to another vendor/equipment family.
- LLD interface discovery and its prototypes can multiply request load heavily. Only keep them when port-level graphs/status are actually used.

## Audit categories to present to the user

Use clear action labels:

- `MANTER` — operational metric still needed.
- `MANTER MASTER` — raw/compressed master item that feeds dependents and reduces multiple polls.
- `MANTER DEPENDENTE` — dependent item; no direct SNMP request.
- `DESABILITAR` — broken/noSuchName/duplicate/unneeded direct SNMP.
- `ALTERAR INTERVALO` — useful metric but too frequent.
- `INVENTÁRIO` — static data; move to 24h or inventory.
- `REVISAR LLD` — discovery/prototype block that may explode request volume.

## SQL patterns

Use `docker exec -i` when piping SQL into a MySQL container. Without `-i`, stdin is not passed and queries may appear to succeed with empty output.

Resolve template:

```sql
SELECT hostid, host, name, status
FROM hosts
WHERE host = 'Template Name' OR name = 'Template Name';
```

Find duplicate OIDs, normalizing leading dots in script code:

```sql
SELECT itemid, name, key_, type, status, delay, snmp_oid
FROM items
WHERE hostid = <templateid>
  AND COALESCE(snmp_oid, '') <> ''
ORDER BY snmp_oid, key_;
```

Runtime errors by template item across inherited hosts:

```sql
SELECT ti.itemid template_itemid, ti.name template_name, ti.key_ template_key,
       COUNT(*) inherited_count,
       SUM(CASE WHEN rd.error <> '' THEN 1 ELSE 0 END) error_count,
       GROUP_CONCAT(CASE WHEN rd.error <> '' THEN CONCAT(h.host, ': ', LEFT(rd.error,140)) END SEPARATOR ' || ') errors
FROM items ti
JOIN items hi ON hi.templateid = ti.itemid
JOIN hosts h ON h.hostid = hi.hostid
LEFT JOIN item_rtdata rd ON rd.itemid = hi.itemid
WHERE ti.hostid = <templateid>
GROUP BY ti.itemid, ti.name, ti.key_
HAVING error_count > 0
ORDER BY error_count DESC, ti.name;
```

Direct SNMP inherited load:

```sql
SELECT COUNT(*) inherited_direct_snmp_items
FROM items hi
JOIN items ti ON ti.itemid = hi.templateid
WHERE ti.hostid = <templateid>
  AND ti.type IN (4,20)
  AND hi.status = 0;
```

Active SNMP by interval on inherited hosts:

```sql
SELECT hi.delay, COUNT(*) count
FROM items hi
JOIN items ti ON ti.itemid = hi.templateid
WHERE ti.hostid = <templateid>
  AND ti.type IN (4,20)
  AND hi.status = 0
GROUP BY hi.delay
ORDER BY count DESC;
```

## Safe application pattern

1. Back up target template and inherited item rows to JSON or SQL before changing anything.
2. Disable broken/unneeded items in the template.
3. Propagate status/delay changes to inherited host items when using direct DB edits:

```sql
UPDATE items hi
JOIN items ti ON hi.templateid = ti.itemid
SET hi.status = 1
WHERE ti.hostid = <templateid>
  AND ti.key_ IN (...);
```

```sql
UPDATE items hi
JOIN items ti ON hi.templateid = ti.itemid
SET hi.delay = '24h'
WHERE ti.hostid = <templateid>
  AND ti.key_ IN (...);
```

4. Reload Zabbix server config cache:

```bash
docker exec zabbix-server zabbix_server -R config_cache_reload
```

5. Verify after reload:
   - selected template items have expected `status`/`delay`;
   - inherited host items have expected `status`/`delay`;
   - active inherited direct SNMP count decreased;
   - map/dashboard-critical items remain enabled.

## Communication pattern

For the user, report:

- what was disabled vs only interval-adjusted;
- before/after active inherited direct SNMP count;
- what was deliberately kept because a dashboard uses it;
- exact backup paths;
- that items were disabled, not deleted, when reversibility matters.
