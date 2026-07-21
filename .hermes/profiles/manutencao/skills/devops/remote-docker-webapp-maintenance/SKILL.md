---
name: remote-docker-webapp-maintenance
description: "Maintain small web applications running in Docker on remote SSH hosts: locate containers/source binds, make safe edits, add lightweight API/UI features, restart containers, and verify with HTTP/API checks."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [ssh, docker, fastapi, webapp, maintenance, remote-server]
    created_by: agent
---

# Remote Docker Webapp Maintenance

Use this skill when the user asks to change a dashboard, monitoring UI, or web app running inside Docker on a remote SSH host, especially when the app is bind-mounted from a source directory and needs small HTML/CSS/JS/Python edits, or when a Dockerized Zabbix dashboard/widget needs a safe database-backed configuration adjustment.

## Operating principles

- Work against the live source of truth, not assumptions. First identify the container, image, ports, mounts, and source directory.
- Make timestamped backups before editing live files on a remote server.
- Prefer bind-mounted source edits when Docker shows the app directory is mounted into the container.
- Verify with real HTTP/API requests and container logs before reporting success.
- For dashboard slowness on small FastAPI/Zabbix apps, measure authenticated page/API timings separately. Heavy polling endpoints often hide behind fast HTML routes; add short TTL response caches (1–2s for live equipment/assets, longer 5–30s for folder/index summaries) and remove unnecessary blocking upstream calls before blaming the web server.
- Avoid exposing secrets from compose files, env files, or logs. Mention only whether a credential exists, not its value.

## Discovery workflow

1. Confirm access and list containers:

   ```bash
   ssh <alias> 'hostname; docker ps --format "table {{.Names}}\t{{.Image}}\t{{.Ports}}\t{{.Status}}"'
   ```

2. Locate likely source files:

   ```bash
   ssh <alias> 'find /home/<user> -maxdepth 4 -type f \( -name "docker-compose.yml" -o -name "compose.yml" -o -name "*.html" -o -name "*.py" -o -name "*.js" \) 2>/dev/null | head -200'
   ```

3. Inspect mounts and compose to confirm whether edits are live-mounted:

   ```bash
   ssh <alias> 'docker inspect <container> --format "{{json .Mounts}}"'
   ssh <alias> 'cat /path/to/docker-compose.yml'
   ```

4. Read the target templates/app code and search for exact strings/icons/routes. For template-only changes, identify the route and file that serves the page.

## Safe edit workflow

1. Back up every live file before patching:

   ```bash
   ssh <alias> 'cp /path/app/main.py /path/app/main.py.bak-$(date +%Y%m%d%H%M%S) && cp /path/app/templates/page.html /path/app/templates/page.html.bak-$(date +%Y%m%d%H%M%S)'
   ```

2. For non-trivial multi-line remote edits, create a local patch script, copy it with `scp`, and run it remotely. This avoids fragile nested shell quoting.

3. For Python web apps, syntax-check with a writable pycache location if the app tree has root-owned `__pycache__` from Docker:

   ```bash
   ssh <alias> 'PYTHONPYCACHEPREFIX=/tmp/pycache-check python3 -m py_compile /path/app/main.py'
   ```

4. Restart the container only when required. Bind-mounted FastAPI/Uvicorn without reload normally needs a restart:

   ```bash
   ssh <alias> 'docker restart <container> && sleep 3 && docker ps --filter name=<container> --format "{{.Names}} {{.Status}}"'
   ```

## Adding lightweight dashboard CRUD/options

For small dashboards that need a “Novo Equipamento”, “Nova Base”, or similar manual option:

