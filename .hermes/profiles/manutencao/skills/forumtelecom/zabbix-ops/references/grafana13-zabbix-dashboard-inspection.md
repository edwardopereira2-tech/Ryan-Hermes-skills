# Grafana 13 + Zabbix dashboard inspection notes

Use when asked to inspect a Grafana dashboard backed by Zabbix, especially Grafana 13+.

Related session-specific reference: `references/ca01-siklu-grafana13-lessons.md` captures the CA-01 Siklu panel workflow: Grafana 13 layout refs, Zabbix plugin item-name filters, correct `CBM TECH TMUs` group, empty item tags, and `useTrends=false` for real-time throughput panels.

## Key lesson

Grafana 13 may store dashboards in the **unified resource storage** tables instead of the legacy `dashboard` table. If `dashboard` is empty but the UI URL works, inspect `resource` / `resource_history`.

Legacy query that may be empty:

```sql
SELECT uid,title,data FROM dashboard WHERE uid='<uid>';
```

Grafana 13 resource query:

```sql
SELECT value, resource_version, folder
FROM resource
WHERE resource='dashboards' AND name='<dashboard_uid>'
ORDER BY resource_version DESC
LIMIT 1;
```

The `value` column is JSON shaped like:

```json
{
  "kind": "Dashboard",
  "apiVersion": "dashboard.grafana.app/v2",
  "metadata": {...},
  "spec": {
    "title": "CA-01",
    "elements": {
      "panel-1": {"kind": "Panel", "spec": {...}}
    }
  }
}
```

Panel queries live under:

```text
spec.elements[*].spec.data.spec.queries[*].spec.query.spec
```

Useful fields for Zabbix plugin dashboards:

```text
group.filter
host.filter
item.filter
itemTag.filter
queryType
resultFormat
```

## Safe inspection pattern

1. Confirm Grafana health:

```bash
curl -sS http://<grafana>:3000/api/health
```

2. If API returns `401 Unauthorized`, inspect locally via SSH/container rather than asking for web credentials.

3. Copy the SQLite DB from the Grafana container, inspect a temporary copy, then delete it:

```bash
docker cp grafana:/var/lib/grafana/grafana.db /tmp/grafana-inspect.db
python3 inspect.py
rm -f /tmp/grafana-inspect.db
```

4. Do **not** print datasource passwords, secure JSON, tokens, or API keys. Print only datasource type/name/url after redacting embedded credentials.

## Zabbix-backed dashboard analysis checklist

- Dashboard title, UID, folder, updated timestamp.
- Panel count and panel types.
- Unique Zabbix targets: group, host, item.
- Current item values from Zabbix DB/API.
- Active problems for the dashboard hosts.
- Unsupported items (`item_rtdata.state=1`) and the `error` field.
- Stale timestamps or missing values.
- Hard-coded old Grafana links inside panel links.

## Zabbix DB query snippets

List dashboard-related live values by host/item:

```sql
SELECT h.host, i.name, i.value_type, i.status, ir.state,
       CASE WHEN i.value_type=0 THEN (SELECT value FROM history WHERE itemid=i.itemid ORDER BY clock DESC, ns DESC LIMIT 1)
            WHEN i.value_type=3 THEN (SELECT value FROM history_uint WHERE itemid=i.itemid ORDER BY clock DESC, ns DESC LIMIT 1)
       END AS val,
       FROM_UNIXTIME(CASE WHEN i.value_type=0 THEN (SELECT clock FROM history WHERE itemid=i.itemid ORDER BY clock DESC, ns DESC LIMIT 1)
            WHEN i.value_type=3 THEN (SELECT clock FROM history_uint WHERE itemid=i.itemid ORDER BY clock DESC, ns DESC LIMIT 1)
       END) AS last_time,
       LEFT(ir.error,120) AS error
FROM items i
JOIN hosts h ON h.hostid=i.hostid
LEFT JOIN item_rtdata ir ON ir.itemid=i.itemid
WHERE h.host IN ('HOST1','HOST2')
ORDER BY h.host,i.name;
```

Active problems for selected hosts:

```sql
SELECT FROM_UNIXTIME(p.clock), p.severity,
       COALESCE(MIN(h.name),MIN(h.host),'?') AS host,
       LEFT(p.name,150) AS problem
FROM problem p
LEFT JOIN triggers t ON p.objectid=t.triggerid AND p.object=0
LEFT JOIN functions f ON f.triggerid=t.triggerid
LEFT JOIN items i ON i.itemid=f.itemid
LEFT JOIN hosts h ON h.hostid=i.hostid
WHERE p.r_eventid IS NULL AND h.host IN ('HOST1','HOST2')
GROUP BY p.eventid,p.clock,p.severity,p.name
ORDER BY p.severity DESC,p.clock DESC;
```

## Bulk-cloning a known-good Grafana 13 Zabbix dashboard inside a folder

Use when a folder has many similar dashboards and one dashboard (for example `CA-01`) is the canonical model.

### Workflow

1. **Inspect first.** List dashboards from unified resource storage and count panel shapes before changing anything:

```sql
SELECT name, value, resource_version
FROM resource
WHERE resource='dashboards' AND folder='<folder_uid>'
ORDER BY name;
```

