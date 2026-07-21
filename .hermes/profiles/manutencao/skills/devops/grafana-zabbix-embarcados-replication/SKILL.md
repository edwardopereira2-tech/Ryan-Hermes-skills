---
name: grafana-zabbix-embarcados-replication
description: Replicate and troubleshoot Grafana Embarcados dashboards backed by Zabbix, especially CA-01-style dashboard clones, per-dashboard TMU/SWITCH mapping, Siklu collector configs, RSSI Chain3, modulation mappings, and safe backup/validation workflow.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [grafana, zabbix, embarcados, dashboards, siklu, rssi, telecom]
---

# Grafana/Zabbix Embarcados Dashboard Replication

Use this skill when Ryan asks to replicate, audit, fix, or troubleshoot Grafana dashboards in the `Embarcados` folder using a canonical dashboard such as `CA-01`.

## Core rules for Ryan

- Be evidence-first: inspect live dashboard JSON, Zabbix hosts/items/history, collector configs, and logs before changing anything.
- Back up before edits:
  - Grafana DB before dashboard JSON changes.
  - Zabbix relevant tables before item/master/preprocessing/interface changes.
- Preserve source and backup dashboards. Never delete or overwrite `CA-01`, `CA-01 - BKP`, `CA-01 - Backup`, or equivalent backup dashboards unless Ryan explicitly asks.
- Keep reports concise: changed, backup path, validation, remaining affected list.

## Replication pattern

1. Identify the source dashboard title/UID from Grafana, not from memory.
2. For each target dashboard, derive target hosts:
   - `TMU_<DASH>` for radio/TMU metrics.
   - `SWITCH_<DASH>` for switch/interface metrics.
3. Clone panel/query structure but replace host filters and links with target-specific values.
4. Audit resulting dashboard JSON for leftover source dependencies:
   - `TMU_CA_01`
   - `SWITCH_CA_01`
   - source radio IP such as `10.148.100.1`
   - hardcoded radio login links inherited from CA-01.
5. Validate Grafana health and HTTP behavior after DB replacement/restart.

## Zabbix item requirements for CA-01-style advanced panels

Before expecting dashboards to show data, verify/create target TMU items used by CA-01-style panels:

- `Rate DL Code` from `Rate DL`.
- `Rate UL Code` from `Rate UL`.
- `Throughput DL (bps)`.
- `Throughput UL (bps)`.
- `RSSI Visao TMU - HBS Chain3` from the same host's `TMU RSS Raw` with HBS Chain3 preprocessing.
- `RSSI Visao TMU - TMU Chain3` from the same host's `MU RSS Comprimido (Direto TMU)` with offset 2.

## Critical RSSI Chain3 pitfall

`RSSI Visao TMU - TMU Chain3` must not use `TMU RSS Raw` as master. It must use `MU RSS Comprimido (Direto TMU)`.

If it uses `TMU RSS Raw`, byte 2 is commonly `00`, so dashboards show TMU Chain3 as `0` even when valid Chain3 RSSI exists.

After changing item master/preprocessing, restart `zabbix-server` or otherwise clear Zabbix config cache before validating.

## Collector pattern

- Generate one collector config per target dashboard under `/home/cbmtech/siklu-zabbix/configs-embarcados/`.
- Each config must use the target TMU's own interface IP from Zabbix. Do not copy CA-01's radio IP.
- Prefer sequential or low-concurrency collection with `flock`; many radios time out or return incomplete monitor data when hit in parallel.
- Separate real reachability failures from dashboard config errors by testing ping/API 443 and collector logs.

## Modulation panels

For panels like `Modulação TBS / DL` and `Modulação TMU / UL`:

- Query `Rate DL Code` and `Rate UL Code`.
- Keep `useTrends=false` and reduce by `lastNotNull`.
- Maintain value mappings for QPSK, 16-QAM, 64-QAM, 256-QAM and common FEC rates so Grafana displays text instead of raw codes or `No data`.

## Validation checklist

- Grafana `/api/health` returns `database: ok`.
- Target dashboards do not contain CA-01 host/IP dependencies, except preserved CA-01/backup dashboards.
- Target dashboard radio links point to the target TMU IP.
- Zabbix item masters for Chain3 are correct.
- Latest item history is recent for reachable radios.
- Remaining `No data` items are listed as either:
  - Zabbix/dashboard config issue, or
  - real radio/switch reachability or missing interface issue.

## References

- `references/embarcados-ca01-replication-lessons-20260720.md` — concrete lessons from the CA-01 to Embarcados replication and Chain3/modulation fixes.
