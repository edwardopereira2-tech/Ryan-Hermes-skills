# Grafana-only RSSI chain disparity panels

Use when Ryan asks to show disparity between RSSI Chain 1/2/3 in Grafana without creating Zabbix items/triggers.

## Requirement pattern

Ryan's preferred behavior for this class of panel:
- Do **not** create Zabbix items, calculated items, dependent items, or triggers unless explicitly requested.
- Create a **Grafana-only visual metric** using existing Zabbix datasource queries.
- Show **only the numeric difference value**; do not show `OK`, `Atenção`, `Crítico`, or text naming the bad chain in the panel body.
- Use thresholds to change the value color:
  - `< 5 dBm` = green
  - `>= 5 dBm` to `10 dBm` = yellow
  - `> 10 dBm` = red
- It is acceptable to remove/replace older visual metrics when Ryan says old metrics can be removed.

## Calculation

For each set of three chains:

```text
disparity = max(chain1, chain2, chain3) - min(chain1, chain2, chain3)
```

This works for both positive display values (`55`, `61`, `60`) and negative RSSI values (`-55`, `-61`, `-60`) because it measures spread between strongest and weakest numeric samples.

## Grafana 13 unified dashboard implementation

In Grafana 13 dashboards stored in unified `resource` storage:

1. Back up `/var/lib/grafana/grafana.db` first.
2. Query dashboard by UID from `resource` where `resource='dashboards'` or `resource='dashboard'`.
3. Patch the JSON under `spec.elements`.
4. Add stat panels with three hidden Zabbix queries plus one visible math expression:
   - Query `A`: Chain1 item filter
   - Query `B`: Chain2 item filter
   - Query `C`: Chain3 item filter
   - Query `D`: Grafana expression datasource `__expr__`, type `math`, expression:

```text
max($A,$B,$C) - min($A,$B,$C)
```

5. Panel should be `stat`, `textMode='value'`, `colorMode='value'`, unit `dBm`, and thresholds:

```json
{"mode":"absolute","steps":[
  {"value":0,"color":"green"},
  {"value":5,"color":"yellow"},
  {"value":10,"color":"red"}
]}
```

6. Keep datasource target panels hidden for A/B/C and show only the expression refId.
7. Validate by re-reading the dashboard and checking Grafana health (`HTTP 200`).
8. If replacing `grafana.db` with `docker cp`, fix ownership on the Grafana data volume before/after restart:

```bash
GDATA=$(docker inspect grafana --format '{{range .Mounts}}{{if eq .Destination "/var/lib/grafana"}}{{.Source}}{{end}}{{end}}')
sudo chown 472:0 "$GDATA"/grafana.db*
sudo chmod 640 "$GDATA"/grafana.db*
docker restart grafana
```

## CA-01 example

For CA-01 copy (`ad9t4w7`), the visual panels used:

| Panel | Source items |
|---|---|
| `Disparidade RSSI TMU` | `RSSI Visao TMU - TMU Chain1`, `Chain2`, `Chain3` |
| `Disparidade RSSI HBS/TBS` | `RSSI Visao TMU - HBS Chain1`, `Chain2`, `Chain3` |

Old per-chain difference panel `panel-888526` was removed/replaced when Ryan allowed removing old metrics.