- Add a small persistent JSON file under the app data directory when a full database migration would be overkill.
- Add Pydantic request models plus POST/GET endpoints that validate/normalize input server-side.
- Build additions into the dashboard UI itself. Do not rely on browser `prompt()` flows for operational dashboards; users expect an embedded modal/form with fields, validation/status text, and refresh-on-save.
- If a manual record represents something that can exist in live monitoring later, make it dynamic: map the user-facing tag to likely live host names, fetch the same live metrics/items as native records, and let the live record win when present.
- For dynamic front/service dashboards, separate “equipment” from “base mapping”: provide a way to add/update base code → base name/front mappings, then use those mappings when interpreting live SNMP/item values.
- Merge manual fallback records into the existing API response only when no live record for that tag exists; keep static fallback visibility until the live host appears.
- Add an obvious manual/dynamic marker/badge only when it helps operators understand provenance.

## Adding lightweight login and landing-page selection

For small internal FastAPI dashboards where the user asks for “acesso por usuario e senha” plus a first screen to choose between views:

- Prefer simple signed-cookie session auth when the app has no existing user database: username/password/secret from environment variables, `HttpOnly` + `SameSite=Lax` cookie, HMAC signature, and a finite TTL. Avoid storing plaintext session data server-side unless the app already has persistence for that.
- Add middleware that lets `/login`, `/static`, and `/favicon.ico` pass through, redirects HTML requests to `/login?next=...`, and returns `401` JSON for `/api/...` when unauthenticated. This prevents background API polling from receiving login HTML.
- If `/` currently serves the main dashboard, move the dashboard to a stable route such as `/map` and make `/` the authenticated landing page with cards/buttons for each view. Update cross-links in templates so operators can move between “Início”, “Mapa”, and the specialized dashboard.
- For the authenticated landing page, look for an existing client/company logo already in sibling Docker apps or static assets before inventing a generic icon. Copy the logo into the current app’s served static directory and reference it via `/static/...`; verify it returns `200`.
- Keep landing copy concise for wall/operations displays. If the user asks to remove explanatory phrases, remove them entirely rather than replacing them with vague filler text.
- Do not force a copied logo into the authenticated landing page if it renders poorly at dashboard scale; prefer a clean icon/mark and validate visually. If the user rejects a logo, remove the logo reference from the template rather than leaving a broken/static asset dependency.
- For login pages on these internal dashboards, use a minimal dark-blue card when the user asks for a cleaner login: brand/mark + “Central de Monitoramento” + username/password fields only. Remove explanatory phrases such as “Acesso restrito” and “Entre para acessar...” when requested; do not replace them with other filler text.
- Put credentials and session secret in `docker-compose.yml` environment variables; generate a random secret rather than reusing a human password. Do not print secret values in the final report unless the user needs them and they are already part of the requested access details.
- For form parsing without adding dependencies, a FastAPI handler can read `await request.body()` and parse with `urllib.parse.parse_qs`; use `secrets.compare_digest` for password comparison.
- Expect existing open browser tabs or wall displays to generate `401 Unauthorized` log entries after auth is added until they are refreshed and logged in. Verify new authenticated requests separately before treating those old polling 401s as a deployment failure.

## Visual tuning for operations dashboards

When changing a monitoring/fronts/troubleshooting dashboard for readability:

