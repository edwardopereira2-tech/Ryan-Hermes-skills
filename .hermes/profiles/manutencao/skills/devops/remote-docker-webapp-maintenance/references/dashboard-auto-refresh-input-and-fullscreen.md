# Auto-refresh dashboard inputs and fullscreen controls

Use this pattern when a live monitoring/dashboard page refreshes itself with `setInterval(load, ...)` and also contains operator-editable fields or needs fullscreen across several tabs/routes.

## Problem

A common implementation re-renders a whole panel or grid with `innerHTML` every refresh. If an operator is typing into a field such as desired radio TX power, the refresh destroys and recreates the input, so the value appears to “sumir sozinho” before they can apply it.

## Safe input preservation pattern

1. Track focused/draft input state.

```js
let txDraft = '';
document.addEventListener('input', e => {
  if (e.target && e.target.id === 'txTarget') txDraft = e.target.value;
});
function txInputLocked(){
  const el = document.getElementById('txTarget');
  return !!(el && document.activeElement === el);
}
function restoreTxDraft(){
  const el = document.getElementById('txTarget');
  if (el && txDraft) el.value = txDraft;
}
```

2. In `load()`, avoid destructive render while the field is focused.

```js
async function load(){
  try {
    const r = await fetch('/api/...');
    if (!r.ok) throw new Error(r.status);
    const data = await r.json();
    if (txInputLocked()) {
      const st = document.getElementById('stamp');
      if (st) st.textContent = 'Atualizado ' + new Date().toLocaleTimeString('pt-BR');
      return;
    }
    render(data);
  } catch (e) {
    if (!txInputLocked()) {
      document.getElementById('grid').innerHTML = '<div class="panel empty">Falha ao carregar: '+e+'</div>';
    }
  }
}
```

3. After `render()` recreates the HTML, restore drafts before layout observers run.

```js
document.getElementById('grid').innerHTML = `...`;
restoreTxDraft();
applyLayout();
watchLayout();
```

4. Keep dangerous write buttons non-destructive until operational details are known.

```js
function txApply(){
  const el = document.getElementById('txTarget');
  const v = (el && el.value || '').trim();
  if (!v) { alert('Informe a potência desejada em dBm antes de aplicar.'); el?.focus(); return; }
  alert('Potência desejada '+v+' dBm mantida na tela. Aplicação real no rádio continua bloqueada até confirmar OID/comunidade SNMP write e faixa segura.');
}
```

Do not perform RF/SNMP writes without explicit OID, write credential/community, safe range, and confirmation behavior.

## Reusable fullscreen control

When the user asks for fullscreen in all dashboard tabs, patch every main template/view, not just the active page.

CSS:

```css
.dash-fullscreen-btn{
  position:fixed;right:14px;bottom:14px;z-index:99999;
  border:1px solid rgba(148,163,184,.35);border-radius:12px;
  background:rgba(7,17,31,.88);color:#e8f1ff;
  padding:10px 13px;font-weight:800;font-size:13px;
  display:inline-flex;align-items:center;gap:8px;cursor:pointer;
  box-shadow:0 12px 30px rgba(0,0,0,.28);backdrop-filter:blur(8px)
}
.dash-fullscreen-btn:hover{background:rgba(14,165,233,.92);color:#03111f;border-color:#38bdf8}
:fullscreen{background:#07111f}
```

Button:

```html
<button class="dash-fullscreen-btn" type="button" onclick="toggleDashFullscreen()" title="Tela cheia">
  <i class="fa-solid fa-expand"></i><span>Tela cheia</span>
</button>
```

JS:

```js
function toggleDashFullscreen(){
  const target = document.documentElement;
  if (!document.fullscreenElement) {
    const req = target.requestFullscreen || target.webkitRequestFullscreen || target.msRequestFullscreen;
    if (req) req.call(target);
  } else {
    const exit = document.exitFullscreen || document.webkitExitFullscreen || document.msExitFullscreen;
    if (exit) exit.call(document);
  }
}
function updateDashFullscreenButton(){
  const b = document.querySelector('.dash-fullscreen-btn');
  if (!b) return;
  const on = !!document.fullscreenElement;
  b.innerHTML = on
    ? '<i class="fa-solid fa-compress"></i><span>Sair tela cheia</span>'
    : '<i class="fa-solid fa-expand"></i><span>Tela cheia</span>';
}
document.addEventListener('fullscreenchange', updateDashFullscreenButton);
document.addEventListener('webkitfullscreenchange', updateDashFullscreenButton);
```

## Verification checklist

- Restart the container/app if templates are not hot-reloaded.
- For each main route, authenticated if needed, assert HTTP 200 and a unique marker such as `DASH_FULLSCREEN_OPTION_V1`.
- On the route with the editable field, assert markers for both the focus-lock and draft-restore patterns.
- Exercise the field manually or with browser automation: type a value, wait longer than the refresh interval, confirm the value remains.
- Check recent container logs for `ERROR`, `Traceback`, `500`, and DB errors.
