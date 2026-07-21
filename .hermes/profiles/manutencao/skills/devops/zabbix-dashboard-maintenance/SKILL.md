---
name: zabbix-dashboard-maintenance
description: Maintain and troubleshoot Zabbix-backed operational dashboards, especially equipment troubleshooting pages with live API data, visual iteration, and Radwin RF counters.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [zabbix, dashboard, monitoring, visual-qa, radwin, troubleshooting]
    related_skills: [visual-dashboard-iteration, systematic-debugging]
---

# Zabbix Dashboard Maintenance

## When to use

Use this skill when editing, debugging, or visually refining Zabbix-backed monitoring dashboards, especially pages that combine a rendered HTML dashboard with live API endpoints.

This overlaps with `visual-dashboard-iteration`; use this skill for Zabbix/data/backend details and `visual-dashboard-iteration` for general visual layout workflow.

## Core workflow

1. Identify the served app, not only the source file.
   - Check container/service status.
   - Confirm which template/backend file is mounted into the running app.
   - Create a backup before changing production templates or backend code.

2. Verify both page and API.
   - HTML route returning 200 is not enough.
   - Validate the dashboard page route, e.g. `/troubleshooting/<TAG>`.
   - Validate the live data route, e.g. `/api/troubleshooting-equipment/<TAG>`.
   - After restart, check logs for `ERROR`, `Traceback`, `500`, and database exceptions.

3. Verify in browser.
   - Open the exact route the user is viewing.
   - Check browser console errors.
   - Use screenshots for visual changes; DOM measurements are supporting evidence only.

4. Keep refresh explicit.
   - When the user asks for fast refresh, set/verify the actual interval in served HTML/JS.
   - For this dashboard class, 2 seconds means a 2000 ms interval in the served page, not merely a comment or config guess.

## Zabbix schema pitfalls

- Do not assume `item_rtdata` has `lastvalue` or `lastclock`.
- Some Zabbix schemas expose only `itemid`, `lastlogsize`, `state`, `mtime`, and `error` in `item_rtdata`.
- Before querying optional runtime-value columns, inspect `SHOW COLUMNS FROM item_rtdata` or code a defensive fallback that returns `{}` when columns are absent.
- The dashboard can appear to have crashed when only the API route is throwing a DB exception; always check API independently.

## Radwin RF counter handling

- Radwin item definitions can exist without rows in `history`, `history_uint`, `trends`, or `trends_uint`.
- If `Radwin IF 101 UAS/ES/SES/BBE` displays `--`, query the item history directly before assuming the frontend is wrong.
- For UAS on this dashboard class, check for a real accumulated fallback item:
  - name: `Segundos Indisponíveis - Acumulado Geral`
  - key: `radwin.uas.acumulado.geral`
- For counters that should not visually reset while the radio is up, use the maximum value since the current radio uptime/boot when historical rows exist.

## Visual style rules from user feedback

- The user expects visible evolution. Do not report success based only on CSS grep, computed pixels, or file edits.
- For clear/light dashboard themes:
  - keep strong text shadows for contrast;
  - verify colored status/alarm text does not look washed out;
  - verify `Problemas ativos` separately because red text on light backgrounds can become pale;
  - keep table headers high contrast;
  - ensure large base names retain shadow and legibility;
  - ensure inputs/buttons are still readable.
- If a broad theme override weakens one panel, add a targeted panel override rather than accepting lower contrast.

## Verification checklist

- [ ] Backup created.
- [ ] Service/container restarted.
- [ ] Served HTML contains intended CSS/JS marker or structure.
- [ ] Page route returns HTTP 200.
- [ ] API route returns HTTP 200.
- [ ] Logs after restart have no new `ERROR`, `Traceback`, `500`, or `OperationalError`.
- [ ] Browser console has no JS errors.
- [ ] Screenshot shows the visual change clearly.