- Verify the rendered page visually, not only with HTML/CSS greps. Use a browser snapshot/screenshot through an SSH local port forward when the app is remote.
- Prefer a folder/index of equipment-specific dashboards for troubleshooting over one screen containing every equipment's full detail. The index should help select the asset; the per-equipment dashboard should carry the rich telemetry.
- Keep operations dashboards compact. Avoid large empty panels, redundant subtitles, and small metadata clutter under the equipment tag. For this user, do not show “data age” / SNMP-age text on the visible dashboard unless explicitly requested.
- Use the equipment image/icon that matches the asset type (e.g. CA/TE/EH/MN images from the fronts dashboard) instead of generic debug/medical icons.
- Put the connected base/TBS name in one large, centered, highly visible block. Do not duplicate the base again inside RF/detail cards.
- For RF channels, display paired channels in the same block with each pair stacked vertically: TBS C1 above TMU C1, TBS C2 above TMU C2, etc.; use “TBS” rather than “HBS” in this UI. Title the block simply “Canais RF”.
- Keep the “RF / Rádio” and “Canais RF” blocks symmetric in width when possible; avoid one wide block beside a narrow floating block.
- For RF modulation blocks, include the theoretical AC protocol throughput next to the modulation label (e.g. `1x 256-QAM 40MHz` plus `162 Mbps teórico AC`) so operators see both current modulation and expected capacity.
- For RF quality counters (UAS/ES/SES/BBE/Integrity/thresholds), use the available space: grid them as readable rectangular cells, and when counters are non-zero show a compact history/time line using the item clocks. Do not render label+value as one phrase like `UAS 0`; operators read that as sentence text. Use a small uppercase label and a large separated value. For this user's UAS/ES/SES/BBE counters, color `0` green and any non-zero value red.
- For paired RF channels in troubleshooting dashboards, label chains as `TBS CH1` / `TMU CH1` (CH between C and number) and remove low-value connector text such as `canal 1`, `canal 2`, etc. when it clutters the channel cards.
- For Zabbix problems named “Queda intermitente detectada no Link de Rádio”, explain it operationally as RF-link instability/micro-outage, not necessarily a permanent outage. In this environment it is driven by `Segundos Indisponíveis - Janela Atual` / `radwin.uas.janela.atual`: trigger when value `> 0`, recovery when it returns to `0`; common causes include RF oscillation, sync loss, interference, weak RSSI, unstable modulation, alignment, weather/obstruction, or power/configuration issues.
- For temperature, prefer a compact rounded gauge instead of a large empty card. Use color ranges: blue <10°C, green 10–35°C, yellow 36–47°C, orange 48–54°C, red ≥55°C; omit verbose legends unless requested.
- Uptime should be two separate visual blocks (TMU and switch), with triggers: red up to 10 minutes, yellow up to 30 minutes, green after 30 minutes.
- Switch details should be compact and table-like, similar to Grafana: one row per port with status, speed, duplex, input, output, and CRC. If the Zabbix item is named `Erros de entrada (InErrors)`, label it as CRC in this user-facing dashboard when requested.
- Put switch port table and active-problems panel side-by-side when space allows; give the problems panel an internal scrollbar so it does not stretch the full page.
- If adding controls that would write to radios (e.g. desired TX power + apply button), build the UI only until the SNMP write OID/community, safe range, and confirmation behavior are known; do not perform live RF writes without explicit details and confirmation. Keep this TX configuration card compact, distinct, and on the right; remove explanatory legend text unless the user asks for it.
- When enabling a confirmed TX-power SNMP write in a Dockerized dashboard, add a server-side POST endpoint rather than doing SNMP from the browser. Resolve the target host/interface/OID and SNMP community from Zabbix DB/macros or environment, validate a conservative dBm range, redact community in logs/responses, require a browser confirmation, and install `snmpset` in the app image (`apt-get install -y --no-install-recommends snmp`) so the endpoint survives container rebuilds. Verify syntax/range errors and HTTP/log health without issuing a real write unless the user explicitly asks for a live test.
- For any editable input inside an auto-refreshing dashboard (TX power, filters, notes, thresholds), protect operator typing from the refresh loop. Do not blindly `innerHTML` the panel every interval while the input is focused; either skip render when `document.activeElement` is the input, store a draft value on `input`, and restore it after render, or update only text nodes outside the control. Verify by typing a value, waiting longer than the refresh interval, and confirming the value remains.
- When the user asks for fullscreen “in all tabs” of a dashboard system, add a reusable fullscreen control to every main served template/view, not only the current page. Use `document.documentElement.requestFullscreen()` / `document.exitFullscreen()`, update the button label on `fullscreenchange`, and verify each route returns the marker and HTTP 200. See `references/dashboard-auto-refresh-input-and-fullscreen.md` for the implementation pattern.
- When the user asks to remove an experimental map/dashboard feature because it “não ficou bom” and will be redeveloped later, remove it cleanly instead of only hiding controls: delete panel markup, event listeners, state variables, update calls, and single-purpose bundled plugins; then verify the removed feature strings are absent from served HTML/JS. If a nearby minimize/collapse button disappeared, restore it as a high-contrast labeled button, not icon-only. See `references/map-dashboard-control-panel-cleanup.md`.
- When the user calls a dashboard “disforme”, “bagunçada”, or says blocks do not fit, stop tweaking individual cards and switch to a fixed named CSS grid (`grid-template-areas`) with deliberate rows/columns. Put Status/Uptime in a left stack, base in the top center, TX configuration in the top right, RF/channel blocks in the middle, and switch/problems at the bottom. Verify visually because invalid `grid-template-areas` quoting can silently create large holes.
- When the user asks for precise block resizing, do it one change at a time and verify with rendered `getBoundingClientRect()` measurements, not just CSS text. If the user says “não mudou nada”, force a visible grid-area/span change, check cache/localStorage/edit-mode state, and report the actual pixel widths/positions only after the browser reflects the new layout.
- If adding an edit/resizable layout mode, keep edit mode on the same CSS grid. Do not switch the dashboard to flex or apply new fixed widths when the user clicks “Editar layout”; that causes an immediate reshuffle. Add resize affordances to panels only, save layout under a versioned key, and prefer height-only persistence unless column-span editing is implemented.
- On light backgrounds, equipment/machine names must be high-contrast: use black or near-black text, larger font weight/size, and avoid pale gray labels. Small uppercase equipment tags are often the first thing operators read from a distance.
- Add subtle shadows to cards, labels, and images when the user asks for “destaque”, “sombreamento”, or says text is hard to see. Prefer white/near-white cards with soft slate/blue shadows for a clean operations display.
- Treat legibility corrections as priority fixes: update `.tag-label`, card background/border, base labels, and image drop-shadows together so the dashboard stays visually coherent.

