# Vaultwarden + Tailscale Local Recipe

Session-derived recipe for setting up a local self-hosted Vaultwarden password vault and then exposing it through private HTTPS with Tailscale Serve.

## Target State

- Vaultwarden runs in Docker Compose.
- Web vault is initially bound only to `127.0.0.1:8088`.
- Data persists under `~/docker/vaultwarden/data`.
- Backups are local tar archives under `~/docker/vaultwarden/backups`.
- Tailscale Serve later exposes the local service with a private HTTPS URL.

## Preflight Commands

```bash
docker version
docker compose version
docker info
hostname -I
```

If Tailscale is planned:

```bash
tailscale version
tailscale status
tailscale ip -4
tailscale serve status
```

## Compose Layout

```text
~/docker/vaultwarden/
  docker-compose.yml
  vaultwarden.env
  data/
  backup.sh
  backups/
```

Bind to localhost until HTTPS is ready:

```yaml
ports:
  - "127.0.0.1:8088:80"
```

Validate:

```bash
cd ~/docker/vaultwarden
docker compose pull
docker compose up -d
docker compose ps
curl -fsS http://127.0.0.1:8088/alive
```

Expected Compose status contains `Up ... (healthy)` and `/alive` returns a timestamp.

## ADMIN_TOKEN Hash Pitfall

Vaultwarden may warn:

```text
You are using a plain text ADMIN_TOKEN which is insecure.
```

A hashed token is better, but Argon2 PHC strings contain `$` characters. Docker Compose interpolates `$...` in project `.env` files and can corrupt the hash, causing errors such as:

```text
The configured Argon2 PHC in ADMIN_TOKEN is invalid: invalid Base64 encoding
```

Mitigation:

1. Do not store the hash in a project file named `.env` if Compose will parse it for interpolation.
2. Use `vaultwarden.env` and reference it via `env_file`.
3. Escape dollar signs as `$$` if Compose is still parsing/interpolating the value.
4. Verify the value inside the container starts with `$argon2id$`.

Validation command:

```bash
docker inspect vaultwarden | jq -r '.[0].Config.Env[] | select(startswith("ADMIN_TOKEN=")) | split("=",2)[1] | startswith("$argon2id$")'
```

Also check logs after recreate:

```bash
docker compose logs --tail 50 vaultwarden
```

The plaintext warning should be gone and there should be no Base64 error.

## Backup Script

Use a `backup.sh` with owner-only permissions:

```bash
#!/usr/bin/env bash
set -euo pipefail
BASE="$HOME/docker/vaultwarden"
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

Validate once immediately:

```bash
chmod 700 backup.sh
./backup.sh
ls -lh backups
```

## Tailscale Serve Flow

If Tailscale is not installed, the user must install and authenticate it locally because `sudo tailscale up` requires their password and browser login.

Install/login instructions for the user:

```bash
curl -fsSL https://tailscale.com/install.sh | sh
sudo tailscale up
```

After login, inspect:

```bash
tailscale status
tailscale ip -4
tailscale serve status
```

Then publish Vaultwarden:

```bash
tailscale serve --bg 8088
tailscale serve status
```

If Tailscale replies that Serve is disabled, send the enable URL to the user and pause until they enable it:

```text
Serve is not enabled on your tailnet.
To enable, visit: https://login.tailscale.com/f/serve?node=...
```

After enablement, retry `tailscale serve --bg 8088` and validate the resulting private HTTPS URL.

## User-Facing Terms for Ryan

When explaining this setup to Ryan, translate important English technical terms:

- *self-hosted password vault* = cofre de senhas hospedado por você mesmo
- *healthcheck* = verificação automática de saúde
- *backup* = cópia de segurança
- *reverse proxy* = proxy reverso
- *HTTPS* = conexão criptografada segura
- *Secrets Manager* = gerenciador de segredos
- *Bitwarden CLI* = ferramenta de linha de comando do Bitwarden

## Final Verification

- `docker compose ps` shows `vaultwarden` healthy.
- `curl -fsS http://127.0.0.1:8088/alive` returns a timestamp.
- Tailscale node has an IP like `100.x.y.z`.
- `tailscale serve status` shows a route to local port `8088`.
- The user can load the HTTPS URL from a Tailscale-authenticated device.
