---
name: grafana-zabbix-dashboard-replication
description: Replicate and troubleshoot Grafana dashboards backed by Zabbix, especially bulk cloning dashboards across hosts while preserving backups and diagnosing No data panels.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [grafana, zabbix, dashboards, bulk-clone, no-data, sqlite]
---

# Grafana + Zabbix Dashboard Replication

Use this skill when copying a canonical Grafana dashboard to many related dashboards backed by Zabbix, or when users report `No data` after dashboard replication.

## Core workflow

1. Identify the live canonical dashboard by title and folder, not by stale UID.
2. Identify backup dashboards by title patterns such as `BKP`, `Backup`, `backup`, `bkp`.
3. Preserve backups unless the user explicitly asks to overwrite/delete them.
4. Back up Grafana storage before writes.
5. Clone the canonical dashboard JSON into target dashboards while preserving each target UID/name, creation metadata, folder annotation, and title.
6. Replace source host/title references for each target:
   - `TMU_<SOURCE>` → `TMU_<TARGET>`
   - `SWITCH_<SOURCE>` → `SWITCH_<TARGET>`
   - source title/slug/UID → target title/slug/UID
7. Strip hard-coded `http://<ip>:3000` dashboard links when present.
8. Restart/repair Grafana only when the chosen write method requires it.
9. Validate with real checks, not just successful script output.

## Validation checklist

After bulk dashboard replacement, verify:

- Grafana `/api/health` returns `database: ok`.
- Wrong-password login returns `401`, not `500`.
- Every target dashboard returns HTTP `200` or `302`.
- Every target dashboard has the same panel count as the live source dashboard; do not hard-code old panel counts.
- Source and backup dashboards remain preserved unless explicitly targeted.
- No target dashboard contains stale source refs.
- No target dashboard points at old/unwanted host families such as `TBS_*` unless intended.
- Grafana DB is writable by the Grafana runtime user.
- Recent logs do not show `readonly database`, `unable to open database`, `out of memory`, `status=500`, `panic`, or `fatal`.

## No data triage after cloning

When a user reports `Sem dado` / `No data` after a clone, do not assume the Grafana clone failed.

Audit all target panel queries against Zabbix:

1. Extract each dashboard panel's Zabbix query fields from the Grafana dashboard JSON:
   - `group.filter`
   - `host.filter`
   - `item.filter`
2. Build unique `(host,item_filter)` pairs.
3. For each pair, check Zabbix:
   - host exists;
   - item exists and is enabled;
   - item has recent history in the correct history table;
   - `item_rtdata.error` is empty or explainable.
4. Classify each problem as:
   - item absent on target host;
   - item exists but has no recent data / host or collector offline;
   - dashboard query mismatch.

A common outcome: the source dashboard includes advanced/custom items that exist only on the canonical host. In that case, the fix is either to collect/create those items for every target host or hide/remove those panels from targets.

## Known pitfall: canonical-host-only panels

If the canonical dashboard has custom Zabbix items, copying the visual dashboard does not create the Zabbix items. Panels may correctly point to target hosts but still show `No data` because the target host lacks those items.

Examples of item classes that often need separate Zabbix rollout before cloning:

```text
Chain3 RSSI dependent items
modulation code helper items
live throughput trapper/API items
vendor API collector status/timestamp items
```

For Ryan's Embarcados dashboards, CA-01-specific examples observed were:

```text
RSSI Visao TMU - HBS Chain3
RSSI Visao TMU - TMU Chain3
Rate DL Code
Rate UL Code
Throughput DL (bps)
Throughput UL (bps)
```

## Safe recommendation pattern

When many target dashboards show `No data`, offer two fixes clearly:

- Fast visual cleanup: remove/hide panels whose items are canonical-host-only on targets.
- Complete monitoring fix: create/collect the same Zabbix items for all target hosts, then keep the cloned panels.

Do not silently choose one if the choice changes monitoring scope.

## Complete monitoring fix rollout

When the user chooses the complete monitoring fix, treat it as a Zabbix/collector rollout, not a Grafana tweak:

1. Back up Zabbix tables before item work: `hosts`, `items`, `item_preproc`, and `interface`; also back up the relevant crontab before scheduling collectors.
2. Derive target hosts from the dashboards actually in the folder, excluding canonical and backup dashboards.
3. For each target host, confirm required master/source items exist before creating dependents.
4. Create missing dependent items through the Zabbix API, not direct DB writes, when API is available.
5. Copy preprocessing from the working source host exactly, then adjust only host/master relationships.
6. Generate collector configs from Zabbix host interface IPs only when the collector protocol is known to work for that device class.
7. Use limited concurrency and `flock` for collectors; run once manually before adding or trusting cron.
8. Validate both item existence and recent history after the first collection cycle.

For Ryan’s Embarcados/CA-01 Siklu/Radwin case, the known dependent item pattern is:

```text
Rate DL Code                    master: Rate DL       key: siklu.rate.dl.code       type: dependent, uint
Rate UL Code                    master: Rate UL       key: siklu.rate.ul.code       type: dependent, uint
RSSI Visao TMU - TMU Chain3     master: TMU RSS Raw   key: radwin.rssi.tmuview.tmu.chain3   JS offset 2
RSSI Visao TMU - HBS Chain3     master: TMU RSS Raw   key: radwin.rssi.tmuview.hbs.chain3   JS offset 58
```

Also remember that `Throughput DL (bps)` and `Throughput UL (bps)` are trapper/API collector items. If they exist but show no recent history, the fix is collector/config/reachability, not item creation.