## Integrating troubleshooting dashboards into operations systems

When adding a troubleshooting dashboard to an existing monitoring app that already has multiple dashboard views, avoid putting every equipment's full detail into one crowded all-in-one screen unless the user explicitly asks for that. Prefer a Grafana-like folder pattern:

1. Add one card on the home/landing page for the troubleshooting area.
2. Make that route a folder/index of equipment dashboards with compact cards and filters.
3. Give each equipment its own detailed route, e.g. `/troubleshooting/CA-01`.
4. Put the rich radio/switch details only on the selected equipment page.

For switch onboarding/troubleshooting, prefer a Grafana-style table over a badge grid: one row per port with compact columns for status, speed, duplex, input/output traffic, and CRC/errors. This matches operator expectations and makes port comparison easier. If many active problems can appear, use a bounded scrollable problems panel and place it beside the compact switch table when it helps keep the dashboard above the fold.

For the user's current visual preferences on per-equipment troubleshooting dashboards — equipment image instead of generic icon, large centered base/TBS, separate uptime blocks, temperature gauge color bands, RF block layout, and avoiding visible data-age labels — see `references/operations-troubleshooting-dashboard-design.md`.

See `references/monitoring-dashboard-folder-pattern.md` for the detailed pattern and suggested radio/switch fields.

For the user's Siklu/Radwin embedded troubleshooting dashboards, including 1-second trapper collectors, active-only problem filtering, UAS increment triggers, TE-136-style switch port names, and preserving red/green folder accents without badges, see `references/siklu-troubleshooting-1s-and-switches.md`.

## Embedded troubleshooting views inside monitoring dashboards

When the user wants troubleshooting inside the existing Dockerized monitoring system rather than more Grafana panels, integrate a compact internal view instead of duplicating full Grafana complexity. See `references/embedded-troubleshooting-dashboard.md` and `references/operations-troubleshooting-dashboard-design.md` for worked patterns and user-specific visual preferences.

