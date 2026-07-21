---
name: password-vault-ops
description: Use when setting up, operating, or integrating a password vault for infrastructure credentials, especially Bitwarden/Vaultwarden, Docker self-hosting, Tailscale HTTPS access, backups, and safe agent workflows around secrets.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [password-vault, bitwarden, vaultwarden, secrets, tailscale, docker, infra]
    related_skills: [docker-ops, hermes-agent]
---

# Password Vault Operations

## Overview

Use this skill when the user needs a secure vault for infrastructure assets: servers, switches, wireless radios, Zabbix, Grafana, firewalls, OLTs, and similar telecom systems. The core goal is to store credentials safely while keeping the agent from seeing or repeating secrets in chat.

Preferred architecture for Ryan's telecom environment:

1. **Password vault / cofre de senhas** for asset inventory and human access.
2. **Secrets manager / gerenciador de segredos** only when automation needs machine-readable secrets.
3. **Private HTTPS access / acesso HTTPS privado** for mobile and cross-device use.
4. Backups before any destructive or migration step.

When explaining English security terms to Ryan, include the English term and the Portuguese translation once near first use. Example: **English:** *backup* / **Português:** cópia de segurança.

## When to Use

Use for:

- Bitwarden Cloud versus Vaultwarden self-hosted decisions.
- Self-hosted Vaultwarden on Docker Compose.
- Password vault inventory design for telecom assets.
- Tailscale Serve, Cloudflare Tunnel, or reverse proxy options for HTTPS access.
- Backup/restore planning for vault data.
- Hermes integration with external secret tooling.

Do not use for:

- Storing passwords in Hermes memory or chat.
- Asking the user to paste passwords, API tokens, or master passwords into Telegram.
- Publishing a vault directly to the public internet without HTTPS, access control, and an explicit risk review.

## Safety Rules

1. **Never request secrets in chat.** If a token/password is required, instruct the user to type it locally into a terminal or web UI.
2. **Local-first default.** Bind new Vaultwarden deployments to `127.0.0.1` until HTTPS/private access is configured.
3. **No LAN plaintext for password vaults.** Browsers and Bitwarden clients may reject insecure URLs; even if they do not, HTTP over LAN is not acceptable for credentials.
4. **Back up before migration.** Before changing volumes, domains, HTTPS mode, or auth settings, create and verify a backup archive.
5. **Disable open signups after creating the owner account.** During initial setup `SIGNUPS_ALLOWED=true` is convenient; after the admin user exists, set it false unless new user onboarding is planned.
6. **Protect admin access.** Generate a strong admin token and store it only in local env/secret storage. Prefer a hashed `ADMIN_TOKEN` for Vaultwarden.

## Decision Guide

| Option | Use When | Notes |
|---|---|---|
| Bitwarden Cloud | User wants fastest setup and minimal maintenance | Not self-hosted; good mobile/extension UX |
| Vaultwarden self-hosted | User wants local control and a lightweight server | Needs backups, HTTPS/private access, and updates |
| Bitwarden Secrets Manager | Automation needs environment-style secrets | Different product from the normal password vault |
| KeePassXC | Offline-only vault is preferred | Harder for automation and multi-device sync |

For Ryan's local machine, a good default is Vaultwarden in Docker bound to localhost, then Tailscale Serve for private HTTPS.

## Asset Inventory Model

For each asset, store at minimum:

| Field | Example |
|---|---|
| Name / Nome | `SW-Core-Rack01` |
| Type / Tipo | `Switch` |
| IP or URL | `192.168.10.2` or `https://zabbix.example` |
| Username / Usuário | `admin` |
| Password / Senha | Stored in the vault only |
| Vendor / Fabricante | `TRENDnet` |
| Model / Modelo | `TPE-2840WS` |
| Location / Localização | `Rack principal` |
| Monitoring ID | `Zabbix host: SW-Core-Rack01` |
| Notes / Observações | Uplink, VLAN, customer, service role |

Suggested folder shape:

```text
Infra própria/
  Zabbix/
  Grafana/
  Servidores Linux/
  Docker/
  Proxmox/
Rede/
  Switches/
  Rádios Wireless/
  OLTs/
  Firewalls/
  Roteadores/
Clientes/
  Cliente A/
  Cliente B/
```

