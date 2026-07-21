# Radwin/Siklu TMU handover Sync Lost trapper items

Use when Ryan asks how `Sync Lost 1h/6h/24h/Total (Handover)` works in the Zabbix template `Radwin TMU SNMP Template Eduardo Pereira`.

## Important finding

Despite the template name including `SNMP`, these Sync Lost items are **not SNMP poller items**. They are Zabbix **trapper** items (`type=2`) that only receive values when an external collector sends them with `zabbix_sender`.

Template items:

| Item | Key | Type | Value type |
|---|---|---:|---:|
| Sync Lost 1h (Handover) | `siklu.sync.lost.1h` | `2` trapper | `3` unsigned integer |
| Sync Lost 6h (Handover) | `siklu.sync.lost.6h` | `2` trapper | `3` unsigned integer |
| Sync Lost 24h (Handover) | `siklu.sync.lost.24h` | `2` trapper | `3` unsigned integer |
| Sync Lost Total (Handover) | `siklu.sync.lost.total` | `2` trapper | `3` unsigned integer |

Typical template settings observed: `delay=0`, `history=31d`, `trends=365d`, no master item, no preprocessing.

## External collector

The values are produced by:

```text
/home/cbmtech/siklu-zabbix/siklu_collector.py
```

Scheduled by cron every 2 minutes:

```cron
*/2 * * * * /usr/bin/python3 /home/cbmtech/siklu-zabbix/siklu_collector.py -c /home/cbmtech/siklu-zabbix/config.json >> /home/cbmtech/siklu-zabbix/siklu_collector.log 2>&1
```

The collector accesses the Siklu/Radwin radio REST API over HTTPS, calculates counts from recent events, then sends values to Zabbix with:

```bash
zabbix_sender -z 127.0.0.1 -p 10051 -i /tmp/siklu_zabbix_data.txt -vv
```

## Calculation logic

The collector's `count_sync_events(events_data)` function:

1. Reads event entries returned by the radio API.
2. Counts only events whose message contains `out of sync`.
3. Always increments `siklu.sync.lost.total` for each matching event.
4. Parses `event.dateTime` and computes age in hours.
5. Increments:
   - `siklu.sync.lost.1h` if age ≤ 1 hour;
   - `siklu.sync.lost.6h` if age ≤ 6 hours;
   - `siklu.sync.lost.24h` if age ≤ 24 hours.

### Precision pitfall: Zabbix history time vs radio event time

For `siklu.sync.lost.total`, the timestamp in Zabbix `history_uint.clock` is the time the collector sent the counter value to Zabbix, **not necessarily the exact time the radio went out of sync**. Because the CA-01 collector can run every 30 seconds and `total` is a cumulative count, inferring event times from `prev -> value` in Zabbix history can be off by the collector interval, timezone interpretation, or by missed/late collector runs.

When Ryan asks for **precise horários de cada Sync Lost**, do not use the Zabbix counter-change time as the final answer. Query the radio API directly:

```text
/api/v1/general/history-events
```

Filter events whose `message` contains `out of sync`, then display the event's own `dateTime` converted from UTC (`Z`) to local BRT (`America/Sao_Paulo`). Label both columns if useful:

```text
Horário local (BRT) | Horário no rádio/API | Evento
```

Make clear that the radio API `dateTime` is the actual event time, while Zabbix history is the collection/ingest time.

Interpretation:

| Item | Meaning |
|---|---|
| 1h | number of `out of sync` events in the last hour |
| 6h | number of `out of sync` events in the last 6 hours |
| 24h | number of `out of sync` events in the last 24 hours |
| Total | all `out of sync` events returned by the radio API response |

Caution: `out of sync` is used as a handover indicator, but it is not necessarily proof of a successful handover. It may also indicate RF/interference/DFS/signal instability.

## Common pitfall: host mismatch

The template may be linked to hosts named `TMU_*`, but the collector sends to the configured `zabbix_host` in `config.json`. In the observed environment, the collector was configured as:

```json
"zabbix_host": "TE-129"
```

while the template host was also linked to `TMU_TE_129`. Result:

- `TE-129` had actual historical values for the `siklu.sync.lost.*` keys.
- `TMU_TE_129` inherited the template items but values were `NULL` because no sender data was sent to that host name.

When troubleshooting null values, always compare:

1. hostnames in `config.json` (`zabbix_host`),
2. host names in Zabbix,
3. the host currently used by Grafana dashboards,
4. item `templateid` and latest history values.

## Diagnostic SQL snippets

Find template items:

