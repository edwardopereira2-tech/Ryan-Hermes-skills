# Bitwarden CLI recovery when Vaultwarden Tailscale hostname is unavailable

Use when Ryan's `bw` CLI is configured for his private Vaultwarden hostname but Tailscale/MagicDNS is temporarily unavailable, and an automation needs to read an already-unlocked vault item without exposing secrets.

## Normal path first

Ryan's preferred Vaultwarden URL is private HTTPS via Tailscale Serve. First check/fix the real path:

```bash
tailscale status --self
tailscale serve status
resolvectl query pop-os.taila1cd7b.ts.net
```

If Tailscale is simply down/logged out, prefer restoring Tailscale rather than building workarounds.

## What not to do

- Do not ask Ryan to paste `BW_SESSION`, master password, item passwords, or tokens in chat.
- Do not permanently rewrite `bw` to insecure HTTP; current Bitwarden CLI rejects HTTP anyway with `InsecureUrlNotAllowedError`.
- Do not leave temporary proxy processes or modified `~/.config/Bitwarden CLI/data.json` behind.

## Temporary local HTTPS proxy pattern

If the local Vaultwarden container is reachable at `http://127.0.0.1:8088` but `bw` requires HTTPS and Tailscale DNS is unavailable, a short-lived local HTTPS reverse proxy can bridge `https://127.0.0.1:8443` to `http://127.0.0.1:8088`.

Do **not** switch `bw` directly to `http://127.0.0.1:8088` and ask Ryan to log in there. Newer Bitwarden CLI versions may accept the config write but then fail on login/list with `InsecureUrlNotAllowedError: Insecure URL not allowed. All URLs must use HTTPS.` Use the HTTPS proxy first, then run the login/unlock commands with `NODE_TLS_REJECT_UNAUTHORIZED=0` only for that local self-signed endpoint.

Requirements:

- Use only on localhost.
- Set `NODE_TLS_REJECT_UNAUTHORIZED=0` only for the single `bw` command using the temporary self-signed proxy.
- Back up and restore `~/.config/Bitwarden CLI/data.json`.
- Kill the proxy immediately after the needed read.

Minimal proxy gotcha: when forwarding responses, do not pass through upstream `Content-Length` if you also set your own, or `bw` may fail with `HPE_UNEXPECTED_CONTENT_LENGTH / Duplicate Content-Length`.

## Safe sequence

1. Backup `bw` config:

```bash
cp ~/.config/'Bitwarden CLI'/data.json ~/.config/'Bitwarden CLI'/data.json.bak-hermes-local-server
```

2. Start a temporary localhost-only HTTPS reverse proxy to Vaultwarden local HTTP.

3. Replace the Tailscale URL in `data.json` with `https://127.0.0.1:8443`.

4. Run the minimum necessary command:

```bash
NODE_TLS_REJECT_UNAUTHORIZED=0 bw list items --search '<item-name>' --session "$BW_SESSION"
```

5. Restore config and kill proxy:

```bash
mv ~/.config/'Bitwarden CLI'/data.json.bak-hermes-local-server ~/.config/'Bitwarden CLI'/data.json
# kill the proxy process/session
```

## Reporting

Report only safe metadata:

```text
item name
username
URI/IP
password_present=True/False
```

Never print passwords, `BW_SESSION`, master password, Vaultwarden admin token, or raw config containing account tokens.

## Session-control pitfall

If Ryan explicitly asks to leave the temporary proxy active until a multi-step task is finished, do not kill it after the first subtask. Keep track of the background process/session id, use `NODE_TLS_REJECT_UNAUTHORIZED=0` only for the specific `bw` commands that target the self-signed local proxy, and clean up plus restore the original `data.json` only when the overall task is complete or Ryan asks to stop.
