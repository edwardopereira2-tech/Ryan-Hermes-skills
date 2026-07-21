# Vaultwarden self-hosted + Tailscale + Bitwarden CLI

Use this reference when deploying a private password vault for telecom/infra operations.

## Pattern

- Run Vaultwarden with Docker Compose.
- Bind the container to `127.0.0.1:<port>` first; do not expose the password vault directly on the LAN or internet.
- Publish private HTTPS with Tailscale Serve.
- Use Bitwarden CLI (`bw`) for controlled local vault access; never ask the user to paste the master password in chat.

## Compose baseline

```yaml
services:
  vaultwarden:
    image: vaultwarden/server:latest
    container_name: vaultwarden
    restart: unless-stopped
    env_file:
      - vaultwarden.env
    volumes:
      - ./data:/data
    ports:
      - "127.0.0.1:8088:80"
    healthcheck:
      test: ["CMD", "curl", "-fsS", "http://127.0.0.1/alive"]
      interval: 30s
      timeout: 5s
      retries: 5
      start_period: 30s
```

Use `vaultwarden.env` instead of project `.env` when `ADMIN_TOKEN` is an Argon2 PHC string. Docker Compose interpolates `$...` in `.env`/env files; escape dollar signs as `$$` if needed.

## Safe env settings

```env
DOMAIN=https://<tailscale-fqdn>
SIGNUPS_ALLOWED=false
INVITATIONS_ALLOWED=false
WEBSOCKET_ENABLED=true
ADMIN_TOKEN=$$argon2id$$...
```

Initial bootstrap can temporarily use `SIGNUPS_ALLOWED=true`; after the first account is created, change it to `false` and recreate the container.

## Admin token hardening

Vaultwarden warns when `ADMIN_TOKEN` is plaintext. Generate a PHC hash with the container:

```bash
docker run --rm -it vaultwarden/server:latest /vaultwarden hash --preset owasp
```

Then store the resulting Argon2id PHC string in `vaultwarden.env`, escaping `$` as `$$` for Compose. Recreate the container and verify logs no longer show the plaintext-token warning.

## Tailscale Serve

Prereqs:

```bash
sudo tailscale up
sudo tailscale set --operator=$USER   # optional, allows non-root serve config
```

If serve is disabled for the tailnet, `tailscale serve --bg 8088` prints an enable URL. Have the user enable it in Tailscale admin, then run:

```bash
tailscale serve --bg 8088
tailscale serve status
```

Expected shape:

```text
https://<host>.<tailnet>.ts.net (tailnet only)
|-- / proxy http://127.0.0.1:8088
```

Update Vaultwarden `DOMAIN` to that HTTPS URL and recreate the container.

## Backup

Create `/path/to/vaultwarden/backup.sh`:

```bash
#!/usr/bin/env bash
set -euo pipefail
BASE="/path/to/vaultwarden"
BACKUP_DIR="$BASE/backups"
TS="$(date +%Y%m%d_%H%M%S)"
mkdir -p "$BACKUP_DIR"
cd "$BASE"
docker exec vaultwarden /vaultwarden backup >/dev/null 2>&1 || true
tar -czf "$BACKUP_DIR/vaultwarden-data-$TS.tgz" data
chmod 600 "$BACKUP_DIR/vaultwarden-data-$TS.tgz"
ls -1t "$BACKUP_DIR"/vaultwarden-data-*.tgz 2>/dev/null | tail -n +15 | xargs -r rm -f
echo "$BACKUP_DIR/vaultwarden-data-$TS.tgz"
```

Schedule with cron, e.g. daily at 02:15:

```bash
15 2 * * * /path/to/vaultwarden/backup.sh >> /path/to/vaultwarden/backups/backup.log 2>&1
```

## Bitwarden CLI (`bw`) against Vaultwarden

Install via npm if Node/npm are already available:

```bash
npm install -g @bitwarden/cli
bw config server https://<tailscale-fqdn>
bw status
```

The user must run login/unlock locally:

```bash
bw login
bw unlock --raw > /path/to/vaultwarden/.bw_session
chmod 600 /path/to/vaultwarden/.bw_session
```

Future commands can use:

```bash
export BW_SESSION="$(cat /path/to/vaultwarden/.bw_session)"
bw list items --session "$BW_SESSION"
```

Do not print item JSON directly in chat; sanitize output to names, folder, username, URI, field names, and `has_password=True/False` only.

## Verification checklist

- [ ] `docker compose ps` shows `vaultwarden` healthy.
- [ ] `curl -fsS http://127.0.0.1:<port>/alive` works locally.
- [ ] `tailscale serve status` shows HTTPS tailnet-only proxy.
- [ ] `curl -fsS https://<tailscale-fqdn>/alive` works.
- [ ] `SIGNUPS_ALLOWED=false` after first user is created.
- [ ] Backup script runs and writes a `600` tarball.
- [ ] `bw status --raw` shows correct server and, when session file is used, `unlocked`.