- Add a new authenticated route and landing-page card beside existing views, e.g. `/troubleshooting` next to `/map` and `/frentes`.
- Do not turn the route into one giant all-equipment telemetry wall. Make it a folder/index of equipment dashboards, then open a per-equipment detail page such as `/troubleshooting/CA-01`.
- Keep the folder page low-clutter: compact searchable cards with family filters. For this user, do not show status badges/tags such as “Crítico”, “Atenção”, or “OK” on the troubleshooting folder cards; an asset may simply be powered off. Avoid redundant footer text like `SW down 0 • erro 0`.
- Put rich radio + switch onboarding details only on the individual equipment page: ICMP, loss, uptime, RSSI chains, modulation, throughput, connected base/TBS, RF quality counters, switch port status/speed/duplex/traffic/CRC, and active problems. In RF quality counters, prefer compact chips with label on the left and value on the right rather than combined phrases like `UAS 0`.
- In switch port tables, title the panel simply “Switch”; when a port is down, show Speed as `--`, and include all detected/supported switch ports (e.g. Gi1/0/1 through Gi1/0/10) even when disconnected/no traffic.
- Preserve visual triggers the user values: uptime color bands, RSSI thresholds, temperature gauge thresholds, port down/error color, and modulation value mappings.
- Do not show data-age/SNMP-age text in the visible dashboard unless the user explicitly requests it. Stale detection can exist internally, but this user rejected visible age labels as clutter.
- Deduplicate Zabbix active problem counts by event/problem id; joins through functions/triggers can multiply one incident.
- When displaying Zabbix problems in the dashboard, filter active problems explicitly (`problem.r_eventid IS NULL` in SQL, or the equivalent active-only API query) so resolved Zabbix events disappear from the dashboard instead of remaining as historical alarms.
- For high-frequency external `zabbix_sender` collectors, remember trapper items have `delay=0` by design; the send loop controls update rate. If only a subset of template keys exists, send only those keys or treat `processed > 0` carefully, otherwise `zabbix_sender` can return non-zero because unknown keys failed even though the dashboard metrics were stored.

## Zabbix SNMP template item maintenance

For Dockerized Zabbix template/item work, especially adding SNMP OIDs to an existing template:

- Probe the OID from the Zabbix/server network first with `snmpget` and `snmpwalk`; table roots may fail on exact GET with `genError` while the walk succeeds.
- When adding a compressed/table OID, prefer one verified raw master item first (`type=SNMP agent`, `value_type=Text`, `snmp_oid=walk[...]`) before creating many dependent metrics. Verify `history_text` and `item_rtdata.error` on an inherited real host.
- Use the Zabbix API to create/update items when possible, then reload the server config cache with `docker exec zabbix-server zabbix_server -R config_cache_reload`.
- For Radwin compressed interface OIDs, decode returned Hex-STRINGs by byte length: 37 bytes = Ethernet ODU interface, 53 bytes = Air interface; parse 4-byte fields as unsigned big-endian and RSL/TSL 1-byte fields as signed. See `references/zabbix-radwin-compressed-snmp.md` for the field map and example workflow.
- When the user asks to reduce Zabbix SNMP load, produce a decision list rather than a raw item dump. Separate direct SNMP items from dependent/trapper/calculated items; dependent items do not add SNMP requests. Audit duplicate normalized OIDs, aggressive intervals, runtime `item_rtdata.error`, and linked-host inherited counts before recommending removals. See `references/zabbix-template-snmp-audit.md` for the SQL/Python workflow and report shape.

## Zabbix dashboard/widget maintenance

For Dockerized Zabbix dashboard changes, especially Top hosts widgets, do not rely only on browser clicks if direct inspection is available. Zabbix 7 stores dashboard host membership in `widget_field` rows named like `hostids.N` with `value_hostid=<hostid>`.

