# CA-01 Siklu panels in Grafana 13 / Zabbix plugin

Use this reference when adding or debugging Siklu-derived Zabbix panels on Ryan's Grafana 13 Embarcados dashboards, especially CA-01-style dashboards.

## Durable lessons from the CA-01 session

### Grafana 13 dashboard v2 rendering

Grafana 13 resource dashboards use `spec.elements` plus `spec.layout`.

Adding a panel only under:

```text
spec.elements["panel-key"]
```

is not enough. The UI renders only when the panel is also present under:

```text
spec.layout.spec.items[]
```

with a layout item like:

```json
{
  "kind": "GridLayoutItem",
  "spec": {
    "x": 0,
    "y": 16,
    "width": 3,
    "height": 4,
    "element": {
      "kind": "ElementReference",
      "name": "panel-ca01-focus-siklu-throughput-dl"
    }
  }
}
```

Keep `panel.spec.gridPos` only as compatibility metadata; the visible layout is governed by `spec.layout.spec.items`.

#### If a newly added panel does not appear

Do not rely on a prior script's `VERIFY_PANEL_EXISTS` output if the user says the panel is missing. Re-inspect the **current live** Grafana DB/resource row first; a later dashboard save or another automation can overwrite a direct DB edit. Check:

```text
spec.elements["panel-key"] exists
spec.layout.spec.items[] contains ElementReference name="panel-key"
resource_version is the active/current row
```

When re-adding a missing panel, put it in a clearly visible location rather than appending to the bottom. For the CA-01 Sync Lost table, the successful pattern was to insert the table immediately after the four Sync Lost stat cards (`y=28`, width `24`, height `8`) and shift every existing layout item with `y >= 28` down by the table height. This avoids the user thinking the panel was not added because it was far below the visible dashboard.

A blank/dark authenticated screenshot is not proof the panel is absent; validate through the resource JSON and, when possible, the UI after a hard reload.

Additional screenshot/API pitfalls learned while validating the CA-01 Sync Lost table:

- Headless Chrome `/json` can return extension/background pages first; create a fresh page target via `/json/new?about:blank` before driving CDP, otherwise the verification may silently inspect `chrome-extension://.../background.html` instead of Grafana.
- A second `google-chrome --headless --screenshot` process pointed at the same temporary profile after CDP login can produce a mostly blank Grafana footer screenshot even when the resource JSON and datasource query are healthy. Prefer one CDP session that logs in, waits for dashboard text/panels, scrolls to the target, and calls `Page.captureScreenshot`.
- If visual capture remains unreliable, validate the panel with Grafana's API from the Grafana host: `POST /login`, `GET /api/user`, `GET /api/datasources/uid/<uid>`, then `POST /api/ds/query` using the panel's Zabbix query models. A `QUERY 200` with frames for `Sync Lost Total (Handover)` proves the datasource query works even if screenshots are blank.
- The dashboard API endpoint `/apis/dashboard.grafana.app/v1beta1/...` may wrap the actual dashboard under `spec.object.spec`, while the SQLite `resource.value` row uses the dashboard object directly under `spec`. Handle both shapes when comparing API and DB output.

### Zabbix plugin filters that caused `No data`

For CA-01/TMU hosts, these fields must match Zabbix, not Grafana folder names:

```text
group.filter = CBM TECH TMUs
host.filter  = TMU_CA_01
itemTag.filter = ""
```

The Grafana folder is `Embarcados`, but the Zabbix host group for `TMU_CA_01` is `CBM TECH TMUs`. Siklu custom items used here had no item tags, so copying `component: network` from ICMP panels caused `No data`. Clear `itemTag.filter` for these custom Siklu panels unless item tags are verified.

### Use item names, not keys, in `item.filter`

The Zabbix plugin query in these dashboards matches `items.name` for `item.filter`, not `items.key_`.

| Purpose | Correct `item.filter` | Zabbix key |
|---|---|---|
| Sync Lost 1h | `Sync Lost 1h (Handover)` | `siklu.sync.lost.1h` |
| Sync Lost 6h | `Sync Lost 6h (Handover)` | `siklu.sync.lost.6h` |
| Sync Lost 24h | `Sync Lost 24h (Handover)` | `siklu.sync.lost.24h` |
| Sync Lost Total | `Sync Lost Total (Handover)` | `siklu.sync.lost.total` |
| Live throughput DL | `Throughput DL (bps)` | `siklu.throughput.dl` |
| Live throughput UL | `Throughput UL (bps)` | `siklu.throughput.ul` |
| Peak throughput DL | `Peak Throughput DL (bps)` | `siklu.throughput.peak.dl` |
| Peak throughput UL | `Peak Throughput UL (bps)` | `siklu.throughput.peak.ul` |
| Theoretical/capacity DL | `Max Throughput DL (bps)` | `siklu.throughput.max.dl` |
| Theoretical/capacity UL | `Max Throughput UL (bps)` | `siklu.throughput.max.ul` |
| Modulation DL text source | `Rate DL` | `siklu.rate.dl` |
| Modulation UL text source | `Rate UL` | `siklu.rate.ul` |
| Modulation DL helper | `Rate DL Code` | `siklu.rate.dl.code` |
| Modulation UL helper | `Rate UL Code` | `siklu.rate.ul.code` |

