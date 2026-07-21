---
name: zabbix-rf-dashboard-maintenance
description: Maintain and iterate live Zabbix RF/TMU troubleshooting dashboards, including visual layout verification, RF counter persistence, refresh tuning, and user-specific telecom dashboard presentation preferences.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [zabbix, dashboard, rf, telecom, visual-qa, fastapi]
    related_skills: [visual-dashboard-iteration, systematic-debugging]
---

# Zabbix RF Dashboard Maintenance

## When to use

Use this skill when modifying or troubleshooting a live Zabbix-backed RF/TMU dashboard, especially when the user is iterating visually on equipment troubleshooting screens.

## Operating principles

1. Visible evolution beats CSS/math explanations.
   - If the user says the block did not visually change, treat that as unresolved.
   - Do not claim success from grep or computed pixel equality alone.
   - Validate the live served page in a browser.

2. Change and verify in the right order.
   - Back up the production template/file before editing.
   - Patch the actual served file, not a local copy only.
   - Restart the service/container if the app serves stale code.
   - Fetch the authenticated live route and confirm the expected HTML/CSS/JS is present.
   - Browser-verify visually and check console errors.

3. Watch browser layout state.
   - User-editable layouts may persist in localStorage.
   - After structural layout changes, bump/invalidate the layout key so old saved layout does not mask the change.

4. Prefer structural fixes after repeated CSS failures.
   - If two CSS override attempts fail or the visual result still looks wrong, inspect DOM/template structure and refactor the HTML/wrapper layout.
   - Example: make `RF / Rádio` and `Canais RF` equal by wrapping them in a dedicated row with `grid-template-columns: 1fr 1fr`, rather than relying on the larger dashboard grid.

## User-specific RF dashboard preferences

- Keep layout compact, high-contrast, and readable.
- Avoid small subtitles/data-age clutter unless requested.
- Use large central base identifier; show short base name such as `TW-16`, not full `TBS_...` text.
- Organize equipment dashboards as individual/foldered screens, not one overcrowded all-equipment page.
- Four KPI cards such as `LOSS / LATÊNCIA`, `RSSI MÍNIMO`, `TEMPERATURA TMU`, and `DELTA CHAINS` should have the same visual size.
- RF channel cards should be stacked as TBS over TMU pairs and fill their space without clipping values.
- If global title fonts are increased, recheck sensitive blocks such as temperature gauges for overlap.
- RSL Min/Max should fill its card but values must stay on a single line.

## RF counter persistence

Problem pattern: RF error counters such as UAS/ES/SES/BBE visually disappear or reset to zero even while the radio remains up.

Expected behavior:

- While radio uptime is non-zero, preserve/display the highest observed counter value since the current radio boot/uptime window.
- Do not display a transient latest zero as the troubleshooting truth if history since boot contains a higher value.

Implementation approach:

1. Get current radio uptime.
2. Compute a boot window, e.g. `since_clock = now - uptime - small_grace_seconds`.
3. For RF counters, query max values since that timestamp.
4. Use the item `value_type` to select the right history table:
   - `value_type == 3`: `history_uint`
   - `value_type == 0`: `history`
5. Set both value and clock from the max row if present.

Pitfalls:

- Do not assume `item_rtdata` has `lastvalue` and `lastclock`; Zabbix schema differs by version. Probe columns first or catch/fallback safely.
- A 500 on the API route means visual dashboard work is not valid yet; fix the API first.
- Latest Zabbix sample and desired troubleshooting display are different for persistent counters.

## Refresh interval changes

When changing dashboard refresh rate:

1. Locate the actual JavaScript polling interval used by the equipment page.
2. Change to the requested interval, e.g. 2 seconds = 2000 ms.
3. Verify served HTML/JS contains the new interval.
4. Validate API route returns 200.
5. If practical, observe repeated API calls or timestamp movement on the live page.

## References

- `references/ca01-rf-dashboard-session.md` — condensed lessons from the CA-01 RF/TMU dashboard iteration, including layout fixes, visual preferences, and Zabbix RF counter persistence.

## Verification checklist

- [ ] Production file backed up.
- [ ] Service/container restarted if needed.
- [ ] Authenticated live HTML/API route fetched successfully.
- [ ] Served output contains intended change.
- [ ] Browser screenshot confirms visual change.
- [ ] Console has no JavaScript errors.
- [ ] For RF counters, API values remain populated while uptime is non-zero.
- [ ] For refresh changes, interval is actually 2000 ms and page updates.