## Vaultwarden Docker Compose Pattern

### 1. Preflight

```bash
docker version
docker compose version
docker info
```

Completion criterion: Docker daemon is reachable and Compose works.

### 2. Create a local-only stack

Use a dedicated directory, a persistent `data/` volume path, and an env file that is not named `.env` if it contains `$argon2...` hashes. Docker Compose interpolates `$...` from project `.env` files and can corrupt Argon2 PHC strings.

Recommended file layout:

```text
~/docker/vaultwarden/
  docker-compose.yml
  vaultwarden.env
  data/
  backup.sh
  backups/
```

Minimal Compose:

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

Minimal env for first boot:

```dotenv
DOMAIN=http://localhost:8088
SIGNUPS_ALLOWED=true
INVITATIONS_ALLOWED=false
WEBSOCKET_ENABLED=true
ADMIN_TOKEN=<strong-token-or-argon2-phc>
```

Completion criterion: `docker compose ps` shows `vaultwarden` healthy and `curl http://127.0.0.1:8088/alive` returns a timestamp.

### 3. Hashing ADMIN_TOKEN pitfall

Vaultwarden supports Argon2 PHC strings for `ADMIN_TOKEN`, but Compose treats `$` specially. If the token is placed in an env file that Compose parses, escape every `$` as `$$`, or use a file name referenced by `env_file` and verify the container receives the intended value.

Validation:

```bash
docker inspect vaultwarden | jq -r '.[0].Config.Env[] | select(startswith("ADMIN_TOKEN=")) | split("=",2)[1] | startswith("$argon2id$")'
```

Completion criterion: Vaultwarden logs do not warn about plaintext `ADMIN_TOKEN`, and the container starts without `invalid Base64 encoding`.

### 4. Backups

Create a local backup script that archives `data/` and keeps a short retention window. Always verify a backup file was created and has owner-only permissions.

Example:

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

Completion criterion: a `.tgz` exists under `backups/` and restore instructions are clear.

## HTTPS / Remote Access Pattern

### Preferred: Tailscale Serve

Use Tailscale Serve when the user wants the simplest private HTTPS access without buying a domain or opening router ports.

Preflight:

```bash
tailscale status
tailscale ip -4
tailscale serve status
```

If Serve is disabled, `tailscale serve --bg 8088` may return a login URL like:

```text
Serve is not enabled on your tailnet.
To enable, visit: https://login.tailscale.com/f/serve?node=...
```

Ask the user to open that URL and enable Serve. Then run:

```bash
tailscale serve --bg 8088
tailscale serve status
```

Completion criterion: Tailscale prints a private HTTPS URL and `curl -I <url>` returns HTTP 200/3xx from Vaultwarden.

### Alternatives

| Option | Pros | Cons |
|---|---|---|
| Tailscale Serve | Easiest private HTTPS, no open ports | Requires Tailscale on devices |
| Cloudflare Tunnel | Good external HTTPS without open ports | Best with a domain and Cloudflare account |
| Reverse proxy | Full control | More moving parts and certificate management |
| Router port forward | Simple | Avoid for password vaults unless carefully hardened |

## Hermes Integration Notes

Hermes's built-in `hermes secrets bitwarden` command integrates with **Bitwarden Secrets Manager**, not the normal Bitwarden/Vaultwarden password vault. Do not imply that a Vaultwarden login item automatically syncs into Hermes secrets.

Practical path for this class of work:

1. Store human-facing asset credentials in Vaultwarden/Bitwarden Password Manager.
2. For automation, either configure Bitwarden Secrets Manager or install/configure Bitwarden CLI (`bw`) against the Vaultwarden server.
3. Keep unlock tokens/passwords out of Telegram; the user enters them locally.
4. Use read-only credentials where possible for diagnostics (SNMP, Zabbix API, Grafana API).

### Bitwarden CLI (`bw`) operational pattern

When using `bw` for Ryan's Vaultwarden, assume the web vault may have changed since the last command. Before reading an item for operations, set `BW_SESSION` from the local protected session file if Ryan created it, run `bw sync`, and print only safe metadata (name, folder, username, URI/IP, password-present boolean). Never print passwords, master passwords, `BW_SESSION`, admin tokens, or hashes.

