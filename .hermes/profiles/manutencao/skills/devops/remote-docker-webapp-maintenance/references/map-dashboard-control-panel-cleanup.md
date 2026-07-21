# Map dashboard control-panel cleanup

Use this reference when a map/dashboard side panel has accumulated experimental controls or a nearby action button disappears after UI changes.

## Pattern

1. Identify the live served template for the map view and create a timestamped backup before editing.
2. Restore critical adjacent controls first. For a right-side floating tools panel, keep a visible/minimizable header action:
   - explicit label such as `Minimizar`, not icon-only if the user says the button disappeared;
   - `display: inline-flex`, visible opacity/visibility, sufficient `z-index`, and non-transparent contrast;
   - verify the expand/open button still appears after collapse.
3. Remove rejected experimental UI completely, not just hidden CSS:
   - remove the controls from the panel markup;
   - remove event listeners bound to the removed controls;
   - remove state variables, update calls, and no-op/dangling function bodies;
   - remove bundled plugins/libraries that only supported the rejected feature, if no longer referenced.
4. Search for all feature terms after the edit (e.g. `heatmap`, `simpleheat`, `HeatLayer`, `activeHeatmapLayer`, `updateHeatmap`) and ensure only an intentional human comment remains, if any.
5. Extract inline `<script>` blocks and run a JS syntax check when possible; structural removals often leave dangling braces or fragments.
6. Restart the container/service if the template is served by a non-reloading app.
7. Verify authenticated live route:
   - route returns HTTP 200;
   - removed controls/libraries are absent from served HTML;
   - restored minimize/collapse marker is present;
   - logs show no new `ERROR`, `Traceback`, `500`, or JS-console issue if browser verification is available.

## Pitfalls

- Hiding an experimental feature with CSS is not enough when the user says to remove it for later redevelopment; hidden controls and unused plugins still create maintenance clutter and possible runtime calls.
- Removing controls without removing listener setup can break page initialization if code calls `document.getElementById(...).addEventListener` on a missing element.
- Regex deletion of JavaScript function bodies can leave dangling fragments after the replacement; always inspect or syntax-check the final JS.
- Icon-only minimize buttons can appear “missing” on dense dark panels. Use a labeled button after this feedback class.
