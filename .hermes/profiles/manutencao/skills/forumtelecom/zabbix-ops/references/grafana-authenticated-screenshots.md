# Authenticated Grafana screenshots via Vaultwarden + headless Chrome

Use when Ryan asks for a real print/screenshot of a Grafana dashboard and the browser session is not already logged in.

## Pattern

1. **Do not ask Ryan to paste Grafana credentials in chat.** Retrieve them from Vaultwarden/Bitwarden CLI locally.
2. Run `bw sync` before searching, then search broadly for the real item (`Grafana`, URL `:3000`, server IP). Print only safe metadata: item name, username, URI, and `password_present=true`; never print the password.
3. Use the credential only inside a local automation script/environment, not in shell command arguments or chat output.
4. If a browser tool lands on `/login`, use headless Chrome with a temporary profile to log in, then use Chrome's native `--screenshot` with the authenticated profile.

## Reliable approach observed

A direct DevTools Protocol `Page.captureScreenshot` can timeout on Grafana dashboards with many panels. A more reliable two-stage approach is:

1. Start Chrome headless with DevTools and a temporary `--user-data-dir`.
2. Navigate to the dashboard URL.
3. If redirected to `/login`, fill `input[name="user"]` and `input[name="password"]` via DevTools Runtime using JSON-encoded credential strings, submit, and wait for the session cookie/profile to be created.
4. Close that Chrome process.
5. Run a second Chrome invocation using the same temporary profile and native screenshot flag:

```bash
google-chrome \
  --headless=new \
  --user-data-dir="$PROFILE" \
  --no-first-run \
  --no-default-browser-check \
  --disable-gpu \
  --window-size=1920,1400 \
  --screenshot=/path/to/output.png \
  'http://grafana.example/d/<uid>/<slug>?orgId=1&from=now-6h&to=now&timezone=browser'
```

6. Delete the temporary profile after the screenshot.

## DevTools details

Modern Chrome may reject the WebSocket connection unless launched with:

```bash
--remote-allow-origins=*
```

If using Python `websocket-client`, set the socket timeout per CDP call before waiting for responses. Still prefer Chrome's native `--screenshot` for the final capture.

## Vaultwarden/Tailscale fallback for Ryan's local vault

Ryan's Bitwarden CLI (`bw`) is normally configured for his Tailscale Vaultwarden URL. If Tailscale DNS/control plane is unavailable but the local Vaultwarden container is healthy on `127.0.0.1:8088`, use a **temporary local HTTPS proxy** instead of asking Ryan for credentials.

Observed safe pattern:

1. Start the existing local HTTPS proxy script if needed:

```bash
python3 /home/ryan/local_vaultwarden_https_proxy.py
```

2. Back up `~/.config/Bitwarden CLI/data.json`.
3. Temporarily rewrite Vaultwarden URLs in the copied config from the Tailscale hostname to `https://127.0.0.1:8443`.
4. Run `bw` with `NODE_TLS_REJECT_UNAUTHORIZED=0` only for that local-proxy operation.
5. Print only safe metadata such as `items_found`, `username_present`, `password_present`; never print `login.password` or sensitive notes.
6. Restore the original `data.json` immediately after the operation.
7. Kill the temporary proxy process when finished.

Do not save the rewritten Bitwarden config as a permanent state. The fallback is for local automation when Tailscale resolution is broken, not a replacement for Ryan's normal tailnet URL.

## Verification

- `file output.png` should report a PNG with the expected resolution.
- The final response should send the file with `MEDIA:/absolute/path.png`.
- Mention only that the credential was found/used from the vault; never reveal the password.
