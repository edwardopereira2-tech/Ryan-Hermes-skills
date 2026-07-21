# CBMTech dashboard session reference

Condensed reusable details from a troubleshooting-dashboard iteration.

## Host/app pattern

- Zabbix-backed dashboard with FastAPI routes similar to:
  - `/troubleshooting/<TAG>` for HTML
  - `/api/troubleshooting-equipment/<TAG>` for live data
- A route can return HTML 200 while the API is 500, making the dashboard appear crashed or stale.

## Validation pattern

After backend/template edits:

1. Restart the app/container.
2. Login/fetch the dashboard page.
3. Fetch the API route directly.
4. Check recent container logs for database exceptions.
5. Open the exact browser route and verify console + screenshot.

## Specific reusable pitfalls

- `item_rtdata.lastvalue` may not exist. Defensive code should inspect columns or skip this fallback.
- Radwin UAS items may exist without historical rows. Look for accumulated custom item:
  - `Segundos Indisponíveis - Acumulado Geral`
  - `radwin.uas.acumulado.geral`
- If the user asks for 2-second refresh, verify the served JavaScript interval is `2000`.

## User-facing visual expectation

The user dislikes invisible/incremental CSS claims. For this dashboard class, success means the live screenshot visibly changed and the change improved readability.

For light themes, keep text shadows and then specifically inspect:
- problem/alarm text contrast;
- table header contrast;
- large base label contrast;
- inputs/buttons contrast;
- colored values like RSSI/loss/status.
