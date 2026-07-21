# CA-01 RF dashboard session reference

This reference captures reusable details from an iterative CA-01 dashboard session without preserving transient task status.

## Context

The dashboard was a FastAPI/Jinja-style app backed by Zabbix data. The user iterated visually on an RF/TMU troubleshooting page and repeatedly corrected when CSS changes did not produce obvious visual changes.

## Useful patterns that worked

- For equal visual widths, structural HTML wrappers beat stacked CSS overrides.
  - Working pattern: put related panels in a dedicated row and use explicit equal columns.
  - Example concept: `rf-row { display:grid; grid-template-columns:1fr 1fr; }` with `RF / Rádio` and `Canais RF` as direct children.

- Invalidate saved browser layout after structural changes.
  - Change the layout/localStorage key when a saved edit-mode layout might keep old dimensions.

- Validate three layers before final response:
  1. edited file contains change;
  2. served HTML/API contains change after restart;
  3. browser screenshot shows the requested visual result.

## Visual preferences captured

- Base connected card: show only short base such as `TW-16`; make text large enough for the block.
- Potência/configuração: value should be prominent and controls must stay inside the block.
- RF/Rádio: do not duplicate TX power there if a separate potência block exists.
- RSL Min/Max: should fill available visual space but stay one line.
- Canais RF: TBS over TMU, values large and not clipped.
- Temperature: larger titles can overlap gauge; after increasing title sizes, re-check gauge spacing.

## Zabbix counter persistence lesson

RF error counters (UAS, ES, SES, BBE, Integrity, thresholds) may show latest zero even though troubleshooting needs the count since the radio has been up. Preserve the highest count since the current uptime window while uptime is non-zero.

Implementation notes:

- Compute `since_clock` from current time minus radio uptime, with a small grace margin.
- Query max counter values since that time.
- Choose history table by item type, not by assumption:
  - unsigned: `history_uint`
  - numeric float: `history`
- Treat `item_rtdata` as optional; verify schema for `lastvalue`/`lastclock` before querying.

## Anti-patterns from the session

- Repeated CSS patches without inspecting the live DOM caused apparent non-evolution.
- Reporting success from measurements alone frustrated the user when the screenshot still looked wrong.
- Styling stale selectors silently failed; inspect actual classes in the served template/DOM first.
