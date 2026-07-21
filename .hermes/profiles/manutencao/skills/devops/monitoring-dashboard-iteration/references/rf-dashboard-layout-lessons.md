# RF troubleshooting dashboard layout lessons

Session-derived checklist for refining a Docker-served RF/telecom troubleshooting dashboard.

## Symptoms seen

- User reported “na dash não mudou absolutamente nada” after CSS/template patches.
- Some changes were technically present in the file but not visually obvious because the grid still allocated space differently.
- Clicking “Editar layout” initially reorganized the whole dashboard because edit mode changed `.dash` from CSS grid to flex.
- Two blocks measured equal at one point, but the user still perceived unequal width because content/padding/min-width and grid structure affected the visual shape.

## Reliable verification pattern

After every visual change:

1. Restart or reload the actual serving container/app.
2. Fetch the protected page with an authenticated request and assert the new string/CSS is in the served HTML.
3. Open the exact route in browser.
4. Use DOM measurement:

```js
(() => {
  const box = sel => {
    const r = document.querySelector(sel).getBoundingClientRect();
    return {x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height), right: Math.round(r.right)};
  };
  return {
    base: box('[data-key="base"]'),
    tx: box('[data-key="tx"]'),
    rf: box('[data-key="rf"]'),
    chans: box('[data-key="chans"]')
  };
})()
```

5. Take a screenshot/vision check. Trust the user’s visual correction over a purely numeric pass if the perceived layout is still wrong.

## CSS fixes that mattered

- Keep edit mode in grid:

```css
.edit-mode .dash { display: grid; }
```

- Avoid edit-mode fixed widths that cause reflow:

```css
/* Do not add things like: .edit-mode .rf { width: 520px } */
```

- Equal-width paired panels, first attempt:

```css
.rf, .chans {
  justify-self: stretch !important;
  align-self: stretch !important;
  width: 100% !important;
  max-width: none !important;
  box-sizing: border-box !important;
  min-width: 0;
}
.rf .rf-grid,
.chans .channels {
  width: 100% !important;
  box-sizing: border-box !important;
}
```

- If the user still sees one side as wider, use a structural wrapper instead of piling on more overrides. Put only the paired panels in a dedicated 50/50 row and move subsequent panels below it:

```html
<div class="rf-row" data-key="rfrow">
  <div class="panel rf" data-key="rf">...</div>
  <div class="panel chans" data-key="chans">...</div>
</div>
<div class="panel qual" data-key="qual">...</div>
```

```css
.rf-row {
  grid-column: 1 / -1 !important;
  display: grid !important;
  grid-template-columns: minmax(0, 1fr) minmax(0, 1fr) !important;
  gap: 10px !important;
  width: 100% !important;
  align-items: stretch !important;
}
.rf-row .rf,
.rf-row .chans {
  grid-column: auto !important;
  width: 100% !important;
  min-width: 0 !important;
  max-width: none !important;
  box-sizing: border-box !important;
}
```

When applying this to a live dashboard, change the localStorage layout key so an old saved width/height cannot mask the structural fix.

- Grid token count must match column declarations. If using 14 area tokens per row, declare 14 columns or the browser may create implicit columns:

```css
.dash {
  display: grid;
  grid-template-columns: repeat(14, 1fr);
  grid-template-areas:
    "left left base base base base base base tx tx tx tx tx tx"
    "left left latency latency latency rssi rssi rssi temp temp temp delta delta delta"
    "rf rf rf rf rf rf rf chans chans chans chans chans chans chans";
}
```

## User-specific visual lessons

- Make changes one block at a time when the user asks; do not bundle several resizes.
- When the user says two blocks are not the same width, inspect both the outer bounding boxes and the internal content bounds.
- Report exact dimensions only after browser validation, e.g. `RF/Rádio 611.5px`, `Canais RF 611.5px`, `diff 0px`.
- Avoid saying “feito” until the screenshot and DOM both support it.

## RF dashboard content lessons

- Base connected should appear only once as the primary large block.
- Rename “Canais RF em pares” to “Canais RF” if the pairing is already visually obvious.
- RF quality counters should fill available space; small badges in a large block look unfinished.
- If counters such as UAS/ES/SES/BBE/Integrity indicate errors, show the event timestamp/history near the quality block when available.