### Sync Lost history table pattern

When Ryan asks for a table with Sync Lost horários on CA-01, use these same item names and host filters, with `resultFormat='time_series'`, `useTrends='false'`, and an empty `itemTag.filter`:

```text
group.filter = CBM TECH TMUs
host.filter  = TMU_CA_01
items        = Sync Lost Total (Handover), Sync Lost 1h (Handover), Sync Lost 6h (Handover), Sync Lost 24h (Handover)
```

For a table panel, query all four time series and join by `Time`, then organize/rename columns to `Horário`, `Total`, `Última 1h`, `Últimas 6h`, `Últimas 24h`. In Grafana 13 dashboard v2, place the table visibly right after the Sync Lost stat cards rather than at the bottom.

If Ryan specifically wants **only the exact horários where each Sync Lost happened**, a normal Zabbix time-series table may be misleading/noisy because it shows every sampled counter value, not only increments. Distinguish two time sources:

- **Zabbix/history timestamp** = when the collector sent the updated counter to Zabbix; useful for detecting that the counter changed, but not precise event time.
- **Radio API event timestamp** = `event.dateTime` from `/api/v1/general/history-events`; this is the precise Sync Lost time Ryan expects.

Do **not** present Zabbix counter-increment times as precise event times if the radio API is reachable. Query the CA-01 radio API, filter messages containing `out of sync`, parse `dateTime` such as `2026-07-17T15:56:33Z`, convert to `America/Sao_Paulo`/BRT (`2026-07-17 12:56:33 BRT`), and show both columns. In the CA-01 dashboard, keep the four Sync Lost stat cards together at `y=26` (`1h`, `6h`, `Total`, `24h`) and place the horarios panel at `y=29`, width `24`, height about `8`, shifting any overlapping panels downward.

Ryan prefers this as a visually styled table similar to the existing `Ethernet Ports` panel, not plain Markdown. Use a Grafana text panel in `mode='html'` with a dark header, thin borders, bright green cells for BRT/event, and yellow/API cells. Example row format:

```text
2026-07-17T15:56:33Z = 2026-07-17 12:56:33 BRT | HSU is out of sync. The reason is: Bad quality
```

Use the Zabbix/history counter-delta SQL only as a fallback or cross-check when the radio API does not expose retained events.

For reporting recent increment times from MySQL history, avoid unsigned underflow when counters reset by casting before subtraction:

```sql
WITH ordered AS (
  SELECT FROM_UNIXTIME(clock) AS ts, clock, value,
         LAG(value) OVER (ORDER BY clock, ns) AS prev
  FROM history_uint
  WHERE itemid=(SELECT i.itemid FROM hosts h JOIN items i ON i.hostid=h.hostid
                WHERE h.host='TMU_CA_01' AND i.name='Sync Lost Total (Handover)' LIMIT 1)
    AND clock >= UNIX_TIMESTAMP(NOW() - INTERVAL 7 DAY)
)
SELECT ts, prev, value, CAST(value AS SIGNED)-CAST(prev AS SIGNED) AS delta
FROM ordered
WHERE prev IS NOT NULL AND value<>prev
ORDER BY clock DESC;
```

Filter `delta > 0` when you only want real Sync Lost increments; negative deltas are counter/window resets.

### Actual throughput vs theoretical throughput

Do **not** use `Max Throughput DL/UL (bps)` for a live radio `Tput` panel. Those are capacity/theoretical values and look static. The radio UI's dynamic `Tput` corresponds to:

```text
Throughput DL (bps)
Throughput UL (bps)
```

Use peak items only if the panel is explicitly labeled as peak:

```text
Peak Throughput DL (bps)
Peak Throughput UL (bps)
```

Use max/capacity items only if the panel is explicitly labeled theoretical/capacity:

```text
Max Throughput DL (bps)
Max Throughput UL (bps)
```

When the user compares Grafana to the radio UI and says throughput is not faithful/dynamic enough, first switch the panel from `Max Throughput ...` to `Throughput ...`, force `useTrends=false`, and validate recent history values.

### Real-time updating vs trends

For Siklu live/focus panels, force history instead of trends:

```json
"options": {
  "useTrends": "false",
  "disableDataAlignment": false,
  "skipEmptyValues": false
}
```

