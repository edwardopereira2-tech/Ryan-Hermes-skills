# Session-derived notes: CBM/Zabbix/Radwin dashboard refinement

These details came from iterative refinement of a Zabbix-backed RF troubleshooting dashboard and should inform similar future work.

## Data/API crash pattern

Symptom:
- The dashboard HTML route loaded, but the dynamic data did not load.
- API route returned HTTP 500.
- Logs showed `pymysql.err.OperationalError: (1054, "Unknown column 'lastvalue' in 'field list'")`.

Durable fix pattern:
- Do not query `item_rtdata.lastvalue` blindly.
- Run/implement a schema check equivalent to `SHOW COLUMNS FROM item_rtdata`.
- Only use `lastvalue/lastclock` if present; otherwise fall back to history tables or return no rtdata rows without crashing the API.

## UAS/RF counter persistence

Observed issue:
- `Radwin IF 101 UAS`, `ES`, `SES`, `BBE`, etc. existed as items but had no rows in `history_uint`, `history`, `trends_uint`, or `trends` for the inspected host.
- The dashboard showed `UAS --` even though the user expected the count to persist while the radio stayed on.

Useful fallback discovered:
- Item name: `Segundos Indisponíveis - Acumulado Geral`
- Key: `radwin.uas.acumulado.geral`
- Use as fallback for visible UAS when the vendor IF 101 UAS item has no history.

Counter rule:
- For counters that should not reset visually while the radio is up, query the maximum value since current radio uptime/boot, not just the latest sample.

## Light theme/contrast lessons

Transitioning a dark dashboard to a light/clear theme needs cluster-by-cluster QA:

- Large hero text such as a base name can use darker blue plus stronger shadow.
- Small labels/status/uptime cards should use lighter shadow; heavy shadow makes the letters look duplicated or corrupted.
- Pale cyan text on light cards is too weak; darken to blue/petroleum instead of increasing shadow.
- Problem lists on light cards need strong red/brown text, not pale red.
- Table headers can remain dark for legibility while the table body stays light.
- If a broad theme selector makes mini cards dark or visually broken, override that cluster specifically and verify screenshot.

## Practical verification sequence

1. Backup files.
2. Apply a marker-commented CSS/backend change.
3. Restart container/service.
4. Authenticated curl HTML route: expect 200.
5. Authenticated curl API route: expect 200.
6. Confirm marker in served HTML.
7. Browser computed style for target elements.
8. Browser screenshot for visual judgment.
9. Browser console: no JS errors.
10. Container logs: no traceback/500.
