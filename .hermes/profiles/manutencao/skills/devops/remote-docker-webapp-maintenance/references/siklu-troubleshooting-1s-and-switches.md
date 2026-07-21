# Siklu/Radwin troubleshooting dashboards: 1s collectors, active problems, switch ports

Use this note when maintaining the user's embedded Zabbix troubleshooting dashboards for mobile/embedded TMU equipment.

## 1-second dashboard collection

Some dashboard metrics are Zabbix trapper items, especially Siklu API-derived throughput keys:

- `siklu.throughput.dl` — Throughput DL (bps)
- `siklu.throughput.ul` — Throughput UL (bps)
- `siklu.throughput.max.dl` — Max Throughput DL (bps)
- `siklu.throughput.max.ul` — Max Throughput UL (bps)

Do not try to make these poll by changing their Zabbix `delay`: trapper items normally show `delay=0`; the external `zabbix_sender` loop controls their effective update rate.

For near-real-time dashboard behavior, use a dedicated lightweight sender loop that:

1. Collects only the keys that exist in the template/dashboard.
2. Runs online equipment at ~1s intervals.
3. Uses a longer backoff for unreachable/offline radios so the network and radios are not hammered.
4. Treats `zabbix_sender` partial failures carefully: unknown/unprovisioned keys can make `zabbix_sender` return non-zero even when some metrics were stored. Prefer sending only known keys instead of the full collector payload.
5. Keeps the old cron/minute collectors from running concurrently, or they will duplicate/outpace the 1s daemon and create confusing history.

Verification: query the correct history table for value type. Unsigned/numeric trapper throughput commonly lands in `history_uint`, not `history`.

Example verification shape:

```sql
SELECT i.key_, COUNT(*) cnt, MIN(hu.clock), MAX(hu.clock),
       GROUP_CONCAT(DISTINCT hu.clock ORDER BY hu.clock DESC) clocks
FROM hosts h
JOIN items i ON i.hostid=h.hostid
JOIN history_uint hu ON hu.itemid=i.itemid
WHERE h.host='TMU_CA_02'
  AND i.key_ IN ('siklu.throughput.dl','siklu.throughput.ul',
                 'siklu.throughput.max.dl','siklu.throughput.max.ul')
  AND hu.clock > UNIX_TIMESTAMP()-40
GROUP BY i.key_;
```

## RF raw items at 1s

For Radwin/TMU SNMP raw RSS collectors, set the master SNMP items to `1s`; dependent items update when the master receives a new value.

Relevant pattern seen here:

- `radwin.tmu.rss.raw` / `TMU RSS Raw` — HBS/TBS side raw RSS
- `mu.rss.comprimido` / `MU RSS Comprimido (Direto TMU)` — TMU-side raw RSS

After changing item intervals via Zabbix API or DB-backed operations, reload Zabbix server config cache.

## UAS increment trigger

For the user's RF troubleshooting dashboard, UAS should create an error when the counter increments, not merely when it is non-zero forever. Use a trigger expression based on `change(...) > 0` for the UAS item, with normal automatic recovery when the change is no longer positive.

## Active Zabbix problems in the dashboard

When the dashboard reads `problem` directly, filter active-only:

```sql
p.r_eventid IS NULL
```

Otherwise resolved Zabbix events remain visible in the dashboard as historical alarms. Also deduplicate problem IDs when joins through triggers/functions multiply the same incident.

## Switch port discovery variants

Do not hardcode one interface naming convention. The same dashboard may see switch/TMU ports named in multiple ways:

- `Int gigabitethernet1/0/N: ...`
- `Int gigaeth1/0/N: ...`
- `Int GigabitEthernet 1/N: ...`

When building the switch table, accept all of these patterns and build the expected port list from discovered enabled switch items. If no switch ports are discovered but a switch is associated, fall back to the normal 1..10 set for existing Trendnet-style dashboards.

Keep user-facing ports normalized as `Gi1/0/N` unless the user asks to expose model-specific names.

## Folder visual colors

The troubleshooting folder/index should remain light and low-clutter, without `Crítico`, `Atenção`, `OK` badges and without `SW down ...`. However, the user still wants the red/green/orange health colors preserved visually. Use the card accent (`--health`) and Online/Offline text colors rather than visible status badges.