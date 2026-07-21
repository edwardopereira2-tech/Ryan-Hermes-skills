# Grafana 13 + Zabbix dashboard visual tuning

Use when Ryan asks to make an existing Grafana dashboard clearer, prettier, or easier for NOC operators to understand.

## Workflow

1. **Inspect the dashboard before changing it**
   - Prefer Grafana API if authenticated; otherwise inspect the Grafana SQLite DB on the server.
   - Grafana 13 may store dashboards in unified `resource` storage, not the legacy `dashboard` table.
   - Query by UID and parse `value`; the dashboard spec is usually under `spec`.
   - For Zabbix-backed panels, inspect `spec.elements[*].spec.data.spec.queries` for group/host/item filters and explicit `itemids`.

2. **Create a backup first**
   - Copy `/var/lib/grafana/grafana.db` from the container/volume to a timestamped backup path before edits.
   - Also keep a JSON export of the dashboard before patching when possible.

3. **Make visual improvements that preserve metrics**
   - Do not change datasource queries unless the user asked for data/model changes.
   - When Ryan asks for a "métrica visual" or says "apenas no Grafana", do **not** create Zabbix items, calculated items, triggers, templates, or discovery rules. Implement the calculation only in Grafana panel queries/transformations/expressions.
   - For disparity panels such as RSSI Chain 1/2/3, prefer a Stat-style panel that shows only the numeric value (e.g. `max(chain1, chain2, chain3) - min(chain1, chain2, chain3)`) and uses value color thresholds; do not add text statuses like OK/Atenção/Crítico unless Ryan explicitly asks.
   - If Ryan authorizes removing old metrics, remove/replace obsolete visual panels after backing up the dashboard, while preserving source queries used elsewhere.
   - Rename anonymous/numeric panels to human-readable operational names.
   - Add dashboard description and tags.
   - Add panel descriptions explaining what the metric means and what to look for.
   - Reorganize layout into blocks, typically:
     - top status/header
     - radio/equipment health
     - availability/latency
     - RSSI/modulation/throughput
     - switch/uplink details
     - historical events/tables
   - Set transparent panels to false when readability is poor.
   - Tune stat/gauge thresholds for obvious operational ranges (temperature, loss, latency), but avoid inventing alert policy.
   - Replace aggressive saved `refresh`/`autoRefresh` of `5s` with `30s` when present; also tell Ryan if the URL still contains `refresh=5s` because that overrides saved dashboard defaults in the browser.

4. **Patch safely**
   - Validate JSON by loading it after serialization before writing back.
   - If editing unified resource storage, write the changed dashboard back into the wrapper's `spec` when the row has a wrapper object.
   - Restart Grafana after SQLite DB replacement so it reopens the DB cleanly.

5. **Validate after writing**
   - Re-read the dashboard from DB and confirm title, panel count, and sample renamed panels.
   - Check Grafana health with a local HTTP request such as `curl -o /dev/null -w 'HTTP %{http_code}\n' http://127.0.0.1:3000/login`.
   - Report concrete evidence: backup path, title before/after, panel count, panels renamed, HTTP status.

## Docker SQLite permission pitfall

When using `docker cp` to replace `grafana.db`, the file can end up owned by the SSH user (for example `cbmtech:cbmtech`). Grafana may then restart-loop with:

```text
unable to open database file: out of memory (14)
```

This can be misleading: in this case it is a SQLite open/permission problem, not actual RAM exhaustion.

Fix ownership on the host volume path, then restart Grafana:

```bash
GDATA=$(docker inspect grafana --format '{{range .Mounts}}{{if eq .Destination "/var/lib/grafana"}}{{.Source}}{{end}}{{end}}')
sudo chown 472:0 "$GDATA"/grafana.db*
sudo chmod 640 "$GDATA"/grafana.db*
docker restart grafana
curl -sS -m 8 -o /dev/null -w 'HTTP %{http_code}\n' http://127.0.0.1:3000/login
```

If the container is restart-looping, `docker exec` will fail; inspect/fix the mounted host volume path instead.

## Reporting style Ryan expects

Be action-oriented and concise:

- State that the dashboard was changed only after validation.
- Include the new URL with `refresh=30s` if the original URL used `refresh=5s`.
- Include a short before/after table only when it clarifies the change; avoid long reports unless Ryan asks.
- Include the backup path for Grafana/Zabbix changes.
- Do not add automatic English/Portuguese translation blocks.
- Mention any incident/fix (such as `grafana.db` ownership) plainly, without exposing secrets.
