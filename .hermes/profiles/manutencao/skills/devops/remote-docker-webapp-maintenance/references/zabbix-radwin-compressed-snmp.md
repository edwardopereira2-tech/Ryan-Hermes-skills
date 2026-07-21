# Zabbix Radwin compressed SNMP item workflow

Use this reference when adding Radwin/Siklu compressed SNMP table data to a Zabbix template from a remote Dockerized Zabbix stack.

## Example target

- Radio IP: `10.148.100.4`
- SNMP community: `CBM_TECH`
- Raw compressed table OID: `1.3.6.1.4.1.4458.1000.1.6.1.1.6`
- Template: `Radwin TMU SNMP Template Eduardo Pereira`

## Probe pattern

Do not `snmpget` the table root and treat failure as absence. This OID can return `genError` for exact GET but still work as a walk:

```bash
snmpget  -v2c -c "$COMM" -On -t 3 -r 1 "$IP" 1.3.6.1.4.1.4458.1000.1.6.1.1.6
snmpwalk -v2c -c "$COMM" -On -t 3 -r 1 "$IP" 1.3.6.1.4.1.4458.1000.1.6.1.1.6
```

Expected walk shape:

```text
.1.3.6.1.4.1.4458.1000.1.6.1.1.6.1   = Hex-STRING: ...
.1.3.6.1.4.1.4458.1000.1.6.1.1.6.2   = Hex-STRING: ...
.1.3.6.1.4.1.4458.1000.1.6.1.1.6.101 = Hex-STRING: ...
```

## Zabbix raw item

Create one master item first, not many speculative fields until raw collection is proven:

- Type: SNMP agent (`type=20`)
- Value type: Text (`value_type=4`)
- SNMP OID: `walk[1.3.6.1.4.1.4458.1000.1.6.1.1.6]`
- Delay: `1s`
- Example key: `radwin.interfaces.compressed.raw`

After item creation, reload config cache:

```bash
docker exec zabbix-server zabbix_server -R config_cache_reload
```

Verify the inherited item on a real host and confirm `history_text` receives values and `item_rtdata.error` is empty.

## Decoding compressed hex

Parse bytes as big-endian. Determine interface structure by byte length:

### Ethernet ODU interface: 37 bytes

Fields:

- UAS: 4 bytes unsigned
- ES: 4 bytes unsigned
- SES: 4 bytes unsigned
- BBE: 4 bytes unsigned
- Integrity: 1 byte unsigned
- RxMBytes: 4 bytes unsigned
- TxMBytes: 4 bytes unsigned
- EthCapacityThreshUnder: 4 bytes unsigned
- HighTrafficThreshExceed: 4 bytes unsigned
- ActiveSeconds: 4 bytes unsigned

### Air interface: 53 bytes

Fields:

- UAS: 4 bytes unsigned
- ES: 4 bytes unsigned
- SES: 4 bytes unsigned
- BBE: 4 bytes unsigned
- Integrity: 1 byte unsigned
- MinRSL: 1 byte signed
- MaxRSL: 1 byte signed
- RSLThresh1Exceeded: 4 bytes unsigned
- RSLThresh2Exceeded: 4 bytes unsigned
- MinTSL: 1 byte signed
- MaxTSL: 1 byte signed
- TSLThresh1Exceed: 4 bytes unsigned
- BBERThresh1Exceed: 4 bytes unsigned
- RxMBytes: 4 bytes unsigned
- TxMBytes: 4 bytes unsigned
- EthCapacityThreshUnder: 4 bytes unsigned
- HighTrafficThreshExceed: 4 bytes unsigned

Example decoded values from one sample:

- Interface `1` / Ethernet ODU: `RxMBytes=92`, `TxMBytes=10`, `ActiveSeconds=198`
- Interface `2` / Ethernet ODU: `RxMBytes=0`, `TxMBytes=0`, `ActiveSeconds=198`
- Interface `101` / Air: `MinRSL=-70`, `MaxRSL=-61`, `MinTSL=12`, `MaxTSL=12`, `RxMBytes=93`, `TxMBytes=11`

## Next step: dependent items

Once raw collection is verified, create dependent items from the master item for operator-facing values, e.g.:

- `radwin.if.air[101,minrsl]`
- `radwin.if.air[101,maxrsl]`
- `radwin.if.air[101,rxmbytes]`
- `radwin.if.air[101,txmbytes]`
- `radwin.if.eth[1,rxmbytes]`
- `radwin.if.eth[1,txmbytes]`
- `radwin.if.eth[1,active_seconds]`

Use JavaScript preprocessing on the dependent items to select the line by OID suffix, strip hex bytes, decode as big-endian, and return the requested field.
