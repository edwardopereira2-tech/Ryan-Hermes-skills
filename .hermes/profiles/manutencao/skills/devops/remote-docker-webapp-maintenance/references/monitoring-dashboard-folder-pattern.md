# Monitoring dashboard folder pattern

Use this when adding a troubleshooting/monitoring dashboard inside a small Dockerized operations webapp that already has multiple dashboard views.

## Lesson from CBM TECH map dashboard

When the user asks to integrate a troubleshooting dashboard into an existing monitoring system, do not collapse every equipment's full detail into one giant all-in-one page unless explicitly requested. Prefer a folder/index pattern:

1. Landing/home card links to a new dashboard area, e.g. `/troubleshooting`.
2. `/troubleshooting` acts like a folder/index of equipment dashboards with compact status cards and filters.
3. Each equipment gets its own detailed route, e.g. `/troubleshooting/CA-01`, `/troubleshooting/TE-02`.
4. The detailed page carries the full troubleshooting view for that equipment only.

## Detail page content that worked well

For radio + switch onboard troubleshooting, a useful per-equipment page includes:

- TMU online/offline, ICMP loss, latency.
- SNMP/data age/stale indicators so old green values do not look current.
- Uptime color bands for reboot detection.
- RSSI min and RSSI chain delta.
- RSSI per chain for both TMU and HBS/TBS.
- TX power, temperature, throughput DL/UL, modulation DL/UL with color mapping.
- HBS/TBS connected code translated to a readable name.
- RF quality/degradation counters when available: UAS, ES, SES, BBE, Integrity, RSL/TSL min/max, RSL/BBER thresholds.
- Active Zabbix problems, deduplicated so multi-function triggers do not repeat the same problem many times.

## Switch port presentation

For switch onboarding/troubleshooting, the user preferred the Grafana-style switch table instead of small per-port cards. Use a row per port and columns like:

- Porta
- Status
- Speed
- Duplex
- Entrada
- Saída
- InErrors
- Unicast In/Out

This is more useful than a grid of port badges because operators can compare all metrics per port in one line.

## Visual balance

Avoid polluting the operations page with too many charts/cards. Put the overview/index in a compact folder, and reserve dense information for the selected equipment's detail page. Use colors as operational signals, not decoration.
