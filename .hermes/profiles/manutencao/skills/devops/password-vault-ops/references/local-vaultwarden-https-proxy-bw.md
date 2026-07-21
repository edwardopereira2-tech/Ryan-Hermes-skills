# Local Vaultwarden HTTPS proxy for Bitwarden CLI

Use this when Vaultwarden is bound locally at `127.0.0.1:8088` and Bitwarden CLI rejects plain HTTP, but the user wants Hermes to use the local vault without Tailscale Serve.

## Pattern

1. Keep Vaultwarden private on localhost:

```text
Vaultwarden container: 127.0.0.1:8088 -> container:80
Local HTTPS proxy: https://127.0.0.1:8443 -> http://127.0.0.1:8088
```

2. Run the HTTPS proxy as a user service, not an ad-hoc `/tmp` process:

```text
~/.config/systemd/user/vaultwarden-https-proxy.service
/home/ryan/docker/vaultwarden/https-proxy.py
/home/ryan/docker/vaultwarden/proxy-cert/{cert.pem,key.pem}
```

3. Use a small wrapper for Bitwarden CLI so the self-signed certificate exception is scoped only to vault operations:

```bash
#!/usr/bin/env bash
export NODE_TLS_REJECT_UNAUTHORIZED=0
exec /home/ryan/.local/bin/bw "$@"
```

Example path:

```text
/home/ryan/.local/bin/bw-vw
```

4. Configure `bw` to point at the local HTTPS endpoint:

```bash
bw-vw config server https://127.0.0.1:8443 \
  --api https://127.0.0.1:8443/api \
  --identity https://127.0.0.1:8443/identity
```

If `bw config` says `Logout required before server config update`, either perform a clean `bw-vw logout` with user approval or patch Bitwarden CLI `data.json` carefully after backing it up.

5. Store the unlock session in a local protected file only after the user enters the master password locally:

```bash
bw-vw unlock --raw > /home/ryan/docker/vaultwarden/.bw_session
chmod 600 /home/ryan/docker/vaultwarden/.bw_session
```

Do not ask the user to paste the master password or session token into chat.

## Hermes read/write wrapper

A durable wrapper can make Hermes vault operations stable:

```bash
#!/usr/bin/env bash
set -euo pipefail
SESSION_FILE="${BW_SESSION_FILE:-/home/ryan/docker/vaultwarden/.bw_session}"
PROXY_SERVICE="vaultwarden-https-proxy.service"
BW="/home/ryan/.local/bin/bw-vw"

systemctl --user is-active --quiet "$PROXY_SERVICE" || systemctl --user start "$PROXY_SERVICE"

if [[ ! -s "$SESSION_FILE" ]]; then
  echo "BW_SESSION file missing: $SESSION_FILE" >&2
  echo "Run: bw-vw unlock --raw > $SESSION_FILE && chmod 600 $SESSION_FILE" >&2
  exit 20
fi

SESSION="$(tr -d '\r\n' < "$SESSION_FILE")"
if [[ -z "$SESSION" ]]; then
  echo "BW_SESSION file is empty: $SESSION_FILE" >&2
  exit 21
fi

exec "$BW" --session "$SESSION" "$@"
```

Example path:

```text
/home/ryan/.local/bin/hermes-bw
```

## Validation

Read validation:

```bash
hermes-bw list items --search SRV-Linux-10.148.8.27
```

Write validation should create and then delete a harmless temporary secure note, then verify it no longer exists:

```bash
hermes-bw get template item > /tmp/template.json
# edit template locally into HERMES_WRITE_TEST_DELETE_ME
hermes-bw encode < /tmp/item.json > /tmp/item.b64
hermes-bw create item "$(cat /tmp/item.b64)" --response
hermes-bw delete item <created-id>
hermes-bw sync
hermes-bw list items --search HERMES_WRITE_TEST_DELETE_ME
```

Expected result: read succeeds, create succeeds, delete succeeds, final search returns zero items.

## Pitfalls

- `bw status` may still show `locked`; commands with `--session` can still work if the saved session is valid.
- `The decryption operation failed` usually means wrong master password or stale/corrupted local crypto state. Run `bw-vw sync`; if needed, do `bw-vw logout`, `bw-vw login`, then unlock again locally.
- Keep `NODE_TLS_REJECT_UNAUTHORIZED=0` scoped to the wrapper. Do not export it globally.
- If switching away from Tailscale Serve, run `tailscale serve reset` and verify `tailscale serve status` prints `No serve config`.
