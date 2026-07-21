# CA-01 to Embarcados replication lessons — 2026-07-20

This reference captures durable debugging/fix details from a CA-01 Grafana dashboard replication to all dashboards in the `Embarcados` folder.

## What went wrong

- Cloning the CA-01 dashboard copied advanced panels into dashboards whose Zabbix hosts did not yet have matching items/history.
- Some dashboard links inherited hardcoded source radio URLs.
- One target host (`TMU_CB_546`) had a duplicated CA-01 IP and had to be corrected to its own inferred site IP.
- `RSSI Visao TMU - TMU Chain3` was initially created with master `TMU RSS Raw`, causing value `0` because offset 2 in that payload is often `00`.
- Modulation panels received valid codes that Grafana did not map to labels until value mappings were expanded.

## Correct target mapping pattern

For a dashboard title like `TE-132`:

- Radio/TMU host: `TMU_TE_132`
- Switch host: `SWITCH_TE_132`
- Radio IP: main interface IP of `TMU_TE_132` in Zabbix
- Switch IP: main interface IP of `SWITCH_TE_132` in Zabbix

Never let non-CA-01 dashboards depend on:

- `TMU_CA_01`
- `SWITCH_CA_01`
- `10.148.100.1`
- CA-01 dashboard UID or backup UID

## Chain3 master-item fix

Expected master mapping:

```text
RSSI Visao TMU - HBS Chain3 -> TMU RSS Raw
RSSI Visao TMU - TMU Chain3 -> MU RSS Comprimido (Direto TMU)
```

Useful audit SQL:

```sql
SELECT ht.host target, i.itemid, i.name, hm.host master_host, mi.itemid master_itemid, mi.name master_item
FROM items i
JOIN hosts ht ON ht.hostid=i.hostid
LEFT JOIN items mi ON mi.itemid=i.master_itemid
LEFT JOIN hosts hm ON hm.hostid=mi.hostid
WHERE ht.host REGEXP '^TMU_(CA|CB|CP|EH|MN|TE)_'
  AND i.name IN ('RSSI Visao TMU - TMU Chain3', 'RSSI Visao TMU - HBS Chain3')
ORDER BY target, i.name;
```

Fix pattern:

```sql
UPDATE items child
JOIN hosts h ON h.hostid=child.hostid
JOIN items master ON master.hostid=h.hostid AND master.name='MU RSS Comprimido (Direto TMU)'
SET child.master_itemid=master.itemid
WHERE h.host REGEXP '^TMU_(CA|CB|CP|EH|MN|TE)_'
  AND child.name='RSSI Visao TMU - TMU Chain3'
  AND child.master_itemid<>master.itemid;
```

Then restart/refresh Zabbix server config cache and run collectors once.

## Modulation mapping fix

Observed code labels include examples like:

```text
12563440 -> 162Mbps (1x256-QAM 3/4) 40MHz
10645640 -> 135Mbps (1x64-QAM 5/6) 40MHz
22563440 -> 324Mbps (2x256-QAM 3/4) 40MHz
30645640 -> 405Mbps (3x64-QAM 5/6) 40MHz
20645640 -> 270Mbps (2x64-QAM 5/6) 40MHz
```

Keep a broad Grafana value mapping for QPSK, 16-QAM, 64-QAM, 256-QAM and FEC 1/2, 2/3, 3/4, 5/6.

## Collector/runtime notes

- Use configs under `/home/cbmtech/siklu-zabbix/configs-embarcados/`.
- A safe recurring runner uses `flock` every 5 minutes.
- Prefer low concurrency; sequential collection avoided repeated API failures.
- If a dashboard still shows stale values after a config fix, check whether the radio collected after the fix. A stale timestamp can preserve a wrong old value until the radio/API responds.
- If a radio fails ping and API 443, report it as reachability/collection, not Grafana/Zabbix item config.

## Backup and validation handles

For Zabbix backups, use `mysqldump --no-tablespaces` if the DB user lacks PROCESS privilege.

Minimum validation after changes:

- Grafana health: `database: ok`.
- HTTP check for dashboards returns 200/302.
- No non-CA-01 dashboard contains CA-01 host/IP dependencies.
- Chain3 latest values are non-zero for reachable radios.
- Remaining affected dashboards/hosts are listed with cause.