```sql
SELECT h.hostid, h.host, i.itemid, i.name, i.key_, i.type, i.value_type, i.delay, i.history, i.trends, i.status
FROM hosts h
JOIN items i ON i.hostid=h.hostid
WHERE h.status=3
  AND (h.host LIKE '%Radwin%TMU%SNMP%Template%Eduardo%Pereira%' OR h.name LIKE '%Radwin%TMU%SNMP%Template%Eduardo%Pereira%')
  AND i.name IN ('Sync Lost 1h (Handover)','Sync Lost 6h (Handover)','Sync Lost 24h (Handover)','Sync Lost Total (Handover)')
ORDER BY i.name;
```

Check host/value mismatch for a pair:

```sql
SELECT h.host, i.name, i.key_, i.itemid, i.templateid, i.type, i.value_type,
       CASE i.value_type
         WHEN 0 THEN (SELECT CAST(value AS CHAR) FROM history WHERE itemid=i.itemid ORDER BY clock DESC, ns DESC LIMIT 1)
         WHEN 3 THEN (SELECT CAST(value AS CHAR) FROM history_uint WHERE itemid=i.itemid ORDER BY clock DESC, ns DESC LIMIT 1)
         WHEN 4 THEN (SELECT value FROM history_text WHERE itemid=i.itemid ORDER BY clock DESC, ns DESC LIMIT 1)
       END AS val,
       FROM_UNIXTIME(CASE i.value_type
         WHEN 0 THEN (SELECT clock FROM history WHERE itemid=i.itemid ORDER BY clock DESC, ns DESC LIMIT 1)
         WHEN 3 THEN (SELECT clock FROM history_uint WHERE itemid=i.itemid ORDER BY clock DESC, ns DESC LIMIT 1)
         WHEN 4 THEN (SELECT clock FROM history_text WHERE itemid=i.itemid ORDER BY clock DESC, ns DESC LIMIT 1)
       END) AS last_time
FROM hosts h
JOIN items i ON i.hostid=h.hostid
WHERE h.host IN ('TE-129','TMU_TE_129')
  AND i.key_ IN ('siklu.sync.lost.1h','siklu.sync.lost.6h','siklu.sync.lost.24h','siklu.sync.lost.total')
ORDER BY h.host, i.key_;
```

## Operational checks

- Read `/home/cbmtech/siklu-zabbix/siklu_collector.log` for login/API failures.
- If recent log shows API timeout to the radio (e.g. `/api/v1/fresh-login`), Zabbix values will be stale even though items are enabled.
- Do not expose radio passwords from `config.json`; redact secrets.

## Enabling collection for a new TMU host

When a TMU dashboard/host shows `NULL` for the `siklu.*` trapper items but the radio UI/API is reachable, create a per-radio collector config instead of changing the template:

1. Copy the existing collector config and keep its existing credentials without printing them.
2. Set `radio_ip` to the TMU management IP from the radio UI.
3. Set `zabbix_host` to the exact Zabbix host used by dashboards, e.g. `TMU_CA_01`.
4. Set a dedicated `log_file`, e.g. `/home/cbmtech/siklu-zabbix/siklu_collector_ca_01.log`.
5. Run a manual test before installing cron:

```bash
cd /home/cbmtech/siklu-zabbix
/usr/bin/python3 siklu_collector.py -c config-ca-01.json
```

Expected sender result:

```text
processed: 63; failed: 0; total: 63
```

6. Validate in Zabbix history that representative keys now have fresh values on the target host:

```text
siklu.collector.status = ok
siklu.collector.timestamp = <current time>
siklu.link.state = syncRegistered
siklu.system.ip = <radio IP>
siklu.rss.* / siklu.rate.* / siklu.throughput.* = non-NULL
```

7. Only after validation, add a cron line for that config. Default routine interval is 2 minutes:

```cron
*/2 * * * * /usr/bin/python3 /home/cbmtech/siklu-zabbix/siklu_collector.py -c /home/cbmtech/siklu-zabbix/config-ca-01.json >/dev/null 2>&1
```

If Ryan asks for 30-second collection, cron can simulate it with two entries and `flock` to avoid overlapping runs:

```cron
* * * * * /usr/bin/flock -n /tmp/siklu-ca-01.lock /usr/bin/python3 /home/cbmtech/siklu-zabbix/siklu_collector.py -c /home/cbmtech/siklu-zabbix/config-ca-01.json >/dev/null 2>&1
* * * * * sleep 30; /usr/bin/flock -n /tmp/siklu-ca-01.lock /usr/bin/python3 /home/cbmtech/siklu-zabbix/siklu_collector.py -c /home/cbmtech/siklu-zabbix/config-ca-01.json >/dev/null 2>&1
```

Validate after installing cron by waiting for an automatic tick and checking `siklu.collector.timestamp` in Zabbix, not just by inspecting crontab.

Pitfall: the stock collector may call `zabbix_sender` with `-vv`, causing every run to dump a huge JSON payload into logs. For routine cron collection, remove `-vv` from the sender command and rely on the concise `processed/failed/total` output. Back up and syntax-check the script first (`python3 -m py_compile siklu_collector.py`).
