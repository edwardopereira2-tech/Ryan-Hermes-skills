---
name: zabbix-monitoring-audits
description: Audit Zabbix monitoring configuration for duplicate/same-function items, template overlap, Grafana usage risk, and safe read-only recommendations before cleanup. Use when Ryan asks to analyze duplicated Zabbix items, item cleanup candidates, template load overlap, or whether multiple templates collect the same metric/function.
---

# Zabbix Monitoring Audits

Audit Zabbix monitoring configuration safely. Default language for Ryan: Brazilian Portuguese, concise and operational.

## Trigger phrases

Use this skill when the user asks about:

- itens duplicados no Zabbix;
- itens com a mesma função;
- limpeza de templates/itens;
- sobreposição de SNMP + API;
- reduzir carga sem perder monitoramento;
- revisar itens antes de desativar/remover;
- validar se Grafana usa um item antes de mexer.

## Mandatory workflow

1. **Read-only first.** Never disable/delete items in the initial audit.
2. Load current item data from Zabbix API or DB export when available.
3. Include enough fields to make safe decisions:
   - host/template;
   - itemid;
   - item name;
   - `key_`;
   - type/value_type;
   - delay/history/trends;
   - status;
   - template/master item;
   - runtime state/error;
   - active hosts inheriting the item.
4. Group suspected duplicates by **host + normalized function + direction + value type**, not by item name alone.
5. Assign confidence:
   - **Alta:** same normalized function/name on same host with different keys, or obvious alternate implementations.
   - **Média:** same function from multiple templates on same host.
   - **Baixa:** broad metric families where several items may be intentional.
6. Generate two outputs:
   - CSV detail for filtering/review;
   - Markdown summary for Ryan.
7. State clearly whether anything was changed. Normally: **não alterei nada**.

## Duplicate/same-function grouping hints

Normalize names and keys by removing macros and instance-specific fragments:

- `{#IFNAME}`, `{#DEVNAME}`, `{#SNMPINDEX}` → generic macro;
- IP addresses/numbers → generic placeholders;
- case/accents/extra punctuation ignored.

Recognize these families:

- availability/ping;
- uptime;
- CPU/load;
- memory;
- disk/filesystem;
- interface traffic, separated by in/out direction;
- interface status;
- temperature;
- voltage;
- packet loss;
- latency;
- logs/events;
- service state;
- inventory;
- discovery/LLD;
- wireless RSSI/signal.

## Ryan-specific Zabbix patterns

Flag these, but review before action:

- Cisco switch uptime overlap:
  - `system.hw.uptime`
  - `system.net.uptime`
- Zabbix internal metrics may look similar but are not automatically redundant:
  - `zabbix[wcache,values,float]`
  - `zabbix[wcache,values,uint]`
- Radwin/TBS hosts can have SNMP + API overlap:
  - `mu.discovery` vs `radwin.hsu.discovery`
  - `system.net.uptime` vs `radwin.uptime`
- RSSI groups are often intentionally separate by chain/view/source/calculated difference. Classify as low confidence unless stronger evidence exists.

## Grafana safety check

Before recommending item disable/removal, check whether Grafana dashboards reference the item by `itemid`, query name, or panel variable.

Ryan's preference: Grafana-only calculations should stay visual unless he explicitly asks to create or alter Zabbix items/triggers.

## Credential/proxy access pitfall

Ryan uses Vaultwarden/Bitwarden CLI for Zabbix/Grafana credentials. If scripts read `/home/ryan/docker/vaultwarden/.bw_session` but `bw status` is still `locked`, the session file may be stale.

Ask Ryan to unlock locally:

```bash
export PATH="$HOME/.local/bin:$PATH"
export NODE_TLS_REJECT_UNAUTHORIZED=0
bw unlock --raw > /home/ryan/docker/vaultwarden/.bw_session
chmod 600 /home/ryan/docker/vaultwarden/.bw_session
bw status
```

Proceed only when `bw status` says `unlocked`.

If Ryan says "ative o proxy e não desative por enquanto" during this workflow, do **not** assume item cleanup. Determine whether he means:

- Zabbix proxy for distributed monitoring; or
- local Vaultwarden HTTPS proxy used for credential access.

Known local Vaultwarden proxy script:

```text
/home/ryan/local_vaultwarden_https_proxy.py
```

Verification pattern:

```bash
ss -ltnp | grep ':8443'
curl -sk -o /tmp/vw_proxy_health -w 'http=%{http_code} time=%{time_total}\n' https://127.0.0.1:8443/alive
```

Expected health is HTTP 200. If Ryan says not to disable the proxy, keep the managed background process running.

## Report format for Ryan

Keep it direct:

```markdown
Analisei. Não alterei nada no Zabbix.

Arquivos:
- resumo: `<path>`
- CSV: `<path>`

Resumo:
- itens analisados: N
- grupos suspeitos: N
- alta confiança: N
- média confiança: N

Principais achados:
1. ...

Próximo passo recomendado:
...
```

## References

- `references/zabbix-duplicate-items-session-notes.md` — concrete examples and access/proxy pattern learned from Ryan's environment.
