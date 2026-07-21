# Zabbix SNMP template audit and request reduction

Use this reference when the user asks to clean a Zabbix SNMP template with duplicated/useless items and reduce polling load.

## Goal
Produce a review list the user can approve before deletion. Separate cosmetic cleanup from real SNMP request reduction.

## Key distinction

- Direct SNMP items reduce requests when removed or consolidated:
  - `type = 4` SNMP agent
  - SNMP walk/discovery master items
  - any item with a non-empty `snmp_oid`
  - low `delay` values such as `1s`, `5s`, `10s`
- Dependent items usually do NOT reduce SNMP requests when removed:
  - `type = 18`
  - no direct SNMP poll
  - read from a master item via `master_itemid`
  - removal may reduce Zabbix history/preprocessing/storage/UI noise, but not device polling

## Review categories to deliver

Use these categories in the final list:

1. `REMOVER - duplicado por key`
   - same template has repeated `key_` or variants that represent the same metric.
2. `REMOVER/CONSOLIDAR - duplicado por OID`
   - multiple SNMP items query the same OID directly.
3. `CONVERTER PARA DEPENDENTE`
   - several direct SNMP items can be replaced by one master walk/raw item plus dependent parsed metrics.
4. `MANTER`
   - operationally useful metrics: availability, signal, capacity, throughput counters, error state, inventory identity if displayed.
5. `REVISAR COM USUÁRIO`
   - vendor counters/thresholds whose operational value is unclear or always zero, especially if the user wants minimal monitoring.
6. `NÃO REDUZ REQUISIÇÃO`
   - dependent items that may be noisy but do not poll the radio directly.

## Useful inspection queries

Prefer Zabbix API for changes. DB inspection is acceptable when the environment already uses local DB access and the user wants an audit.

Template item inventory:

```sql
select
  itemid, name, key_, type, value_type, snmp_oid, delay, status, master_itemid
from items
where hostid = <templateid>
order by type, snmp_oid, key_, name;
```

Duplicate keys:

```sql
select key_, count(*) c, group_concat(itemid order by itemid) itemids
from items
where hostid = <templateid>
group by key_
having c > 1;
```

Duplicate direct SNMP OIDs:

```sql
select snmp_oid, count(*) c, group_concat(concat(itemid, ':', key_) order by itemid separator ' | ') items
from items
where hostid = <templateid>
  and coalesce(snmp_oid, '') <> ''
group by snmp_oid
having c > 1;
```

Request-heavy direct SNMP items:

```sql
select itemid, name, key_, snmp_oid, delay, status
from items
where hostid = <templateid>
  and coalesce(snmp_oid, '') <> ''
order by
  case when delay in ('1s','5s','10s') then 0 else 1 end,
  delay,
  name;
```

Dependent items and their master:

```sql
select d.itemid, d.name, d.key_, d.delay, d.status,
       m.itemid as master_itemid, m.name as master_name, m.key_ as master_key, m.snmp_oid as master_oid
from items d
left join items m on m.itemid = d.master_itemid
where d.hostid = <templateid>
  and d.type = 18
order by m.key_, d.key_;
```

Recent host runtime errors after inherited items are changed:

```sql
select i.itemid, i.name, i.key_, rd.error
from items i
left join item_rtdata rd on rd.itemid = i.itemid
where i.hostid = <hostid>
  and (rd.error is not null and rd.error <> '')
order by i.name;
```

## Safe workflow

1. Resolve the template id and export/backup the template before deleting anything.
2. Generate the audit list first; do not delete immediately unless the user explicitly approves the specific list.
3. Label each item as `MANTER`, `REMOVER`, `CONVERTER PARA DEPENDENTE`, or `REVISAR`.
4. Be explicit about request impact:
   - Direct SNMP item removed = fewer device polls.
   - Dependent removed = less UI/history/preprocessing, usually same device polls.
5. If SSH/Zabbix access is down, stop and report the blocker. Do not fabricate item lists from memory.
6. After changes, reload Zabbix server config cache and verify inherited host item status, recent history, and `item_rtdata.error`.

## Radwin compressed interface note

For Radwin TMU compressed interface data, prefer one low-interval SNMP walk/raw master item and many dependent items. Example shape:

- master: `radwin.interfaces.compressed.raw` using `walk[<compressed-interface-oid>]`
- dependents: `radwin.if.eth[<iface>,<field>]`, `radwin.if.air[<iface>,<field>]`

Do not count these dependents as extra radio requests during cleanup.