If Ryan says a credential is in the cofre/vault after an initial search misses it, do not ask him to paste it. Re-sync and search broadly: try exact names, service names, IP/URL fragments, port numbers, and finally `bw list items` filtered locally over safe fields. Template items may appear alongside the real item; prefer entries with a concrete URI and `password_present=true` (for example `Grafana` with `http://<host>:3000/`) over `TEMPLATE - ...` items.

If the vault is logged in but `locked`, instruct Ryan to unlock locally and save the session token with mode `600`; do not ask him to paste it in Telegram:

```bash
export PATH="$HOME/.local/bin:$PATH"
bw unlock --raw > /home/ryan/docker/vaultwarden/.bw_session
chmod 600 /home/ryan/docker/vaultwarden/.bw_session
```

For SSH access using credentials from Vaultwarden, first verify host reachability and SSH port, then use a PTY-based prompt handler so the password is not exposed in command arguments or output. On `Permission denied`, distinguish network success from authentication failure and retry only after syncing the vault again if Ryan says the credential was updated. See `references/vaultwarden-bw-ssh-workflow.md` for the concrete safe workflow and reporting format.

### Durable local HTTPS proxy pattern

When the user chooses local-only Vaultwarden access instead of Tailscale Serve, keep Vaultwarden bound to `127.0.0.1:8088` and add a persistent local HTTPS proxy on `https://127.0.0.1:8443` for Bitwarden CLI. Scope the self-signed TLS bypass to a wrapper such as `bw-vw`; do not export `NODE_TLS_REJECT_UNAUTHORIZED=0` globally. For Hermes automation, use a second wrapper that starts the proxy if needed, reads `/home/ryan/docker/vaultwarden/.bw_session`, and passes `--session` to `bw-vw`. Validate both read and write by creating and deleting a temporary secure note. See `references/local-vaultwarden-https-proxy-bw.md` for the concrete implementation.

## Common Pitfalls

1. **Insecure URL not allowed.** Bitwarden clients may reject `http://...` and require HTTPS. Fix with Tailscale Serve, Cloudflare Tunnel, or a reverse proxy.
2. **Project `.env` corrupts Argon2 hashes.** Docker Compose interpolates `$argon2id$...`; use `vaultwarden.env`, escape dollars, and inspect the container env.
3. **Leaving signups open.** After creating the first account, set `SIGNUPS_ALLOWED=false` and recreate/restart.
4. **No backup before changes.** Vaults are critical infrastructure. Backup before changing domain, volumes, updates, or auth options.
5. **Confusing Bitwarden Password Manager and Secrets Manager.** They solve different problems; explain the distinction early.
6. **Publishing before HTTPS.** Keep `127.0.0.1` binding until the private HTTPS path is ready.

## Verification Checklist

- [ ] Docker and Compose are reachable.
- [ ] Vaultwarden container is healthy.
- [ ] `/alive` endpoint responds.
- [ ] Data is persisted under a known directory.
- [ ] Backup script exists and produced a test archive.
- [ ] Admin token is strong and not exposed in chat.
- [ ] If using hashed admin token, container receives a valid Argon2 PHC string.
- [ ] HTTPS/private access is configured before mobile/LAN use.
- [ ] Signups policy is intentional.
- [ ] User received clear next steps without any secrets being printed.

## References

- See `references/vaultwarden-tailscale-local.md` for a concrete local Vaultwarden + Tailscale Serve implementation recipe and pitfalls discovered during setup.
- See `references/vaultwarden-bw-ssh-workflow.md` for the safe Bitwarden CLI session, vault sync, and SSH-login workflow using stored credentials without exposing secrets.
- See `references/bitwarden-cli-tailscale-recovery.md` for the short-lived local HTTPS proxy recovery pattern when `bw` is configured for the Tailscale Vaultwarden hostname but Tailscale/MagicDNS is temporarily unavailable.
- See `references/local-vaultwarden-https-proxy-bw.md` for the durable local-only pattern: Vaultwarden on `127.0.0.1:8088`, persistent HTTPS proxy on `https://127.0.0.1:8443`, `bw-vw` wrapper for scoped self-signed TLS, and `hermes-bw` wrapper for read/write vault automation using a local session file.
