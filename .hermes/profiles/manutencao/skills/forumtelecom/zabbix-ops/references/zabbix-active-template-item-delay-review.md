# Zabbix active template item delay review

Use this when the user wants to list all active template items, their collection interval, what each item does, and which items should collect more or less often.

## Goal

Produce a reviewable artifact, not just a chat summary:

- CSV with one row per active template item in use by enabled hosts.
- Markdown summary ranking templates by estimated collection load.
- Functional description inferred from item name/key/type.
- Recommendation for delay changes based on delay, volatility, unsupported state, and host fan-out.

## Read-only export pattern via DB

When API credentials are not convenient but DB/container access exists, query Zabbix DB directly. Read only for reporting.

Core fields:

```sql
SET SESSION group_concat_max_len=1000000;
SELECT
  t.host AS template,
  t.name AS template_name,
  i.itemid,
  i.name AS item_name,
  i.key_,
  i.type,
  CASE i.type
    WHEN 0 THEN 'Zabbix agent'
    WHEN 2 THEN 'Zabbix trapper'
    WHEN 3 THEN 'Simple check'
    WHEN 4 THEN 'SNMPv2 agent'
    WHEN 5 THEN 'Zabbix internal'
    WHEN 7 THEN 'Zabbix agent active'
    WHEN 9 THEN 'Web item'
    WHEN 10 THEN 'External check'
    WHEN 11 THEN 'Database monitor'
    WHEN 12 THEN 'IPMI agent'
    WHEN 13 THEN 'SSH agent'
    WHEN 14 THEN 'TELNET agent'
    WHEN 15 THEN 'Calculated'
    WHEN 16 THEN 'JMX agent'
    WHEN 17 THEN 'SNMP trap'
    WHEN 18 THEN 'Dependent item'
    WHEN 19 THEN 'HTTP agent'
    WHEN 20 THEN 'SNMP agent'
    ELSE CONCAT('type_',i.type)
  END AS type_name,
  i.value_type,
  CASE i.value_type
    WHEN 0 THEN 'Numeric float'
    WHEN 1 THEN 'Character'
    WHEN 2 THEN 'Log'
    WHEN 3 THEN 'Numeric unsigned'
    WHEN 4 THEN 'Text'
    ELSE CONCAT('value_',i.value_type)
  END AS value_type_name,
  i.delay,
  i.history,
  i.trends,
  i.status,
  i.flags,
  COUNT(di.itemid) AS inherited_total,
  SUM(CASE WHEN di.status=0 THEN 1 ELSE 0 END) AS inherited_enabled,
  SUM(CASE WHEN di.status=0 AND r.state=1 THEN 1 ELSE 0 END) AS inherited_enabled_unsupported,
  GROUP_CONCAT(DISTINCT CASE WHEN h.status=0 AND di.status=0 THEN h.host END ORDER BY h.host SEPARATOR ', ') AS active_hosts
FROM hosts t
JOIN items i ON i.hostid=t.hostid
LEFT JOIN items di ON di.templateid=i.itemid
LEFT JOIN hosts h ON h.hostid=di.hostid
LEFT JOIN item_rtdata r ON r.itemid=di.itemid
WHERE t.status=3 AND i.status=0
GROUP BY t.host,t.name,i.itemid,i.name,i.key_,i.type,i.value_type,i.delay,i.history,i.trends,i.status,i.flags
ORDER BY t.host, FIELD(i.delay,'1s','2s','5s','10s','15s','30s'), i.delay, i.name;
```

Then filter/report only rows that are actually used by enabled hosts. Prefer `active_hosts` count over `inherited_enabled` if disabled hosts/templates can distort totals.

## Delay scoring

Convert Zabbix delay strings to seconds:

- `0` = no polling interval; trapper/dependent/discovery prototype/master-dependent semantics. Do not recommend direct delay change without finding the master/sender.
- `Ns`, `Nm`, `Nh`, `Nd` convert normally.

Approximate load contribution:

```text
active_host_count / delay_seconds
```

This is not exact Zabbix internal load, but it is good enough to rank templates and find high-frequency fan-out.

## Description heuristics

Infer practical purpose from item name + key + item type:

| Pattern | Description |
|---|---|
| `Dependent item` | Derived from a master; does not collect directly. |
| `discovery`, `{#...}` | LLD/discovery that creates interface/disk/entity items. |
| `icmpping`, `icmppingsec`, `icmppingloss` | Availability, latency, packet loss. |
| `net.if.in`, `net.if.out`, bits received/sent | Interface traffic in/out. |
| `util` with interface | Utilization percentage. |
| `error`, `crc`, `discard` | Interface/radio errors or drops. |
| `status`, `operational`, `state` | Operational state. |
| `uptime` | Uptime/reboot detection. |
| `cpu`, `processor`, `load` | CPU/load. |
| `memory`, `ram` | Memory. |
| `disk`, `filesystem`, `space`, `inode`, `vfs.fs` | Filesystem/storage. |
| `temperature`, `temp` | Temperature. |
| `voltage`, `current`, `power`, `carga` | Electrical/power/UPS. |
| `rssi`, `rss`, `signal` | RF signal level. |
| `modulation`, `qam`, `hsumod` | Modulation/MCS/QAM. |
| `throughput`, `capacity`, `capacidade` | Link throughput/capacity. |
| `frequency`, `channel` | RF frequency/channel/band. |
| `gps`, `latitude`, `longitude`, `satellite` | GPS/location; changes rarely. |
| `version`, `serial`, `hostname` | Inventory/static identity. |

## Recommendation heuristics

Use these as initial recommendations, then ask for approval before changing production templates:

| Class | Default recommendation |
|---|---|
| Unsupported inherited items | Correct root cause or increase interval/disable if proven useless. Do not keep high-frequency broken items. |
| Dependent items | Adjust the master item instead of the dependent item. |
| Inventory/static/GPS | 1h–24h. |
| Temperature/electrical/UPS | 1m–5m unless the user needs fast alarms. |
| Interface traffic | 30s–1m. Keep shorter only for critical uplinks during troubleshooting. |
| Interface errors/status | 30s is usually enough. |
| Ping/latency/loss | 10s–30s for NOC; 1s is usually too expensive. |
| Radio RSSI/modulation/throughput/frequency | 30s–60s for normal operation; shorter only temporarily. |
| Any sub-30s item | Treat as exception and justify explicitly. |

## Reporting format

Deliver both files if possible:

- `zabbix_templates_itens_ativos_com_recomendacao.csv`
- `zabbix_templates_itens_ativos_resumo.md`

CSV columns should include:

```text
template, template_name, item_name, key, type_name, value_type_name,
delay, delay_seconds, history, trends, hosts_ativos_com_item,
itens_herdados_ativos_total, unsupported_herdados_total,
descricao_o_que_faz, recomendacao, motivo, active_hosts
```

Markdown should include:

1. counts: raw rows, active item rows, templates in use, estimated active series;
2. template ranking by estimated values/sec;
3. top items/groups to review first;
4. instructions for filtering the CSV.

## Safety

- This workflow is read-only unless the user explicitly approves delay changes.
- Template delay changes affect every linked host; create DB/API export backups first.
- Do not expose macros, tokens, passwords, or Bitwarden/Vaultwarden session data in reports.
