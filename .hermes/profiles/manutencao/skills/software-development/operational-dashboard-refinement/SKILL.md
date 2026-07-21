---
name: operational-dashboard-refinement
description: Refine operational monitoring dashboards from user visual feedback, with live verification, high-contrast light/dark theming, Zabbix/Radwin data-counter checks, and reusable QA discipline.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [dashboard, monitoring, visual-qa, zabbix, radwin, css, contrast]
    related_skills: [visual-dashboard-iteration, systematic-debugging, dogfood]
---

# Operational Dashboard Refinement

## When to use

Use this for iterative work on operational dashboards, especially telecom/RF/Zabbix dashboards where the user is correcting layout, contrast, labels, counters, refresh timing, or visual readability.

This is a class-level refinement skill. It is not tied to one dashboard page; apply it to dashboards that need live visual QA and operational data correctness.

## Core rule

The deliverable is a visibly improved live dashboard, not a CSS explanation. If the user says the screen did not evolve, treat that as a real unresolved issue until the live page screenshot confirms the change.

## Workflow

1. Scope the requested visual/data change.
   - Prefer one block/cluster at a time unless the user asks for a group change.
   - Name the target cluster explicitly: status/uptime, RF/Rádio, Canais RF, Qualidade RF, Base, Potência, Problemas ativos, table, etc.

2. Inspect the real rendered structure before patching.
   - Do not assume selectors from previous iterations still match.
   - Inspect the live DOM/classes/markup for the exact elements.
   - If CSS overrides have failed twice, refactor structure or target the actual markup rather than piling overrides.

3. Patch safely.
   - Create a backup before editing production templates/backend files.
   - Add a clear marker comment/version to new CSS/JS/backend changes.
   - Invalidate saved layout/localStorage keys after structural layout changes.
   - Restart the service/container when templates/backend code are served from a running process.

4. Verify the served page.
   - Authenticated HTML route returns HTTP 200.
   - API route returns HTTP 200.
   - Served HTML contains the new marker/comment/layout key.
   - Browser console has no JavaScript errors.
   - Container/server logs have no new traceback/HTTP 500 errors.

5. Verify visually.
   - Open the same page the user is viewing.
   - Use screenshots/vision for the final judgment.
   - DOM measurements support the decision; they do not replace visual confirmation.

## Light-theme contrast rules

When bringing a dashboard from a dark theme to a clear/light pattern:

- Do not only invert backgrounds. Re-check every status/card group visually.
- Pale cyan/blue text often becomes washed out on light cards. Prefer dark blue/petroleum tones for labels and large values.
- Keep enough text shadow to separate letters from light cards, but avoid heavy shadow on small status/uptime labels because it can look like duplicated or corrupted glyphs.
- Large hero values can use stronger shadow; small mini cards need lighter shadow.
- Preserve high-contrast semantic colors:
  - red for offline/errors;
  - orange/yellow for warnings/uptime thresholds;
  - green for OK/good values;
  - dark table headers when the table body is light;
  - readable red/brown problem text on light problem cards.
- If a user says letters are too light, darken the text color first before increasing shadow.
- If a user says text has a grafia/bug appearance, reduce shadow/filter/stroke on that cluster rather than changing layout.

## Zabbix/Radwin counter rules

For Zabbix-backed RF/Radwin dashboards:

- Do not assume `item_rtdata` contains `lastvalue` or `lastclock`. Some installs only expose state/error metadata. Inspect `SHOW COLUMNS FROM item_rtdata` before querying those columns.
- A Zabbix item can exist but have no rows in `history`, `history_uint`, `trends`, or `trends_uint`. If the dashboard shows `--`, verify whether the item has actual data before debugging formatting.
- For counters that should persist while the radio is on, use the maximum counter value since the current radio uptime/boot instead of only the latest sample when the latest sample may return to zero.
- For UAS-style RF outage counters, check whether a custom accumulated item exists when the vendor interface counter has no history. Example observed fallback: `Segundos Indisponíveis - Acumulado Geral` / `radwin.uas.acumulado.geral`.

## Common pitfalls

- Claiming success from grep/computed width without seeing the live page.
- Broad selectors that accidentally affect mini status cards, causing dark cards or ugly letter shadows after theme changes.
- Overusing `text-shadow` on small uppercase labels.
- Styling stale class names, e.g. targeting an old channel container when the rendered markup uses a different class.
- Treating a container as crashed when only the API route is HTTP 500; verify container, page route, API route, and logs separately.

## Reference notes

- `references/cbm-zabbix-radwin-dashboard.md` captures session-derived details for Zabbix/Radwin dashboards: `item_rtdata` schema differences, UAS fallback items, counter persistence, light-theme contrast, and verification sequence.

## Verification checklist

- [ ] Backup created.
- [ ] Served HTML/API checked, not just local file.
- [ ] Container/service restarted if needed.
- [ ] Browser visual screenshot confirms change.
- [ ] Console has no JavaScript errors.
- [ ] Server/container logs show no new traceback/500.
- [ ] If data counters changed, raw Zabbix item/history availability was checked.
