---
name: monitoring-dashboard-iteration
description: Iteratively build and refine operational monitoring/troubleshooting dashboards with verified visual layout, live app deployment, and user-directed one-block-at-a-time sizing changes.
tags:
  - dashboards
  - monitoring
  - troubleshooting
  - layout
  - docker
  - browser-qa
---

# Monitoring dashboard iteration

Use this skill when creating or refining operational dashboards for troubleshooting, NOC/field operations, Grafana-like status screens, RF/telecom views, Docker-served dashboard apps, or any task where the user is judging visual layout and data usefulness.

## Core workflow

1. Clarify the target screen/route only if it is not obvious. If the user names a dashboard route or equipment page, work directly on that route.
2. Edit the real served template/app, not a local mock, unless the user explicitly asks for a mockup.
3. Before saying a visual change is done, verify all of these:
   - the correct file/template was edited;
   - the container/server process was restarted or hot-reloaded;
   - the route being viewed is the same one the user is discussing;
   - the HTML/CSS served by the app contains the new selector/text/layout;
   - the browser has loaded the new version, not a cached/old view;
   - visual screenshot confirms the requested geometry.
4. For layout complaints, measure actual DOM rectangles with JavaScript, e.g. `getBoundingClientRect()`, and report pixel widths/heights/diffs when relevant.
5. Iterate one requested resize/alignment at a time when the user asks to proceed incrementally. Do not batch unrelated layout changes if they are steering visually.
6. Keep the final response short, concrete, and grounded in validation output.

## Visual QA discipline

For each block-level change:

1. Inspect current DOM/CSS geometry:
   - block x/y position;
   - width/height;
   - right edge if it must touch the page edge;
   - diff between paired blocks.
2. Apply the smallest CSS/template change that targets the requested block.
3. Restart/reload the app.
4. Verify served HTML contains the new CSS/template string.
5. Open the page in the browser and verify with screenshot.
6. Re-run DOM measurements.
7. Only then tell the user it changed.

If the user says “não mudou nada” or equivalent, treat that as a verification failure, not a disagreement. Immediately check:

- whether the template patch matched the actual served file;
- whether CSS grid areas are syntactically valid;
- whether a stale localStorage layout or browser cache is overriding the change;
- whether a min-width/min-height/content constraint is distorting the grid;
- whether the changed block has the right `data-key`/selector;
- whether the viewport is hiding the visible effect.

## CSS/grid pitfalls and fixes

- CSS grid `grid-template-areas` row width must match the declared number of columns. If an areas row has 12 tokens but the grid has `repeat(10, 1fr)` plus one fixed column, the browser can create implicit columns and visual widths will be surprising.
- Equal visual width requires both equal grid spans and no content-imposed min width. Add/check:
  - `min-width: 0` on grid children;
  - `box-sizing: border-box`;
  - `justify-self: stretch`;
  - `width: 100%`;
  - avoid fixed widths in edit mode.
- If two panels look unequal even when the computed width is equal, inspect inner grids/cards and padding. Users often judge visual width by inner content bounds, not only outer border.
- If the user still says paired panels are visually unequal after equal-width CSS and DOM measurements, stop trying more `width:100%` overrides. Make the layout structural: wrap the pair in a dedicated row/container with exactly two columns (`grid-template-columns:minmax(0,1fr) minmax(0,1fr)`), put only those two panels inside it, and invalidate old localStorage layout keys.
- Avoid changing a dashboard from `display:grid` to `display:flex` in edit mode unless the user explicitly wants a masonry/freeform editor. Switching layout mode can make the whole dashboard reorganize when the user clicks “Editar layout”.
- If edit mode supports resizing, keep the same base grid. Prefer saving heights first; saving arbitrary widths can break alignment in a grid-based operational dashboard.
- Use a new localStorage key when previous edit-mode logic may have saved broken layout values.

## Operational dashboard design preferences for this user class

- Minimize filler text and subtitles; operational dashboards should be compact and readable.
- Use high-contrast labels and values.
- Avoid data-age clutter unless the user asks for it.
- Prefer equipment-specific dashboard pages under an index/folder route instead of one crowded all-equipment screen.
- Use one visibly verified resize at a time.
- When adjusting RF/telecom troubleshooting dashboards:
  - show a large central connected base name;
  - use asset-matching equipment icons;
  - stack RF channel pairs TBS-over-TMU;
  - label HBS visually as TBS if that is the operational convention;
  - switch ports should be compact tables;
  - RF/Radio and Canais RF blocks should be symmetrical when paired;
  - keep active problems visible but scrollable.

## Data usefulness review

After layout is stable, briefly evaluate if important troubleshooting signals are missing. Useful RF/network additions may include:

- historical timestamp for UAS/ES/SES/BBE/Integrity events;
- speed expected vs actual per switch port;
- port function/description mapping;
- CRC/error deltas, not only total counters;
- likely-cause hints based on combined status, RSSI, modulation, CRC, link state;
- RSL/TSL min/max and worst-chain emphasis.

Do not add these automatically if the user is focused on layout; list them as candidates or add only the requested one.

## Safety

Do not implement real write actions, such as RF transmit-power changes, unless the user provides and approves:

- exact write OID/API endpoint;
- write credential/community/token;
- valid range per equipment model;
- confirmation workflow;
- rollback/verification procedure.

A visual “Aplicar” button can exist as a placeholder, but be explicit that it does not write to equipment until those controls are defined.

## Final response pattern

Keep it concise:

- “Feito.”
- What changed, naming the exact blocks.
- Verification: DOM numbers or screenshot/browser confirmation.
- File changed and backup, if relevant.
- If not fully achieved, say exactly what blocked it and the next smallest correction.

See `references/rf-dashboard-layout-lessons.md` for a concrete session-derived checklist and CSS patterns.