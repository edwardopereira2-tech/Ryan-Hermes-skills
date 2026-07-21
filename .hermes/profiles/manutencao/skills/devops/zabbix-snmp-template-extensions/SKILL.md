---
name: zabbix-snmp-template-extensions
description: Extend Zabbix SNMP templates with master/dependent items, preprocessing, and verification for compact or tabular SNMP payloads.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [zabbix, snmp, templates, monitoring, preprocessing, dependent-items]
---

# Zabbix SNMP Template Extensions

Use this when asked to add or debug Zabbix SNMP template items, especially when an OID returns a compact blob, HEX/OCTET STRING, SNMP table, or multiple metrics in one response.

## Core pattern

1. Verify the OID from the Zabbix server/proxy network path first.
   - Test exact OID, `.0`, and `snmpwalk` under the branch.
   - For binary payloads, request numeric OIDs and HEX output when available.
   - Do not guess values or parsing offsets without a live SNMP response.
2. If one OID carries multiple fields, create one master SNMP item for the raw payload.
   - Prefer one poll of the raw blob/table over many repeated SNMP calls.
   - Use a short interval only when the user explicitly asks and the environment can tolerate it.
3. Create dependent items for each field the user needs to graph/trigger/report.
   - Each dependent item should have a stable key: `vendor.if.<type>[<iface>,<metric>]` or similar.
   - Use preprocessing JavaScript to extract one metric from the master value.
4. Verify after creation at three layers:
   - Template item exists.
   - Host inherited item exists and is enabled.
   - History and runtime state show recent values and no item error.
5. Explain the resulting Zabbix shape plainly:
   - "1 master raw item + N dependent metric items".
   - List the most important keys and latest values.

## Zabbix API creation notes

Prefer the JSON-RPC API over direct DB writes for creating/updating templates. Use DB queries only for inspection/verification when the environment already uses local DB access.

Typical flow:

1. Login with `user.login`.
2. Resolve the template with `template.get`.
3. Resolve/create the master item with `item.get` / `item.create`.
4. Create dependent items with:
   - `type: 18` for dependent item.
   - `master_itemid` set to the master item.
   - numeric `value_type` for parsed integers/floats.
   - JavaScript preprocessing step for extraction.
5. Reload Zabbix server cache when appropriate.

## Preprocessing guidance

For HEX/table values:

- Normalize whitespace and quote formats before parsing.
- Select the row/interface by OID suffix when the master item uses `walk[...]`.
- Treat endianess and signedness as explicit assumptions until verified.
- Convert 1-byte signal fields such as RSL/TSL as signed bytes when vendor docs indicate negative dBm values.
- Return an unsupported item error when the expected row or payload length is absent; do not silently return zero.

## Grafana/Zabbix troubleshooting dashboard audit

Use this same Zabbix inspection discipline when the user asks to evaluate a Grafana dashboard fed by Zabbix, especially operational dashboards for radios, switches, onboarding, or troubleshooting.

1. Identify the dashboard and folder from Grafana's live source/API/DB; do not rely only on the visible UI when authentication or routing blocks browser access.
2. Extract the dashboard JSON and summarize:
   - panels, query count, panel types, time range/refresh;
   - Zabbix groups/hosts/items used;
   - datasource mix, SQL panels, regex item filters, and hard-coded assumptions such as a fixed uplink port.
3. Validate every referenced Zabbix host/item against the Zabbix DB/API:
   - missing items;
   - unsupported/runtime errors;
   - latest value timestamp and item delay;
   - active problems for the involved hosts, deduplicated by problem/event/object id.
4. Treat stale data as a first-class finding. Grafana `lastNotNull` can make old SNMP values look healthy while ICMP or SNMP is already down. Recommend “last collection / data age / SNMP stale” panels for critical radio and switch metrics.
5. For troubleshooting dashboards, look for both instant status and trend context:
   - radio: ICMP, SNMP freshness, RSSI chains, chain delta, TX power, modulation, throughput, RSL/TSL min/max, UAS/ES/SES/BBE, integrity, thresholds, connected HBS/TBS;
   - switch onboarding: ICMP, SNMP freshness, model/serial/firmware, port status/speed/duplex/errors, ports down, half-duplex, low speed, top traffic, uplink assumption;
   - timeline: loss/latency/RSSI/throughput/modulation/events/problems.
6. Deliver an operational report with “what is good”, “what is dangerous/missing”, and prioritized changes. Avoid making changes unless the user explicitly asks to apply them.

See `references/grafana-zabbix-troubleshooting-dashboard-audit.md` for a compact procedure and findings checklist.

## Template audit / request reduction

When the user asks to clean a noisy SNMP template, reduce requests, or list duplicated/useless items:

1. Export/backup the template first, then inspect the current template from the live Zabbix source.
2. Classify items before deleting anything:
   - `MANTER` — operationally useful metrics such as availability, signal, throughput, capacity, error state, or displayed inventory.
   - `REMOVER` — duplicated keys/OIDs, stale debug/raw items, or counters the user confirms are not useful.
   - `CONVERTER PARA DEPENDENTE` — multiple direct SNMP items that can be replaced by one master item plus dependent parsing.
   - `REVISAR` — vendor counters/thresholds whose value is unclear or always zero.
3. Be explicit about polling impact:
   - Direct SNMP items (`type=4`, non-empty `snmp_oid`, walk/discovery masters) reduce device requests when removed or consolidated.
   - Dependent items (`type=18`) usually do **not** reduce SNMP requests; they only reduce UI/history/preprocessing/storage noise.
4. Deliver the review as an approval list, not as immediate deletion, unless the user explicitly approves the exact removals.
5. If access to the Zabbix source is down, stop and report the blocker rather than reconstructing the list from memory.

See `references/template-audit-and-request-reduction.md` for DB/API inspection patterns and report categories.

## Pitfalls

- `snmpget` can fail with `genError` on a table branch while `snmpwalk` works. That means use the walked instances or Zabbix `walk[...]` master item.
- A single compact OID should not become one unreadable text-only metric if the user wants per-field visibility. Use dependents.
- When auditing request load, do not treat dependent items as extra SNMP polls. Their master item is what polls the device.
- Do not expose SNMP communities, Zabbix passwords, API tokens, or DB passwords in summaries or reference files. Redact as `[REDACTED]`.
- Avoid making durable rules from temporary local setup failures like missing `pytest`, `uv`, or npm workspace state.

## References

- `references/radwin-compressed-interface.md` — example mapping for Radwin compressed interface HEX payloads into one master item plus dependent items.
- `references/template-audit-and-request-reduction.md` — checklist and SQL/API patterns for finding duplicated/useless SNMP template items and estimating real polling reduction.
