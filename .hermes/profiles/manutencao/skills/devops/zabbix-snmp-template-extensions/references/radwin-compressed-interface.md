# Radwin compressed interface HEX example

Session-derived example for Radwin TMU SNMP compressed interface telemetry. Keep credentials redacted.

## Observed design

A Radwin OID branch can return multiple interface rows as HEX/OCTET STRING. `snmpget` on the branch may return `genError`, while `snmpwalk` returns instances such as:

- `<base>.1` — Ethernet ODU interface 1
- `<base>.2` — Ethernet ODU interface 2
- `<base>.101` — Air interface

Best Zabbix representation:

- Master item:
  - Type: SNMP agent
  - OID shape: `walk[<base oid>]`
  - Interval: as requested/validated, e.g. `1s`
  - Value type: text
- Dependent items:
  - One per interface/field.
  - JavaScript preprocessing parses the master walk output, selects the row by OID suffix, decodes bytes, and returns the numeric field.

## Example key naming

Ethernet ODU:

- `radwin.if.eth[1,uas]`
- `radwin.if.eth[1,es]`
- `radwin.if.eth[1,ses]`
- `radwin.if.eth[1,bbe]`
- `radwin.if.eth[1,integrity]`
- `radwin.if.eth[1,rxmbytes]`
- `radwin.if.eth[1,txmbytes]`
- `radwin.if.eth[1,eth_capacity_thresh_under]`
- `radwin.if.eth[1,high_traffic_thresh_exceed]`
- `radwin.if.eth[1,active_seconds]`

Air interface:

- `radwin.if.air[101,uas]`
- `radwin.if.air[101,es]`
- `radwin.if.air[101,ses]`
- `radwin.if.air[101,bbe]`
- `radwin.if.air[101,integrity]`
- `radwin.if.air[101,minrsl]`
- `radwin.if.air[101,maxrsl]`
- `radwin.if.air[101,rsl_thresh1_exceeded]`
- `radwin.if.air[101,rsl_thresh2_exceeded]`
- `radwin.if.air[101,mintsl]`
- `radwin.if.air[101,maxtsl]`
- `radwin.if.air[101,tsl_thresh1_exceed]`
- `radwin.if.air[101,bber_thresh1_exceed]`
- `radwin.if.air[101,rxmbytes]`
- `radwin.if.air[101,txmbytes]`
- `radwin.if.air[101,eth_capacity_thresh_under]`
- `radwin.if.air[101,high_traffic_thresh_exceed]`

## Byte decoding assumptions used in the example

- 4-byte counters: unsigned big-endian integer.
- 1-byte signal fields: signed byte when representing RSL/TSL dBm values.
- Ethernet ODU structure: 37 bytes.
- Air interface structure observed in the live payload: verify actual length against returned payload before hardcoding offsets.

## Radwin TMU RSS split note

For the `Radwin TMU SNMP Template Eduardo Pereira` RSS chain metrics, do not parse both sides from `TMU RSS Raw` (`radwin.tmu.rss.raw`, OID `1.3.6.1.4.1.4458.1000.4.1.6.0`). That raw payload carries the HBS/TBS-side chain bytes used by `radwin.rssi.tmuview.hbs.chain1..3` at byte offsets 56, 57, and 58. The TMU-side three-chain payload is a separate compact OID: `.1.3.6.1.4.1.4458.1000.1.5.9.6.0`, represented as master `mu.rss.comprimido`; its dependent items `radwin.rssi.tmuview.tmu.chain1..3` parse byte offsets 0, 1, and 2. If the 3 TBS and 3 TMU chains show the same values, check whether the TMU dependents were incorrectly copied from `TMU RSS Raw` or the `mu.rss.comprimido` master was removed.

## Verification checklist

After creating items:

1. Check template has the master and expected dependent count.
2. Check target hosts inherit the dependent items.
3. Check runtime errors are empty for the inherited host items.
4. Check recent history has numeric values for representative fields like `minrsl`, `rxmbytes`, `txmbytes`, and `active_seconds`.
5. Report the structure back as: `1 master raw item + N dependent metric items`.
