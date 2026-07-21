# Equipment troubleshooting dashboard layout notes

Use these notes when building or refactoring compact per-equipment troubleshooting dashboards inside a Dockerized monitoring webapp.

## Layout pattern that worked

The user rejected free-flowing card layouts as “disforme”/“bagunçado”. Use a fixed CSS grid with named areas so panels snap into predictable positions. Do not keep tweaking individual cards when the grid is structurally wrong.

Preferred layout:

- left column: `Status TMU`, `Uptime TMU`, `Uptime Switch`, stacked vertically with the same width/height.
- top center: one large centered `Base conectada` / TBS name. Do not repeat the base in RF/detail blocks.
- top right: compact `Potência do rádio / configuração` card, same row as the base, roughly half the height of earlier versions; no explanatory legend under the input.
- second row: latency/loss, RSSI minimum, delta chains, compact temperature gauge, with the small KPI blocks sharing the row cleanly.
- middle rows: `RF / Rádio` and `Canais RF` symmetric in width; RF channels use stacked TBS/TMU pairs in one block.
- RF quality row: counters should fill the available width as readable rectangular cells, not tiny chips lost inside a huge card.
- bottom: switch port table beside active problems.

Example CSS shape for the current preferred equipment layout, including the user's latest correction that the four KPI blocks must sit directly under `Base conectada` + `Potência/configuração`:

```css
.dash {
  display: grid;
  grid-template-columns: 220px repeat(12, 1fr);
  grid-template-areas:
    "left base base base base base base tx tx tx tx tx tx"
    "left latency latency latency rssi rssi rssi temp temp temp delta delta delta"
    "left rf rf rf rf rf rf chans chans chans chans chans chans"
    "qual qual qual qual qual qual qual qual qual qual qual qual qual"
    "sw sw sw sw sw sw sw prob prob prob prob prob prob";
  gap: 10px;
  align-items: start;
}
```

This places `LOSS/LATÊNCIA`, `RSSI MÍNIMO`, `TEMPERATURA TMU`, and `DELTA CHAINS` in one row immediately under the base/power row. Use `getBoundingClientRect()` to verify row positions numerically (same `y` for the four KPI blocks; base and TX in the row above).

Use double quotes inside `grid-template-areas` when patching with scripts. A previous patch stripped the quotes and silently invalidated the grid, causing severe overlap and huge blank areas even though the HTML still loaded.

When the user asks to resize/alignment-fix one block at a time, make only that one layout change and verify it numerically before doing adjacent refinements. For equal-width requests such as “Base conectada da largura do bloco Potência”, check the rendered `getBoundingClientRect().width` of both blocks. CSS grid may still produce unequal widths when:

- the number of named areas in `grid-template-areas` does not match declared columns;
- a panel-level `min-width` forces implicit/expanded grid tracks;
- an input/button inside a card imposes an intrinsic width.

For equal-width top cards, ensure the grid has the correct column count and remove/override panel intrinsic minimums, e.g. `.panel { min-width: 0; }`, `.base { min-width: 0; }`, `.tx { min-width: 0; }`, and use `minmax(0, 1fr)` inside nested grids such as TX controls. Verify with a console expression like:

```js
(() => {
  const b = document.querySelector('[data-key="base"]').getBoundingClientRect();
  const t = document.querySelector('[data-key="tx"]').getBoundingClientRect();
  return {base: Math.round(b.width), tx: Math.round(t.width), diff: Math.round(b.width - t.width)};
})()
```

Do not claim equal widths from visual inspection alone; report the measured pixel difference when the user is iterating on precise layout.

## User-specific visual requirements captured

- Do not show visible data age/SNMP age labels unless explicitly requested.
- Do not put small subtitle/metadata text under the equipment tag in the page header.
- Use the equipment icon/image from the existing fronts dashboard, not a generic troubleshooting/medical icon.
- The connected base/TBS name should be large and centered, and should appear only once.
- Uptime TMU and uptime switch must be two blocks, stacked in the left column, same size.
- Uptime colors: red <= 10 min, yellow <= 30 min, green afterward.
- RF channel pairs must be in the same block and stacked vertically: TBS C1 over TMU C1, TBS C2 over TMU C2, etc.; label the remote side as TBS, not HBS. Title the block `Canais RF`.
- `RF / Rádio` and `Canais RF` should have matching/symmetric widths when placed side by side.
- Temperature should be a compact rounded gauge, not a tall/empty card; omit legend text. Bands: blue <10°C, green through 35°C, yellow 36–47°C, orange 48–54°C, red >=55°C.
- Modulation must show theoretical protocol throughput next to the modulation label, e.g. `1x 256-QAM 40MHz` + `162 Mbps teórico AC`.
- Switch should be a compact table, not a badge grid: port, status, speed, duplex, input, output, CRC.
- Active problems can sit beside the switch table with internal scrolling.
- TX power/config should be a distinct compact card on the right, with value, direction cue, dBm input and Apply button. Remove explanatory/legend text from this card unless asked.

## RF quality counters and history

For RF quality (`UAS`, `ES`, `SES`, `BBE`, `Integrity`, RSL/BBER thresholds):

- Do not render them as tiny pills in a large empty card; use a small grid of rectangular cells so the data fills the block.
- If counters are non-zero and the API already exposes per-item clocks such as `air_uas_clock`, show a compact history line, for example:
  - `Histórico RF: UAS 3 às 14:22 • ES 1 às 14:25`