If `useTrends` remains `default`, Grafana/Zabbix may show stale-looking stat values because it can prefer trend data. For live throughput, using the right item (`Throughput DL/UL`) matters more than `useTrends`, but both should be correct.

### Zabbix DB diagnostics

For this Zabbix version, `item_rtdata` did not have `lastclock` / `lastvalue`; inspect history tables instead.

Useful check:

```sql
SELECT i.itemid, i.name, i.key_, i.type, i.value_type, i.status, i.delay, i.trends,
       ir.state, LEFT(COALESCE(ir.error,''),200) AS error
FROM hosts h
JOIN items i ON i.hostid=h.hostid
LEFT JOIN item_rtdata ir ON ir.itemid=i.itemid
WHERE h.host='TMU_CA_01'
  AND i.name IN ('Throughput DL (bps)','Throughput UL (bps)',
                 'Max Throughput DL (bps)','Max Throughput UL (bps)',
                 'Peak Throughput DL (bps)','Peak Throughput UL (bps)',
                 'Rate DL','Rate UL',
                 'Sync Lost 1h (Handover)','Sync Lost 6h (Handover)',
                 'Sync Lost 24h (Handover)','Sync Lost Total (Handover)')
ORDER BY i.name;
```

For numeric unsigned history:

```sql
SELECT FROM_UNIXTIME(clock), value
FROM history_uint
WHERE itemid=(
  SELECT i.itemid
  FROM hosts h JOIN items i ON i.hostid=h.hostid
  WHERE h.host='TMU_CA_01' AND i.name='Throughput DL (bps)'
)
ORDER BY clock DESC, ns DESC
LIMIT 20;
```

### Modulation text handling

`Rate DL` and `Rate UL` are short strings such as:

```text
243Mbps (2x64-QAM 3/4) 40MHz
162Mbps (2x16-QAM 3/4) 40MHz
81Mbps (3xQPSK 1/2) 40MHz
121.5Mbps (1x64-QAM 3/4) 40MHz
```

Direct Grafana Stat queries against these string items were unreliable: even after converting from Zabbix Text (`value_type=4`, `history_text`) to Character (`value_type=1`, `history_str`) and toggling `resultFormat`, the panel could still show `No data` while the DB had fresh string history.

Do **not** keep retrying Stat directly against `Rate DL` / `Rate UL` if this happens. Use numeric helper items plus Grafana value mappings.

### Recommended modulation solution: Zabbix API dependent numeric helper items

Use Zabbix API to create dependent numeric items:

| Helper item | Key | Master item |
|---|---|---|
| `Rate DL Code` | `siklu.rate.dl.code` | `Rate DL` |
| `Rate UL Code` | `siklu.rate.ul.code` | `Rate UL` |

Zabbix item settings:

```text
type = 18              # dependent item
value_type = 3         # numeric unsigned
master_itemid = Rate DL / Rate UL itemid
history = 90d
trends = 365d
```

JavaScript preprocessing:

```javascript
var s = String(value || '');
var m = s.match(/([0-9]+(?:\.[0-9]+)?)Mbps \((\d+)x(?:(QPSK)|([0-9]+)-QAM) ([0-9]\/[0-9])\) (\d+)MHz/);
if (!m) { return 0; }
var streams = parseInt(m[2]);
var qam = m[3] ? 4 : parseInt(m[4]);
var fecMap = {'1/2':12,'2/3':23,'3/4':34,'5/6':56};
var fec = fecMap[m[5]] || 0;
var bw = parseInt(m[6]);
return streams * 10000000 + qam * 10000 + fec * 100 + bw;
```

Point Grafana at the helper item names:

```text
CA-01 - Modulação DL -> Rate DL Code
CA-01 - Modulação UL -> Rate UL Code
```

Grafana 13 value mapping shape:

```json
{
  "type": "value",
  "options": {
    "20645640": {"text": "270Mbps (2x64-QAM 5/6) 40MHz", "color": "green", "index": 0}
  }
}
```

Build mappings from recent `history_str` values of `Rate DL` / `Rate UL`. The parser must handle decimal Mbps and QPSK.

### Modulation mapping pitfall: raw numeric codes appear when mapping is incomplete

If the dashboard shows numbers such as:

```text
30161240
30163440
```

instead of modulation text, the Zabbix helper items are working and Grafana is receiving data; the problem is an incomplete Grafana value mapping. The code format is:

```text
streams * 10000000 + qam * 10000 + fecCode * 100 + bandwidthMHz
```

Where `fecCode` uses `12=1/2`, `23=2/3`, `34=3/4`, `56=5/6`, and QPSK uses `qam=4`. Example decodes:

| Code | Meaning |
|---:|---|
| `30161240` | `3x16-QAM 1/2 40MHz` |
| `30163440` | `3x16-QAM 3/4 40MHz` |

