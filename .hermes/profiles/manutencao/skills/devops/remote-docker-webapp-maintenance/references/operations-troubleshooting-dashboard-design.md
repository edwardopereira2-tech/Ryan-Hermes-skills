# Operations troubleshooting dashboard design notes

Use these notes when adding a troubleshooting view to a small Dockerized monitoring web app, especially when integrating Zabbix/Grafana-style equipment dashboards into an existing map/fronts system.

## Structure

- Prefer a folder/index page plus one dashboard per equipment (`/troubleshooting` -> `/troubleshooting/CA-01`) instead of putting every equipment's full telemetry on one giant page.
- The folder page should be only a selector: searchable cards with tag, health, base, and a few summary signals.
- The equipment page should be the full troubleshooting dashboard for one asset.

## Layout preferences for this user

- Avoid visual clutter, but do not make the dashboard too shallow. Compact, information-rich blocks are preferred over generic summary cards.
- Do not show “data age”, “SNMP age”, or small explanatory text under the equipment tag unless explicitly requested. If stale-data detection exists, keep it internal or visually subtle.
- The equipment icon should match the asset image used in the fronts dashboard (`CA.png`, `TE.png`, `EH.png`, `mn.png`), not a generic icon like a stethoscope.
- The connected base/TBS should be large, central, and prominent, similar in visual importance to latency/temperature cards.
- Active problem count as a standalone KPI can be removed; show the problem list instead.
- Put active problems in a bounded scrollable panel so many problems do not stretch the page.

## RF section

Split RF into visual blocks rather than a dense text list:

- TX power
- Throughput DL/UL
- Modulation DL/UL
- RSSI min and chain delta
- RSSI by chain
- RSL/TSL min/max when available
- UAS / ES / SES / BBE / Integrity / thresholds when available

RSSI coloring:

- green: >= -65 dBm
- orange: -75 to -65 dBm
- red: below -75 dBm

## Temperature gauge

Temperature should look like a gauge/speedometer, not just a number.

Preferred ranges:

- blue: below 10°C
- green: 10–44°C
- yellow: 45–47°C
- orange: 48–54°C
- red: >= 55°C
- show 70°C as an operational upper reference/limit

## Uptime

Show TMU uptime and switch uptime as two separate Grafana-like blocks with visual thresholds:

- <= 10 min: red
- > 10 min and <= 30 min: yellow
- > 30 min: green

## Switch section

- Use a compact table, not a card per port.
- Prefer placing the switch table beside the active-problems panel when it helps fit the dashboard above the fold.
- Keep columns compact:
  - Porta
  - St
  - Speed
  - Dup
  - Entrada
  - Saída
  - CRC
- If the Zabbix item is named `Erros de entrada (InErrors)` but the user expects CRC, display the column as `CRC` while reusing that metric unless a true CRC item exists.
- Avoid exposing low-value packet counters unless requested; they can be removed from the primary table to fit the layout.

## Verification

After edits:

1. Syntax-check the FastAPI app if modified.
2. Restart the container if needed.
3. Verify authenticated HTML routes and JSON APIs with curl.
4. Open a real browser screenshot of at least one representative dashboard (e.g. CA-01).
5. Check browser console for JavaScript errors.
