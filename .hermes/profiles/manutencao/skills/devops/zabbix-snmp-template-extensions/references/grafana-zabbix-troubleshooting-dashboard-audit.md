# Grafana/Zabbix troubleshooting dashboard audit

Use when evaluating Grafana dashboards backed by Zabbix for operational troubleshooting (radio links, switches, onboarding, NOC views).

## Goal

Do not just visually inspect the dashboard. Verify whether the panels are backed by current, valid Zabbix data and whether the dashboard can guide a technician to a cause.

## Procedure

1. Access Grafana or its persisted dashboard store.
   - If browser access is blocked by DNS/auth but server access exists, inspect Grafana's DB/API/export instead of stopping at the UI.
   - For Grafana v13 unified storage, dashboards/folders may live in `resource` rows (`dashboard.grafana.app`, `folder.grafana.app`) rather than the legacy `dashboard` table.
2. Locate the folder and dashboard title/UID.
3. Export the dashboard JSON for analysis.
4. Summarize structure:
   - title, UID, folder, generation/API version;
   - time range and refresh interval;
   - panel count, query count, panel types;
   - hosts, groups, item filters, SQL panels, regex filters;
   - hard-coded assumptions (fixed uplink ports, fixed host names, fixed radio site code).
5. Validate Zabbix references:
   - every referenced host exists;
   - every referenced item exists;
   - runtime state/error from `item_rtdata` is clean;
   - latest value timestamp is recent relative to the item delay;
   - active problems are fetched and deduplicated.
6. Evaluate dashboard usefulness:
   - instant status: up/down, loss, latency, uptime, SNMP freshness;
   - radio RF: RSSI chains, chain imbalance/delta, TX power, modulation, throughput, RSL/TSL min/max;
   - radio errors: UAS, ES, SES, BBE, integrity, threshold exceeded counters;
   - switch onboarding: model/serial/firmware, port status/speed/duplex/errors, down/half-duplex/low-speed ports, top traffic, uplink clarity;
   - timeline context: loss/latency/RSSI/throughput/modulation/events/problems.

## High-value finding: stale data

Grafana panels using `lastNotNull` can display old SNMP values as if they are current. Always compare latest history timestamps to current time and item delay. If ICMP is current but SNMP metrics are hours old, flag it as dangerous for troubleshooting.

Recommend adding:
- `TMU SNMP atualizado?`
- `Switch SNMP atualizado?`
- `Última coleta rádio`
- `Última coleta switch`
- per-critical-panel data age, especially RSSI, throughput, modulation, temperature, TX power, and switch uplink traffic.

## Reporting format

Return a concise operational report:

- Dashboard evaluated: folder/title/UID.
- Current shape: panel count, query count, hosts, refresh/time range.
- What is good.
- Critical risks.
- Missing metrics for troubleshooting.
- Zabbix validation results: missing, unsupported, stale, active problems.
- Prioritized changes.
- State whether you changed anything or only audited.

## Example SQL fragments

Validate item existence and runtime state:

```sql
SELECT h.host, i.name, i.key_, i.delay, i.status, irt.state, irt.error
FROM hosts h
JOIN items i ON i.hostid = h.hostid
LEFT JOIN item_rtdata irt ON irt.itemid = i.itemid
WHERE h.host IN ('TMU_CA_01','SWITCH_CA_01')
ORDER BY h.host, i.name;
```

Get latest value timestamp by value type:

```sql
SELECT FROM_UNIXTIME(clock) AS last_time, value
FROM history_uint
WHERE itemid = <itemid>
ORDER BY clock DESC
LIMIT 1;
```

Use `history`, `history_uint`, `history_str`, or `history_text` according to `items.value_type`.

Deduplicate active problems by object/event instead of joining blindly through multiple trigger functions; otherwise the same problem may appear multiple times.
