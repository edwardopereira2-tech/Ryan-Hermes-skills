# Grafana dashboard → Zabbix item inventory

Use when the user provides a Grafana dashboard URL and asks for the Zabbix items behind it, their collection interval, triggers, and practical descriptions.

## Goal

Return a concise table with:

| Item | Tempo de Coleta | Triggers | Descrição |
|---|---:|---|---|

Do **not** list every raw query blindly if the dashboard repeats the same metric pattern many times (e.g. Docker CPU/RAM/rede por container). Group repeated families when the user asked for an in-chat table, but preserve exact item keys and container/interface names.

## Workflow

1. Extract dashboard UID from the URL:
   - `/d/<uid>/<slug>` → UID is `<uid>`.
   - Example: `/d/adqbsrv27/monitoramento-servidor-10-148-8-27` → `adqbsrv27`.

2. Prefer Grafana API if authenticated:
   - `GET /api/dashboards/uid/<uid>`.
   - If it returns `401` or redirects to login, inspect Grafana storage on the server instead.

3. For Grafana 13+ / unified storage, **do not rely only on the legacy `dashboard` table**.
   - Copy/read Grafana SQLite DB from `/var/lib/grafana/grafana.db` if running in Docker.
   - First try legacy:
     ```sql
     select data from dashboard where uid='<uid>' order by version desc limit 1;
     ```
   - Fallback to unified resource storage:
     ```sql
     select value
     from resource
     where (resource='dashboards' or resource='dashboard')
       and (name='<uid>' or value like '%<uid>%')
     limit 1;
     ```
   - Resource schemas vary by Grafana version; inspect `pragma table_info(resource)` before assuming columns like `updated_at` exist.

4. Parse dashboard JSON.
   - Legacy dashboards usually contain `panels[*].targets`.
   - Grafana 13 unified schema may store panels as a **dict**:
     ```json
     {
       "elements": {
         "panel-1": {
           "kind": "Panel",
           "spec": {
             "title": "Uso CPU",
             "data": {
               "kind": "QueryGroup",
               "spec": {
                 "queries": [ ... ]
               }
             }
           }
         }
       }
     }
     ```
   - Preserve the panel title from `element.spec.title` before descending into `data.spec.queries`; otherwise you will lose the user-facing panel name and only see query objects.

5. Extract Zabbix item IDs from Zabbix plugin queries:
   - Plugin group usually: `alexanderzobnin-zabbix-datasource`.
   - Query spec field: `spec.itemids`, often a comma-separated string.
   - Also capture optional alias and panel title; aliases may identify interface/container labels.

6. Query Zabbix DB/API for each item ID:
   - item name, key, delay, type, value type, status, unsupported state/error.
   - triggers via `functions.itemid -> triggers.triggerid`.
   - For DB access:
     ```sql
     SELECT i.itemid, h.host, h.name host_name, i.name, i.key_, i.delay, i.type, i.value_type, i.status,
            COALESCE(r.state,0) state, LEFT(COALESCE(r.error,''),160) error
     FROM items i
     JOIN hosts h ON h.hostid=i.hostid
     LEFT JOIN item_rtdata r ON r.itemid=i.itemid
     WHERE i.itemid IN (...)
     ORDER BY h.host, i.name;

     SELECT i.itemid, t.triggerid, t.description, t.priority, t.status, t.value
     FROM items i
     JOIN functions f ON f.itemid=i.itemid
     JOIN triggers t ON t.triggerid=f.triggerid
     WHERE i.itemid IN (...)
     ORDER BY i.itemid, t.priority DESC;
     ```

7. Interpret delay:
   - `0` on `Zabbix trapper`: no polling; value is pushed by sender/script/collector.
   - `0` on `Dependent item`: no direct polling; frequency follows the master item.
   - Normal agent/SNMP delays like `5s`, `30s`, `1m` are direct collection intervals.

## Description heuristics

- `system.uptime`: server uptime / reboot detection.
- `system.cpu.load[...]`: load average / process pressure.
- `system.cpu.util`: total CPU utilization, often dependent.
- `vm.memory.utilization`: memory percentage, often dependent.
- `vm.memory.size[total]`: total RAM; mostly static.
- `vfs.fs.size[/,pused|used|total]`: root filesystem disk usage.
- `net.if.in[...]` / `net.if.out[...]`: interface ingress/egress traffic.
- `docker.containers.*`: aggregate Docker container counts.
- `docker.cpu.total.percent`, `docker.mem.total.*`, `docker.net.*`: aggregate Docker resource use.
- `docker.container.status[*]`: container state.
- `docker.container.cpu.percent[*]`: per-container CPU.
- `docker.container.mem.bytes|percent[*]`: per-container memory.
- `docker.container.net.in/out.bps[*]`: per-container network traffic.

## Reporting guidance

For Telegram/in-chat output:
- Use a Markdown table with exactly the user’s requested columns when asked.
- Group repeated families such as “Docker CPU por container” if listing all 80+ raw item IDs would be unreadable.
- Include the key in the Item column using backticks.
- For triggers, show `Nenhuma` when no trigger is attached.
- Note any suspicious intervals after the table, e.g. disk at `5s`, RAM total at `2s`, dashboard auto-refresh at `5s`, or trapper items whose real frequency depends on the sender.

## Pitfalls

- `PANEL_COUNT=0` after parsing a Grafana 13 dashboard usually means you only handled legacy `panels[]`; check `elements` as a dict and `kind: Panel` objects.
- If you descend directly into `data.spec.queries`, you may lose the panel title. Capture `spec.title` at the panel node first.
- Dashboard `refresh=5s` is not the same as item collection interval; mention both when relevant.
- Do not expose datasource credentials, Grafana tokens, Vaultwarden sessions, DB passwords, or macro values. Redact as `[REDACTED]`.
