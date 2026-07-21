# Zabbix SNMP Template Audit for Request Reduction

Use this reference when the user asks to reduce Zabbix SNMP requests, find duplicate template items, or decide what to remove from a Dockerized Zabbix template.

## Goal

Produce a decision list, not just a raw export:

- `MANTER`
- `REMOVER` / `DESABILITAR`
- `ALTERAR INTERVALO`
- `CONVERTER PARA DEPENDENTE`
- `REVISAR`

Prioritize what actually reduces SNMP traffic:

- SNMP agent / SNMP walk / discovery items reduce requests when removed, disabled, or slowed down.
- Dependent items do not issue SNMP requests. Removing them may reduce visual noise/history, but does not reduce polling load.
- Trapper, calculated, simple check, and internal items are not direct SNMP pressure unless they depend on SNMP masters indirectly.

## Safe inspection workflow

1. Resolve the template ID from `hosts` where `status=3`:

```sql
SELECT hostid,host,name,status
FROM hosts
WHERE host='<template name>' OR name='<template name>';
```

2. Pull all template items with master/preprocessing metadata:

```sql
SELECT
  i.itemid,
  i.hostid,
  i.name,
  i.key_,
  i.type,
  i.value_type,
  i.snmp_oid,
  i.delay,
  i.status,
  i.master_itemid,
  i.templateid,
  i.flags,
  i.history,
  i.trends,
  COALESCE(mp.name,'') AS master_name,
  COALESCE(mp.key_,'') AS master_key,
  COALESCE(p.preproc_count,0) AS preproc_count
FROM items i
LEFT JOIN items mp ON mp.itemid=i.master_itemid
LEFT JOIN (
  SELECT itemid, COUNT(*) preproc_count
  FROM item_preproc
  GROUP BY itemid
) p ON p.itemid=i.itemid
WHERE i.hostid=<templateid>
ORDER BY i.type, i.snmp_oid, i.key_;
```

3. Count impact on inherited hosts:

```sql
SELECT h.host,h.name,
SUM(CASE WHEN ti.type IN (4,20) THEN 1 ELSE 0 END) direct_snmp,
SUM(CASE WHEN ti.type=18 THEN 1 ELSE 0 END) dependent,
COUNT(*) total
FROM items hi
JOIN items ti ON ti.itemid=hi.templateid
JOIN hosts h ON h.hostid=hi.hostid
WHERE ti.hostid=<templateid> AND hi.status=0
GROUP BY h.hostid,h.host,h.name
ORDER BY h.host;
```

4. Find runtime errors on inherited items:

```sql
SELECT ti.itemid template_itemid, ti.name template_name, ti.key_ template_key,
       ti.type template_type,
       COUNT(*) inherited_count,
       SUM(CASE WHEN rd.error<>'' THEN 1 ELSE 0 END) error_count,
       GROUP_CONCAT(CASE WHEN rd.error<>'' THEN CONCAT(h.host, ': ', LEFT(rd.error,140)) END SEPARATOR ' || ') errors
FROM items ti
JOIN items hi ON hi.templateid=ti.itemid
JOIN hosts h ON h.hostid=hi.hostid
LEFT JOIN item_rtdata rd ON rd.itemid=hi.itemid
WHERE ti.hostid=<templateid>
GROUP BY ti.itemid,ti.name,ti.key_,ti.type
HAVING error_count>0
ORDER BY error_count DESC, ti.name;
```

## Docker/MySQL pitfall

When running MySQL inside a Docker container from a Python script, use `docker exec -i` if SQL is provided on stdin. Without `-i`, the command may return success with empty output because stdin is not attached.

Good pattern:

```python
cmd = [
    "docker", "exec", "-i", "zabbix-db", "bash", "-lc",
    'mysql -uzabbix -p"$MYSQL_PASSWORD" zabbix --batch --raw'
]
p = subprocess.run(cmd, input=sql.encode(), capture_output=True, timeout=120)
stdout = p.stdout.decode("utf-8", errors="replace")
stderr = p.stderr.decode("utf-8", errors="replace")
```

Avoid `--silent` when parsing with `csv.DictReader`; it can suppress headers. Use `--batch --raw` so the first row contains column names.

Decode with `errors="replace"` because legacy item names may contain invalid UTF-8 bytes.

## Duplicate detection rules

Normalize OIDs before grouping:

- trim whitespace
- collapse repeated spaces
- ignore leading `.` so `.1.3...` and `1.3...` match

Check at least:

- duplicate `key_`
- duplicate case-insensitive `name`
- duplicate normalized `snmp_oid`

Same OID with different item names is a strong candidate for removal/correction, especially when delays differ.

## Common high-value cleanup candidates

1. Items with runtime `noSuchName` / `No Such Object` across most inherited hosts.
   - Usually wrong vendor, wrong model, or stale template residue.
   - Prefer disable first, then delete after observing no dashboard/trigger dependency.

2. Static inventory data collected too frequently:
   - firmware
   - model
   - serial number
   - system description/contact/location/name
   - MAC address
   These can often be 24h or inventory-only.

3. GPS coordinates/satellite count collected too frequently.
   - If a map uses them, keep but slow to 5m/15m unless the equipment is mobile and the map genuinely needs fast movement.

4. Interface LLD blocks.
   - Discovery plus per-interface prototypes can multiply requests across every host.
   - Keep only if dashboards/triggers need per-port traffic, status, speed, errors, or duplex.

5. One-off fixed-interface items vs LLD items.
   - If LLD remains, fixed interface-1 RX/TX/error/MAC items may be redundant.
   - If LLD is removed, fixed summary items may be the smaller/safer replacement.

6. Aggressive direct SNMP intervals (`1s`, `2s`, `5s`).
   - Keep only for true operational signal.
   - Convert compressed/table metrics to one master item plus dependents where possible.

## Report shape

Return a concise operational summary first:

- total template items
- direct SNMP item count
- dependent item count
- linked host count
- inherited direct SNMP item count
- duplicate OID groups
- runtime error count

Then list:

1. safest removals/disable candidates
2. duplicates
3. interval changes
4. LLD/interface review block
5. dependent items that do not affect SNMP request count

Do not remove anything during the audit unless the user explicitly approves the proposed action list.
