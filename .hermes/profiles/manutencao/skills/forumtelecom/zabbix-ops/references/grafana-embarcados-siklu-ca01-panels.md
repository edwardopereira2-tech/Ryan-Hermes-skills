# Grafana Embarcados: CA-01 Siklu/API panels

Use when Ryan asks to put the newly collected Siklu/Radwin API data into Grafana dashboards in the `Embarcados` folder, especially CA-01.

## Context and target pattern

The current Embarcados model is TMU + SWITCH only; no TBS host is required for the CA-01 model.

For CA-01, new API/trapper values arrive on host:

```text
TMU_CA_01
```

via keys with prefix:

```text
siklu.*
```

The collector for CA-01 is a per-radio config:

```text
/home/cbmtech/siklu-zabbix/config-ca-01.json
radio_ip: 10.148.100.1
zabbix_host: TMU_CA_01
```

## Focus panels Ryan explicitly wanted

Add or verify these panels on CA-01:

| Panel title | Zabbix item key | Notes |
|---|---|---|
| `CA-01 - Sync Lost 1h` | `siklu.sync.lost.1h` | stat, green/orange/red thresholds |
| `CA-01 - Sync Lost 6h` | `siklu.sync.lost.6h` | stat, green/orange/red thresholds |
| `CA-01 - Sync Lost 24h` | `siklu.sync.lost.24h` | stat, green/orange/red thresholds |
| `CA-01 - Sync Lost Total` | `siklu.sync.lost.total` | stat, green/orange/red thresholds |
| `CA-01 - Throughput Teórico DL` | `siklu.throughput.max.dl` | unit `bps`; this is theoretical/max DL |
| `CA-01 - Throughput Teórico UL` | `siklu.throughput.max.ul` | unit `bps`; this is theoretical/max UL |
| `CA-01 - Modulação DL` | `siklu.rate.dl` | string, example `364.5Mbps (3x64-QAM 3/4) 40MHz` |
| `CA-01 - Modulação UL` | `siklu.rate.ul` | string, example `216Mbps (2x64-QAM 2/3) 40MHz` |

A broader CA-01 Siklu section may also include:

```text
siklu.link.state
siklu.device.state
siklu.radio.frequency
siklu.radio.channel.bw
siklu.rss.dl / siklu.rss.ul
siklu.rss.chain{1,2,3}.{dl,ul}
siklu.throughput.{dl,ul,peak.dl,peak.ul}
siklu.traffic.{hbs,hsu}.lan1.{tx,rx}.mbps
siklu.collector.status
siklu.collector.timestamp
```

## Safe update workflow

1. Confirm Grafana health first:

```bash
curl -sS --max-time 5 http://127.0.0.1:3000/api/health
```

2. Validate Zabbix values before adding panels. Representative SQL:

```sql
SELECT i.key_, i.name,
CASE i.value_type
 WHEN 0 THEN (SELECT CAST(value AS CHAR) FROM history WHERE itemid=i.itemid ORDER BY clock DESC,ns DESC LIMIT 1)
 WHEN 1 THEN (SELECT value FROM history_str WHERE itemid=i.itemid ORDER BY clock DESC,ns DESC LIMIT 1)
 WHEN 3 THEN (SELECT CAST(value AS CHAR) FROM history_uint WHERE itemid=i.itemid ORDER BY clock DESC,ns DESC LIMIT 1)
 WHEN 4 THEN (SELECT value FROM history_text WHERE itemid=i.itemid ORDER BY clock DESC,ns DESC LIMIT 1)
END AS val,
FROM_UNIXTIME(CASE i.value_type
 WHEN 0 THEN (SELECT clock FROM history WHERE itemid=i.itemid ORDER BY clock DESC,ns DESC LIMIT 1)
 WHEN 1 THEN (SELECT clock FROM history_str WHERE itemid=i.itemid ORDER BY clock DESC,ns DESC LIMIT 1)
 WHEN 3 THEN (SELECT clock FROM history_uint WHERE itemid=i.itemid ORDER BY clock DESC,ns DESC LIMIT 1)
 WHEN 4 THEN (SELECT clock FROM history_text WHERE itemid=i.itemid ORDER BY clock DESC,ns DESC LIMIT 1)
END) AS last_time
FROM hosts h JOIN items i ON i.hostid=h.hostid
WHERE h.host='TMU_CA_01'
  AND i.key_ IN (
    'siklu.sync.lost.1h','siklu.sync.lost.6h','siklu.sync.lost.24h','siklu.sync.lost.total',
    'siklu.throughput.max.dl','siklu.throughput.max.ul','siklu.rate.dl','siklu.rate.ul'
  )
ORDER BY i.key_;
```

3. Back up Grafana before editing:

```bash
TS=$(date +%Y%m%d_%H%M%S)
docker cp grafana:/var/lib/grafana/grafana.db /tmp/grafana-$TS.db
gzip -c /tmp/grafana-$TS.db > /home/cbmtech/grafana-backups/grafana-before-ca01-sync-throughput-modulation-$TS.db.gz
chmod 600 /home/cbmtech/grafana-backups/grafana-before-ca01-sync-throughput-modulation-$TS.db.gz
```

4. Edit the Grafana 13 dashboard JSON from `resource` where `resource='dashboards'` and `name='6d53b958-8940-4821-ac6d-0e5ab09596d5'`.
   - Reuse an existing Zabbix panel/query shape.
   - Set `group.filter='Embarcados'`, `host.filter='TMU_CA_01'`, `item.filter=<key>`.
   - Remove duplicate focus panels before re-adding.
   - Increment metadata generation/resource version.

5. If using `docker cp` to put `grafana.db` back, fix ownership/permissions before starting Grafana:

```bash
docker stop grafana
IMG=$(docker inspect grafana --format '{{.Config.Image}}')
docker cp /tmp/grafana-edited.db grafana:/var/lib/grafana/grafana.db
docker run --rm --volumes-from grafana --user root --entrypoint sh "$IMG" -c 'chown -R 472:0 /var/lib/grafana && chmod 750 /var/lib/grafana && chmod 640 /var/lib/grafana/grafana.db'
docker start grafana
```

6. Validate:

```bash
curl -sS --max-time 5 http://127.0.0.1:3000/api/health
curl -sS -o /dev/null -w '%{http_code}\n' --max-time 8 'http://127.0.0.1:3000/d/6d53b958-8940-4821-ac6d-0e5ab09596d5/ca-01?orgId=1'
```

Expected dashboard URL status is commonly `302` when unauthenticated; health must show `database: ok`.

## Operational cautions

- Do not expose Grafana, Zabbix, SSH, radio, Vaultwarden, or `bw` secrets in chat or logs.
- Avoid hard-coding `TBS_*` in the current CA-01 dashboard pattern; use `TMU_CA_01` for Siklu API/trapper data.
- If a UI screenshot is requested, use the saved Grafana credential from Vaultwarden item `Grafana`; do not print it. Chrome headless with a temporary profile can log in and create a real screenshot.