When fixing this, do not just add the two current values. Rebuild/extend mappings from **all distinct historical `Rate DL`/`Rate UL` strings** in `history_str` and `history_text`, then add deterministic fallbacks for common Siklu combinations not yet observed. Include a generic decoded label for any current helper code not in the observed history so Grafana never falls back to a raw integer.

Operational checklist:

1. Query distinct recent/retained `Rate DL` and `Rate UL` text values from both `history_str` and `history_text`.
2. Parse every string with the same regex used by the helper item.
3. Generate Grafana 13 value mapping entries as string keys (`"30163440"`, not numeric JSON keys).
4. Add common fallback combinations such as `3x16-QAM 1/2 40MHz` and `3x16-QAM 3/4 40MHz` even if absent from retained history.
5. Update every modulation panel using `Rate DL Code` / `Rate UL Code`; keep `unit=none`, `decimals=0`, and `reduceOptions.calcs=['lastNotNull']`.
6. Back up Grafana DB, write the updated resource dashboard, restart Grafana, and validate `/api/health`.

### Chain3 same-pattern collection

If Ryan asks for Chain3 to be collected like `RSSI Visao TMU - HBS Chain2`, **do not** use direct Siklu items (`RSS Chain3 DL`, `RSS Chain3 UL`) as the final answer. Those are collected by a different source and do not match the `RSSI Visao TMU` pattern.

Use Zabbix API and create dependent/calculated items matching the Chain1/2 pattern:

| Item | Key | Type | Master / formula | Offset |
|---|---|---:|---|---:|
| `RSSI Visao TMU - TMU Chain3` | `radwin.rssi.tmuview.tmu.chain3` | dependent (`18`) | same master as `RSSI Visao TMU - TMU Chain1/2` | `2` |
| `RSSI Visao TMU - HBS Chain3` | `radwin.rssi.tmuview.hbs.chain3` | dependent (`18`) | same master as `RSSI Visao TMU - HBS Chain1/2` / `TMU RSS Raw` | `58` |
| `Diferenca RSSI SU-HBS Chain3` | `radwin.rssi.tmuview.su_hbs.diff.chain3` | calculated (`15`) | `last(//radwin.rssi.tmuview.tmu.chain3)-last(//radwin.rssi.tmuview.hbs.chain3)` | n/a |

Existing offsets discovered on CA-01:

| Existing item | Offset |
|---|---:|
| `RSSI Visao TMU - TMU Chain1` | `0` |
| `RSSI Visao TMU - TMU Chain2` | `1` |
| `RSSI Visao TMU - HBS Chain1` | `56` |
| `RSSI Visao TMU - HBS Chain2` | `57` |

Preprocessing template for dependent RSSI byte extraction (change offset only):

```javascript
var hex = value.replace(/\s|0x/g, '');
var offset = 58 * 2;
var raw = hex.substring(offset, offset + 2);
if (raw.length < 2) throw 'RSSI byte ausente no offset 58';
var val = parseInt(raw, 16);
if (isNaN(val)) throw 'RSSI byte invalido no offset 58: ' + raw;
if (val > 127) val -= 256;
return val;
```

Grafana visual pattern for Chain3 should match Chain1/2:

- panel titles: `CA-01 - RSSI Visao TMU - TMU Chain3`, `CA-01 - RSSI Visao TMU - HBS Chain3`, `CA-01 - Dif RSSI TMU-HBS Chain3`;
- Stat panel, `unit=dBm`, `useTrends=false`, empty `itemTag.filter`;
- use `item.filter` by item **name**, not key;
- register each panel in both `spec.elements` and `spec.layout.spec.items`.

### Avoid direct DB item creation when API works

Attempts to create helper items directly in the Zabbix DB hit schema pitfalls:

- `items.itemid` may not autoincrement.
- Column sets can differ (`name_resolved` was absent in one schema).
- Cloning item rows without `SHOW COLUMNS FROM items` is fragile.

Since Zabbix API was available (`apiinfo.version` returned `7.0.26`) and `item.create` worked, prefer API for new items.

### Safe update workflow

1. Validate Zabbix item values first from DB/API.
2. Use Zabbix API for Zabbix item creation/update.
3. Back up Grafana DB before direct dashboard resource edits.
4. Copy DB out of the container and edit a temp copy.
5. Update `resource.value`, increment metadata generation, update `grafana.app/updatedTimestamp`, and set fresh `resource_version` / `previous_resource_version`.
6. Stop Grafana, copy DB back, fix ownership/permissions (`472:0`, `640` on DB), start Grafana.
7. Validate `/api/health` and dashboard HTTP status.
8. If panels appear but say `No data`, debug in this order:
   - item name vs key;
   - Zabbix host group;
   - item tags;
   - correct live vs theoretical item selection;
   - `useTrends` vs history;
   - item history table (`history`, `history_uint`, `history_str`, `history_text`) based on `value_type`.