- Discover `dashboard`, `dashboard_page`, `widget`, and `widget_field` rows for the named dashboard/widget before editing.
- Back up affected Zabbix tables with table-specific `mysqldump --where` predicates; do not use a `hostid` predicate against `widget` because that table has no `hostid` column.
- Use `--no-tablespaces` if the MySQL user lacks PROCESS privilege during dump.
- If a host is already present in the widget but not monitored, check `hosts.status`; `0` means enabled, `1` means disabled.
- To remove hosts from one widget only, delete the matching `widget_field` rows for that `widgetid`/`value_hostid`, not the host itself.
- Reload Zabbix server config cache after DB-backed changes: `docker exec <zabbix-server> zabbix_server -R config_cache_reload`.
- See `references/zabbix-dashboard-widgets.md` for a worked Zabbix 7 workflow and SQL verification queries.

## Verification checklist

- Fetch the page and assert changed text/buttons are present and old text is absent.
- For authenticated dashboards, verify both negative and positive paths with curl: unauthenticated page redirects to `/login`, unauthenticated API returns `401`, bad login returns `401`, good login stores cookies with `curl -c`, and authenticated requests with `curl -b` can load each protected page/API.
- Hit any new API endpoint with a temporary test record, confirm it appears in the data endpoint, then clean it up.
- Check container logs after restart and endpoint calls.
- If changing a visual dashboard, use an SSH local port forward plus browser snapshot/screenshot to verify the actual rendered layout, not just HTML text.
- If cleanup requires container permissions because files were created as root inside a bind mount, run cleanup through `docker exec <container> ...` rather than host Python.

## References

- `references/fastapi-dashboard-bindmount.md` — condensed example for a FastAPI dashboard bind-mounted into Docker, including manual JSON-backed additions and root-owned bind-mount pitfalls.
- `references/zabbix-dashboard-widgets.md` — Zabbix 7 dashboard/widget SQL workflow for safely adding/removing Top hosts widget members and enabling already-listed hosts.
- `references/zabbix-radwin-compressed-snmp.md` — Radwin compressed SNMP Hex-STRING table probing, Zabbix raw master item creation, and byte-level field decoding notes.
- `references/embedded-troubleshooting-dashboard.md` — pattern for adding a compact radio+switch troubleshooting view inside an existing Dockerized FastAPI monitoring dashboard.
- `references/operations-troubleshooting-dashboard-design.md` — user-specific visual/layout preferences for equipment troubleshooting dashboards: folder pattern, per-equipment pages, RF blocks, temperature gauge bands, uptime colors, compact switch table, and scrollable problems panel.
- `references/equipment-troubleshooting-dashboard-layout.md` — named-grid layout recipe and pitfalls for compact per-equipment RF/switch dashboards, including stacked uptime, right-side TX configuration, TBS/TMU channel pairs, temperature gauge bands, and AC modulation throughput mapping.
- `references/dashboard-auto-refresh-input-and-fullscreen.md` — implementation pattern for preserving editable inputs during dashboard auto-refresh and adding a fullscreen button across all main routes/templates.
- `references/local-network-dashboard-deploy.md` — direct-LAN SSH deploy pattern for Dockerized dashboards: inspect bind mounts, preserve live template additions, verify protected routes with cookie-authenticated curl, and distinguish old unauthenticated polling from real route failures.

## Pitfalls

- Shell heredocs nested inside SSH are brittle. Prefer writing a local script and `scp`ing it to the server.
- Docker-created files on bind mounts may be owned by root, causing host-side cleanup or py_compile writes to fail. Use `PYTHONPYCACHEPREFIX` for syntax checks and `docker exec` for cleanup/writes when needed.
- Hiding a UI icon is not the same as disabling behavior. If removing a sound/mute button, also default sound state to muted or remove sound calls.
- When removing alert/bell UI, check for badges/drawers/event logs that may still appear via CSS/JS.
