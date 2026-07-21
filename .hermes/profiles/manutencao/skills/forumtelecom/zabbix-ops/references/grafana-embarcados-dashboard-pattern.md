# Grafana Embarcados dashboard pattern

Use for Ryan's Grafana folder `Embarcados` on `10.148.8.27` when cloning or auditing dashboards backed by Zabbix.

## Current canonical model

- Canonical dashboard: live dashboard titled `CA-01` (do not assume a fixed UID; as of 2026-07-20 it was `ad9t4w7`).
- Backup dashboard: `CA-01 - BKP` may exist separately (as of 2026-07-20 it used the older UID `6d53b958-8940-4821-ac6d-0e5ab09596d5`). Preserve backup dashboards unless Ryan explicitly asks to overwrite/delete them.
- Folder: `Embarcados` (`bfng9u15xcpa8c`).
- Current model shape: 19 panels on the live `CA-01`.
- Current host pattern: **only** `TMU_<LOCAL>` + `SWITCH_<LOCAL>`.
- Do **not** keep `TBS_TW_*` targets in Embarcados dashboards unless Ryan explicitly changes the model again.
- `Temp Radwin` belongs to the local `TMU_*` host, not to `TBS_TW_01`.

Examples:

| Dashboard | TMU host | Switch host |
|---|---|---|
| `CA-02` | `TMU_CA_02` | `SWITCH_CA_02` |
| `CB-530` | `TMU_CB_530` | `SWITCH_CB_530` |
| `TE-136` | `TMU_TE_136` | `SWITCH_TE_136` |

## Safe workflow

1. Inspect the current live `CA-01` first; do not rely on older memory of its panel targets.
2. Query Grafana 13 unified resource storage (`resource` table), not only the legacy `dashboard` table.
3. Back up `/var/lib/grafana/grafana.db` before changing dashboards:
   ```bash
   TS=$(date +%Y%m%d_%H%M%S)
   docker cp grafana:/var/lib/grafana/grafana.db "/home/cbmtech/grafana-backups/grafana-before-embarcados-$TS.db"
   gzip -f "/home/cbmtech/grafana-backups/grafana-before-embarcados-$TS.db"
   chmod 600 "/home/cbmtech/grafana-backups/grafana-before-embarcados-$TS.db.gz"
   ```
4. Clone `CA-01` JSON into target dashboards while preserving target UID/name/creation timestamp/folder annotation.
5. Replace references:
   - `TMU_CA_01` → `TMU_<TARGET>`
   - `SWITCH_CA_01` → `SWITCH_<TARGET>`
   - `CA-01`/`ca-01`/source UID → target title/slug/UID
6. Strip hard-coded `http://<ip>:3000` prefixes from dashboard links.
7. After direct DB replacement, repair permissions and restart Grafana:
   ```bash
   docker exec -u 0 grafana sh -lc 'chown -R 472:0 /var/lib/grafana; chmod 770 /var/lib/grafana; find /var/lib/grafana -type d -exec chmod u+rwx,g+rx {} +; find /var/lib/grafana -type f -exec chmod u+rw,g+r {} +; chmod 660 /var/lib/grafana/grafana.db'
   docker restart grafana
   ```
8. Validate:
   - `/api/health` returns `database: ok`.
   - Wrong-password login returns `401`, not `500`.
   - Every Embarcados dashboard returns `200` or `302`.
   - Every dashboard has 28 panels.
   - No target dashboard contains source refs (`TMU_CA_01`, `SWITCH_CA_01`, `CA-01`) except CA-01 itself.
   - No target uses `TBS_TW_*` under the current model.
   - `grafana.db` is writable by uid 472.
   - Logs have no `readonly database`, `unable to open database`, `out of memory`, or `status=500` errors.

## Pitfalls learned

- Earlier dashboards had `Temp Radwin` pointing at `TBS_TW_01`; Ryan corrected the intended model by manually editing dashboards. Treat the live CA-01 as authoritative.
- Grafana can stay online but login can fail with `Internal Server Error` if SQLite files are not writable by the Grafana user after DB copy.
- Some dashboards had TBS-specific variants (`TBS_TW_03`, etc.); do not preserve them unless the live CA-01 model includes TBS again.
- When cloning the live CA-01 model to other Embarcados, CA-01-specific advanced panels need matching Zabbix collection on the target TMUs. The practical fix used on 2026-07-20 was: create dependent items `Rate DL Code`, `Rate UL Code`, `RSSI Visao TMU - TMU Chain3`, and `RSSI Visao TMU - HBS Chain3` for each target TMU from existing masters (`Rate DL`, `Rate UL`, `TMU RSS Raw`), generate per-dashboard Siklu collector configs under `/home/cbmtech/siklu-zabbix/configs-embarcados/`, and run `/home/cbmtech/siklu-zabbix/run_embarcados_collectors.py` from cron every 5 minutes with `flock`. Use a low per-radio timeout and sequential/low-concurrency collection; radios intermittently return `None` from `/api/v1/monitor` or time out when hit in parallel. Some dashboards can still show No data if the actual Zabbix host/switch is offline/disabled or lacks the expected switch interface items.
- Do not let cloned Embarcados depend on CA-01 radio IP. Audit dashboard JSON for hardcoded `https://10.148.100.* /login` links and replace each non-CA-01/non-backup dashboard with its own `TMU_<dashboard>` interface IP. Also audit duplicate TMU interface IPs before generating collector configs; e.g. `TMU_CB_546` was found cloned to `10.148.100.1` and corrected to the paired-site pattern `10.148.100.19`.
- For `RSSI Visao TMU - TMU Chain3`, do not use `TMU RSS Raw` as the master item. It must use the same host's `MU RSS Comprimido (Direto TMU)` master with preprocessing offset 2, like CA-01; otherwise byte 2 of `TMU RSS Raw` is often `00` and every cloned dashboard shows TMU Chain3 as `0`. On 2026-07-20 the fix was `UPDATE items child JOIN hosts h JOIN items master ... SET child.master_itemid=master.itemid WHERE child.name='RSSI Visao TMU - TMU Chain3' AND master.name='MU RSS Comprimido (Direto TMU)'`, then restart `zabbix-server` to clear config cache and run collectors once.
