# Grafana Zabbix dashboard item audit

Use when the user gives a Grafana dashboard URL and asks for a table of Zabbix items, collection interval, triggers, and what each item does — including dependent items.

## Scope

This workflow is read-only unless the user explicitly asks to change item delays or dashboard refresh.

Typical dashboard URL examples:

```text
http://<grafana>:3000/d/<uid>/<slug>?orgId=1&from=now-6h&to=now&timezone=browser&refresh=5s
```

Extract the `<uid>` from `/d/<uid>/...`.

## Grafana 13 / unified dashboard storage pitfall

Do not assume the legacy `dashboard` table contains the dashboard JSON. Grafana 13 may store dashboards in unified resource storage.

Read both locations:

1. Legacy table:

```sql
SELECT data
FROM dashboard
WHERE uid='<uid>'
ORDER BY version DESC
LIMIT 1;
```

2. Unified resource table fallback:

```sql
SELECT value
FROM resource
WHERE (resource='dashboards' OR resource='dashboard')
  AND (name='<uid>' OR value LIKE '%<uid>%')
LIMIT 1;
```

The resource table schema varies by Grafana version; inspect with:

```sql
PRAGMA table_info(resource);
```

Prefer ordering by an existing column in this priority: `updated`, `updated_at`, `resource_version`, then `name`.

## Traversing Grafana dashboard JSON

Grafana 13 dashboards may have this shape:

```json
{
  "title": "CA-01",
  "elements": {
    "panel-1": {
      "kind": "Panel",
      "spec": {
        "id": 1,
        "title": "...",
        "data": {
          "kind": "QueryGroup",
          "spec": {
            "queries": [ ... ]
          }
        }
      }
    }
  }
}
```

Important details:

- `elements` can be a **dict**, not a list. Traverse `elements.values()`.
- Preserve the parent Panel `spec.title`; do not only collect nested `queries`, or panel titles will be lost.
- A query may use either explicit `itemids` or plugin filters:
  - `group.filter`
  - `host.filter`
  - `item.filter`
  - `application.filter`
  - `textFilter`
- The Zabbix datasource plugin often uses `queryType: "0"` with item filters instead of `queryType: "3"` and `itemids`.
- Regex item filters are wrapped as `/.../`; evaluate them against Zabbix item names when resolving the actual items.

## Item resolution workflow

1. Extract all panel queries with:
   - panel title
   - alias
   - refId
   - queryType
   - itemids
   - group filter
   - host filter
   - item filter
   - textFilter

2. If `itemids` is present, query those item IDs directly.

3. If only filters exist, query Zabbix DB/API for the host and match item names:

```sql
SELECT h.host, h.name, i.itemid, i.name, i.key_, i.delay, i.type,
       i.value_type, i.status, COALESCE(r.state,0), COALESCE(r.error,''),
       COALESCE(i.master_itemid,0), COALESCE(mi.name,''),
       COALESCE(mi.key_,''), COALESCE(mi.delay,''), COALESCE(mi.type,'')
FROM hosts h
JOIN items i ON i.hostid=h.hostid
LEFT JOIN item_rtdata r ON r.itemid=i.itemid
LEFT JOIN items mi ON mi.itemid=i.master_itemid
WHERE h.host IN ('<host1>','<host2>')
  AND i.status=0
ORDER BY h.host, i.name;
```

4. Include triggers for both the matched item and its master item:

```sql
SELECT h.host, i.itemid, i.name, i.key_, t.triggerid,
       t.description, t.priority, t.status, t.value
FROM hosts h
JOIN items i ON i.hostid=h.hostid
JOIN functions f ON f.itemid=i.itemid
JOIN triggers t ON t.triggerid=f.triggerid
WHERE i.itemid IN (<itemids>)
   OR i.itemid IN (
     SELECT master_itemid
     FROM items
     WHERE itemid IN (<itemids>) AND master_itemid IS NOT NULL
   )
ORDER BY i.itemid, t.priority DESC;
```

## Dependent/trapper interpretation

When reporting collection interval:

- `type=18` / dependent item: report as:

```text
0 (dependente; master `<master item name>` = <master delay>)
```

- `type=2` / trapper item: report as:

```text
0 (trapper; depende do sender/script)
```

- A master item with delay `0` and trapper type means real frequency is controlled outside Zabbix by the sender/collector script, not by the item `delay` field.

## Report format requested by Ryan

When Ryan asks “analise da mesma forma” or asks for dashboard items, return a table in-chat with exactly these practical columns unless he asks for a file:

| Item | Tempo de Coleta | Triggers | Descrição |
|---|---:|---|---|

For large dashboards, group repeated rows when the function is identical, especially:

- switch interface ports `Gi1/0/1..10` with the same metric type;
- Docker per-container CPU/memory/network/status;
- RSSI chain items with the same master.

Still explicitly call out unusual/aggressive intervals, unsupported items, and dependent/master relationships.

## Recommended interpretation patterns

- `icmpping`: availability by ping.
- `icmppingloss`: packet loss.
- `icmppingsec`: response time/latency.
- `system.net.uptime` / `system.uptime`: uptime since reboot.
- `net.if.in[...]` / `Bits received`: inbound traffic.
- `net.if.out[...]` / `Bits sent`: outbound traffic.
- `net.if.status[...]`: interface operational up/down.
- `net.if.speed[...]`: negotiated/configured interface speed.
- `net.if.duplex[...]`: duplex mode.
- `net.if.in.errors[...]`: inbound error counter.
- `radwin.*rssi*` / `rss*`: radio signal/RSSI.
- `radwin.*diff*`: calculated signal imbalance/asymmetry.
- `siklu.throughput.*`: throughput/capacity values sent by an external collector.
- `siklu.rate.*.code`: dependent/value-mapped modulation/rate codes.

## Delay tuning lessons from dashboard audits

- Do not change anything during an audit unless the user explicitly says to apply recommended changes.
- For server dashboards, `refresh=5s` in the URL can create Grafana load even when the dashboard JSON does not save `refresh: 5s`.
- Fixed/static values like total memory should not be collected every few seconds.
- Disk usage does not normally need `5s`; `1m` or `5m` is usually enough.
- Interface traffic at `1s` creates high history volume; use `30s` for normal NOC dashboards unless the user needs temporary troubleshooting granularity.
- Uptime at `1s` is almost always excessive; `1m` or `5m` is enough.
