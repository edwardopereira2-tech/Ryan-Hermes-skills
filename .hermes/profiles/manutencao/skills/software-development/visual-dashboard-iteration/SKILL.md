---
name: visual-dashboard-iteration
description: Use when refining operational dashboards from user visual feedback. Enforces one-block-at-a-time resizing, live-page verification, cache/layout checks, and saving reusable lessons instead of claiming CSS-only success.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [dashboard, visual-qa, layout, css, verification]
    related_skills: [systematic-debugging, dogfood]
---

# Visual Dashboard Iteration

## Overview

Use this skill when the user is iterating on dashboard layout, especially when they say the screen did not visibly change. The goal is not to prove CSS math; the goal is to make the user-visible page clearly evolve.

## Workflow

1. Change one requested visual item at a time.
   - Do not bundle multiple layout changes unless the user asks.
   - Completion criterion: the exact requested block/label/row changed on the live page.

2. Before reporting success, verify the served page, not just the file.
   - Restart the relevant service/container if needed.
   - Fetch the live route with authenticated curl when applicable.
   - Confirm the expected CSS/HTML string is present in the served HTML.
   - Completion criterion: live HTML contains the new structure/classes/labels.

3. Verify visually in browser.
   - Open the actual route the user is viewing.
   - If the user complained “não mudou”, force reload or invalidate localStorage/layout keys before judging.
   - Use DOM measurements only as supporting evidence; visual alignment wins.
   - Completion criterion: screenshot confirms the requested block is visibly different.

4. If pixel math says correct but the user still sees wrong, treat it as unresolved.
   - Inspect nested content, padding, wrappers, CSS specificity, saved layout/localStorage, and browser cache.
   - Prefer structural HTML changes over piling more CSS overrides.
   - Completion criterion: the perceived visual problem is removed, not merely mathematically explained.

5. Preserve operational safety.
   - Do not implement device write actions, power changes, SNMP write, or destructive operations without explicit OID/credential/range/confirmation from the user.

6. Save reusable learning.
   - After repeated corrections or a tricky layout failure, update this skill or create a narrower skill.
   - Do not save temporary task progress, credentials, URLs, ports, screenshots, or stale artifact IDs as memory.

## Common Pitfalls

1. CSS grid measurements can be equal while visual width appears unequal because internal content, padding, min-width, or wrapper structure differs.
2. Before styling nested dashboard content, inspect the actual rendered/template class names. Do not assume old selectors still match; e.g. a card may use `.rf-pairs` while stale CSS targets `.channels`, causing apparent non-evolution or clipping.
3. Browser localStorage can preserve a broken edit-mode layout; change/invalidate the layout key after structural layout changes.
3. A template file can be patched while the container still serves old code; always restart/verify served HTML.
4. Saying “feito” based only on grep or computed width frustrates the user; always verify visually.
5. Appending many override rules creates sediment. If overrides fail twice, refactor the structure.
6. Zabbix schemas vary: `item_rtdata` may not contain `lastvalue/lastclock`; inspect `SHOW COLUMNS` before querying it. For Radwin UAS, the visible counter may need fallback to custom accumulated items like `Segundos Indisponíveis - Acumulado Geral` / `radwin.uas.acumulado.geral` when `Radwin IF 101 UAS` has no history.

## Verification Checklist

- [ ] Only the requested block/change was targeted.
- [ ] Backup created before editing production template.
- [ ] Service/container restarted.
- [ ] Live route fetched successfully.
- [ ] Served HTML contains the intended change.
- [ ] Browser screenshot shows visible change.
- [ ] Console has no JavaScript errors.
- [ ] If user previously reported no change, cache/localStorage/layout-key effects were considered.