Parse `value` JSON and record for each dashboard:
- title and UID (`metadata.name` / resource `name`),
- whether it uses `spec.elements` (Grafana 13 dashboard v2) or legacy `spec.panels`,
- panel count,
- Zabbix `group.filter`, `host.filter`, and `item.filter` values.

2. **Back up Grafana before editing.** On container installs, copy the DB out and compress it:

```bash
mkdir -p ~/grafana-backups
TS=$(date +%Y%m%d_%H%M%S)
docker cp grafana:/var/lib/grafana/grafana.db "~/grafana-backups/grafana-$TS.db"
gzip -f "~/grafana-backups/grafana-$TS.db"
chmod 600 "~/grafana-backups/grafana-$TS.db.gz"
```

3. **Clone the model JSON, but preserve each target dashboard identity.** For every destination dashboard:
- copy the source dashboard's `value` JSON;
- preserve/replace `metadata.name` with the destination UID;
- preserve destination `metadata.uid` and `metadata.creationTimestamp` if present;
- preserve folder annotation (`grafana.app/folder`) and set it to the current folder UID;
- set `spec.title` to the destination title;
- replace host references (`TMU_CA_01` -> `TMU_CA_02`, `SWITCH_CA_01` -> `SWITCH_CA_02`, etc.);
- replace any source UID references and slug/text references (`CA-01`, `ca-01`);
- convert hard-coded Grafana links such as `http://<old-ip>:3000/d/...` to relative `/d/...` links;
- increment `metadata.generation`, update `grafana.app/updatedTimestamp`, set `action=2`, set a fresh `resource_version`, and set `previous_resource_version` to the old value.

4. **Validate target hosts before choosing substitutions.** If a linked TBS/transport host does not exist (for example no `TBS_TW_07`), do not silently invent it. Either leave the source TBS as a temporary fallback and explicitly report it, or ask the user which transport host is correct.

5. **Apply in a validation batch first.** When the user asks to use one dashboard as the model for many, prefer updating a small family first (for example `CA-02` through `CA-09`) and validating before touching all dashboards in the folder.

6. **Validate after write.** Re-read the Grafana DB and confirm:
- each dashboard has the expected panel count;
- hosts are the destination hosts, not source hosts;
- old source dashboard references are zero;
- absolute `http://<ip>:3000` links are zero;
- Grafana `/api/health` returns `database: ok`;
- dashboard URLs return `302` to login or `200` if already authenticated.

### Pitfalls

- Grafana 13 resource dashboards can use `spec.elements`; older imported dashboards may use `spec.panels`. A dashboard with `0` panels in `elements` can still have legacy `spec.panels`.
- For Grafana 13 dashboard v2, adding a panel object to `spec.elements` is not enough. The panel must also be referenced in `spec.layout.spec.items` as a `GridLayoutItem` with `element: {kind: "ElementReference", name: "<panel-key>"}`. If a newly added panel exists in the JSON/DB but does not appear in the UI URL, inspect `spec.layout` and add/reposition the layout reference. Keep `gridPos` on the panel only as compatibility metadata; the UI renders from `spec.layout`.
- For the Grafana Zabbix plugin, `item.filter` normally matches the **Zabbix item name**, not the item key. If a panel renders but shows `No data`, compare the dashboard query's `item.filter` to `items.name` in the Zabbix DB; do not use keys like `siklu.sync.lost.1h` unless the plugin/query mode explicitly expects keys. Example: use `Sync Lost 1h (Handover)` instead of `siklu.sync.lost.1h`.
- `No data` can also be caused by the wrong Zabbix group or tag filter. For Ryan's CA/Embarcados dashboards, the Grafana folder may be `Embarcados`, but the Zabbix host group for `TMU_CA_01` is `CBM TECH TMUs`. Do not set `group.filter` to `Embarcados` unless the Zabbix host is actually in that group. Siklu custom items such as `Rate DL`, `Max Throughput DL (bps)`, and `Sync Lost ... (Handover)` may have no item tags; if they show `No data`, clear `itemTag.filter` instead of copying `component: network` from ICMP panels.
- Replacing a running container's SQLite DB can appear to work, but a service restart or API-based import is cleaner when available. If using direct DB replacement, back up first and immediately health-check Grafana.
- `docker cp` of `grafana.db` back into a Grafana container can leave ownership/permissions wrong, causing a restart loop with `unable to open database file: out of memory (14)`. Fix from outside the stopped container with the same image and volumes, e.g. `docker stop grafana; IMG=$(docker inspect grafana --format '{{.Config.Image}}'); docker run --rm --volumes-from grafana --user root --entrypoint sh "$IMG" -c 'chown -R 472:0 /var/lib/grafana && chmod 750 /var/lib/grafana && chmod 640 /var/lib/grafana/grafana.db'; docker start grafana`, then verify `/api/health`.
- Some panel titles may use mathematical bold Unicode characters. Avoid embedding those directly in shell commands because security scanners may treat them as confusable characters; generate them by code points if needed.

## Pitfalls

- `value` and `type` can be reserved-ish column aliases in MySQL contexts; prefer aliases like `val`.
- When running SSH via a PTY, drain output after the child exits or output after password entry may be lost.
- Avoid `grep` over SQLite binary DB for primary analysis; it can reveal large binary chunks and noisy fragments. Use SQLite queries first.
