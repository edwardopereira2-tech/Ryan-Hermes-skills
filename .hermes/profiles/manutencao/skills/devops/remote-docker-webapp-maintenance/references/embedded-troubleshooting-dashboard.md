# Embedded troubleshooting dashboard pattern

Use when the user wants to integrate a compact operational troubleshooting view into an existing Dockerized FastAPI monitoring dashboard instead of adding more panels to Grafana/Zabbix.

## Goal

Create a third view inside the existing monitoring webapp that summarizes radio + switch health without visual clutter. Keep Grafana as the deep-dive source, but make the internal dashboard a fast triage layer.

## Recommended shape

Routes:

- `GET /troubleshooting` — HTML template served by FastAPI.
- `GET /api/troubleshooting-data` — compact JSON for cards.
- Add a landing-page card linking to `/troubleshooting` alongside existing views.

UI:

- One card per equipment/site.
- Use filters for family/status/search instead of adding many sections.
- Prefer compact KPIs and color cues over dense charts.
- Refresh every 30s unless the existing app uses a different operational cadence.

Useful fields per card:

- tag/family/number
- TMU host and switch host
- TMU ping/loss/latency/uptime
- temperature
- throughput DL/UL
- modulation DL/UL
- connected HBS/TBS/base code mapping
- RSSI by chain and minimum RSSI
- switch port status/speed/duplex/errors for expected onboarding ports
- active problem counts, deduplicated by event/problem id
- data age / stale flags for TMU and switch

## Visual thresholds that worked well

RSSI:

- `>= -65 dBm` green
- `-75..-65 dBm` orange/warning
- `< -75 dBm` red

Temperature:

- `< 48°C` green
- `48..59°C` yellow
- `>= 60°C` red

Uptime after reboot:

- `< 600s` red
- `600..1800s` orange/yellow
- `> 3600s` green/stable

Traffic/uplink:

- Use bps units explicitly.
- Color high utilization based on the link capacity in that deployment; do not hardcode if the port/uplink may vary.

Staleness:

- Show a visible badge when SNMP/Zabbix data age exceeds a short threshold such as 5 minutes.
- This prevents old green values from misleading operators during outages.

## Backend data collection notes

For Zabbix MySQL-backed dashboards:

- Build host pairs by convention, e.g. `TMU_CA_01` -> `SWITCH_CA_01`.
- Fetch all relevant item metadata in one query, then fetch latest values by history table according to `value_type`:
  - `0` -> `history`
  - `1` -> `history_str`
  - `3` -> `history_uint`
  - `4` -> `history_text`
- Use `JOIN (SELECT itemid, MAX(clock)...)` per history table rather than per-item queries when the fleet is moderate/large.
- Track `now - clock` per host/card for stale badges.
- Deduplicate active problems with `COUNT(DISTINCT p.eventid)` or equivalent. Joining triggers/functions/items can otherwise multiply the same problem.

## Implementation workflow

1. Back up `main.py` and any edited templates under `app/backups/` with a timestamp.
2. Add the HTML template under `app/templates/`.
3. Add route/API code to the FastAPI app.
4. Add a card on the authenticated landing page.
5. Syntax-check with `PYTHONPYCACHEPREFIX=/tmp/pycache-check python3 -m py_compile main.py`.
6. Restart only the target container.
7. Verify:
   - unauthenticated route redirects to `/login`
   - login works
   - `/troubleshooting` serves the template
   - `/api/troubleshooting-data` returns non-empty equipment data
   - browser console has no JS errors
   - visual screenshot confirms legibility and low clutter

## Pitfalls

- Avoid turning the internal dashboard into a second Grafana. If the user says “não quero poluir muito”, use cards, filters, and badges; keep historical graphs in Grafana/deep-dive pages.
- Always include data-age/stale indicators when using last values. Otherwise old RSSI/throughput can stay green while the device is unreachable.
- Problems joined through `functions` can appear duplicated; dedupe before showing counts.
- Keep secrets out of final reports and skill notes; mention credential presence only if necessary.
