# Session notes: duplicate items and proxy access

This support note records concrete examples and patterns observed while auditing Ryan's Zabbix/Grafana environment. Keep this as evidence/pattern context, not as an instruction to mutate production.

## Duplicate-item audit output pattern

Useful generated artifacts from a prior audit:

```text
/home/ryan/zabbix-analises/zabbix_possiveis_duplicados_por_funcao_resumo.md
/home/ryan/zabbix-analises/zabbix_possiveis_duplicados_por_funcao_templates.csv
```

The audit used an existing template export when live credentials were locked:

```text
/home/ryan/zabbix_templates_itens_ativos_com_recomendacao.csv
```

When live DB/API credentials are available, prefer live export.

## Concrete duplicate/same-function examples

### Cisco switch uptime

Hosts seen:

```text
SW BSS-FOX
SW-CCT Host BSS BAR
Switch BSS
Switch COR
```

Suspicious pair:

| Item | Key | Delay |
|---|---|---|
| Uptime hardware | `system.hw.uptime` | 1m |
| Uptime network | `system.net.uptime` | 1m |

This is a good first cleanup candidate after Grafana/dashboard usage check.

### Zabbix server health values

Similar-looking pair:

| Item | Key | Delay |
|---|---|---|
| Number of processed numeric float values per second | `zabbix[wcache,values,float]` | 1m |
| Number of processed numeric unsigned values per second | `zabbix[wcache,values,uint]` | 1m |

Do not treat as an automatic duplicate; they represent different value classes.

### Radwin/TBS SNMP + API overlap

Examples:

| Function | SNMP/API | Key |
|---|---|---|
| MU discovery | SNMP | `mu.discovery` |
| HSU discovery | API | `radwin.hsu.discovery` |
| uptime | SNMP | `system.net.uptime` |
| uptime | API | `radwin.uptime` |

Decision needed: use SNMP, API, or both. Avoid disabling until Grafana panels/triggers are checked.

### RSSI groups

RSSI entries often include:

- HBS chain 1/2;
- SU chain 1/2;
- dBm chain 1/2/3;
- calculated differences.

These look duplicate by name family but are often intentionally distinct. Default to low confidence.

## Credential state pattern

`/home/ryan/docker/vaultwarden/.bw_session` can exist and still not unlock `bw`. Always check:

```bash
export PATH="$HOME/.local/bin:$PATH"
export NODE_TLS_REJECT_UNAUTHORIZED=0
bw status
```

If locked, ask Ryan to run:

```bash
export PATH="$HOME/.local/bin:$PATH"
export NODE_TLS_REJECT_UNAUTHORIZED=0
bw unlock --raw > /home/ryan/docker/vaultwarden/.bw_session
chmod 600 /home/ryan/docker/vaultwarden/.bw_session
bw status
```

## Local Vaultwarden HTTPS proxy

Known local proxy script:

```text
/home/ryan/local_vaultwarden_https_proxy.py
```

It forwards local HTTPS on:

```text
https://127.0.0.1:8443
```

to Vaultwarden on:

```text
127.0.0.1:8088
```

Verification:

```bash
ss -ltnp | grep ':8443'
curl -sk -o /tmp/vw_proxy_health -w 'http=%{http_code} time=%{time_total}\n' https://127.0.0.1:8443/alive
```

Expected result: HTTP 200.

If Ryan says to keep it active, do not kill the background process.