- If all counters are zero/empty, show a concise neutral line such as:
  - `Histórico RF: sem eventos ativos nos contadores exibidos.`
- Do not invent historical timestamps. Use Zabbix item clocks or actual event/problem history only.

Example helper:

```js
function ts(c) {
  return c ? new Date(c * 1000).toLocaleTimeString('pt-BR', {hour: '2-digit', minute: '2-digit'}) : '--';
}
function rfHist(d) {
  let rows = [
    ['UAS', 'air_uas'], ['ES', 'air_es'], ['SES', 'air_ses'], ['BBE', 'air_bbe'],
    ['Integrity', 'air_integrity'], ['RSL thr1', 'air_rsl_thr1'],
    ['RSL thr2', 'air_rsl_thr2'], ['BBER', 'air_bber_thr1']
  ].filter(x => Number(d[x[1]] || 0) > 0)
   .map(x => x[0] + ' ' + d[x[1]] + ' às ' + ts(d[x[1] + '_clock']));
  return rows.length ? 'Histórico RF: ' + rows.join(' • ')
                     : 'Histórico RF: sem eventos ativos nos contadores exibidos.';
}
```

## AC modulation theoretical throughput helper

For the Radwin-like AC modulation code used in this dashboard, the UI used this mapping for 40 MHz channels:

```js
function teor(x) {
  if (!x || !x.raw) return '--';
  let r = String(x.raw).padStart(8, '0');
  let streams = Number(r[0] || 1);
  let modCode = r.slice(1, 4);
  let fec = r.slice(4, 6);
  let table = {
    "004": {"12": 27, "23": 36, "34": 40.5, "56": 45},
    "016": {"12": 54, "23": 72, "34": 81, "56": 90},
    "064": {"12": 81, "23": 108, "34": 121.5, "56": 135},
    "256": {"12": 108, "23": 144, "34": 162, "56": 180}
  };
  let one = table[modCode] && table[modCode][fec];
  if (!one) return '--';
  return (one * streams) + ' Mbps teórico AC';
}
```

Validate this mapping against the vendor protocol table before using it for other radio models or channel widths.

## Safety for radio TX power controls

It is acceptable to add a visual input/button for desired TX power, but do not execute writes until the user provides and confirms:

- SNMP write OID/API method;
- write community/credential handling;
- safe min/max range per radio model;
- whether clicking Apply should show a confirmation.

Never silently send a live RF power change from a UI mockup.

## Resizable/edit-mode layout pitfall

If the user asks for resizable blocks in an edit mode, do not change the dashboard layout engine when entering edit mode. A previous implementation switched `.dash` from CSS grid to flex (`display:flex; flex-wrap:wrap`) and applied default fixed widths; clicking `Editar layout` immediately rearranged the whole dashboard before the user touched anything.

Safer pattern:

- Keep edit mode on the same named CSS grid: `.edit-mode .dash { display: grid; }`.
- Add resize affordances only to the panels (`resize: both; overflow: auto; outline: dashed ...`).
- Do not apply new default widths/heights on edit-mode activation; use current grid placement as the starting point.
- Store layout state under a versioned key so broken old localStorage layouts are ignored, e.g. `troubleshooting-layout-grid-v2-${TAG}`.
- In a grid-aligned operations dashboard, save height-only adjustments by default. Let the grid continue controlling widths/columns so the horizontal alignment does not break.
- If true width editing is needed later, implement column-span controls or a drag/grid library; do not free-resize widths inside the fixed named grid unless you are willing to reflow/validate the whole layout.

Example edit-mode CSS/JS pattern:

```css
.edit-mode .dash { display: grid; }
.edit-mode .panel,
.edit-mode .left {
  resize: both;
  overflow: auto;
  min-width: 180px;
  min-height: 70px;
  outline: 1px dashed rgba(56,189,248,.55);
  outline-offset: -4px;
}
```

```js
const layoutKey = 'troubleshooting-layout-grid-v2-' + TAG;
function saveLayout(k, el) {
  if (!editMode || !k) return;
  let m = savedLayout();
  m[k] = {h: Math.round(el.offsetHeight)}; // grid owns width
  localStorage.setItem(layoutKey, JSON.stringify(m));
}
function applyLayout() {
  let m = savedLayout();
  document.querySelectorAll('[data-key]').forEach(el => {
    let v = m[el.dataset.key];
    if (v) { el.style.height = v.h + 'px'; el.style.width = ''; }
  });
}
```

Always click `Editar layout` during browser verification and confirm that only edit outlines appear; the dashboard must not jump or reshuffle automatically.

## Verification checklist

- Use browser screenshot/vision, not just grep, because small CSS grid mistakes can produce large visual gaps.
- Confirm the page shows no visible data-age labels and no header subtitle under the equipment tag.
- Confirm the base/TBS name appears only once.
- Confirm the TX card has no legend/explanatory text.
- Confirm TBS/TMU channel pairs are vertical in the same card.
- Confirm `RF / Rádio` and `Canais RF` are symmetric in width.
- Confirm RF quality cells fill the block better than tiny chips.
- Confirm no large empty holes or overlapping panels remain after named-area changes.
