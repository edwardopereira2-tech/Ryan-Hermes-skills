# Portable Hermes/agent container pattern

Use this reference when Ryan wants to run Hermes or another stateful automation agent in Docker so it can be moved to another machine with minimal reconfiguration.

## Pattern

Keep the application image separate from portable state:

```text
app-docker-portable/
├── Dockerfile
├── docker-compose.yml
├── .env.example
├── .env                  # local only; do not share
├── docker/entrypoint.sh
├── scripts/
│   ├── import-current-state.sh
│   └── export-portable-backup.sh
├── data/                 # persistent application state
├── workspace/            # files/repos the agent may touch
└── ssh/                  # optional SSH keys/known_hosts
```

For Hermes specifically, mount the state as:

```yaml
volumes:
  - ./data/.hermes:/home/hermes/.hermes
  - ./workspace:/workspace
  - ./ssh:/home/hermes/.ssh
```

## Compose choices

For Ryan's Hermes gateway and LAN/NOC workflows, `network_mode: host` is usually the simplest option because it preserves access to local/LAN services, Tailscale-on-host, Ollama on `127.0.0.1`, and Telegram polling behavior.

Mounting `/var/run/docker.sock` is useful when the agent must inspect/control host containers, but it is high-privilege and should only be used on trusted machines:

```yaml
volumes:
  - /var/run/docker.sock:/var/run/docker.sock
```

## Dockerfile lessons

- Include `/usr/local/sbin:/usr/sbin:/sbin` in `PATH` before using `groupadd`/`useradd`; slim images may otherwise report `groupadd: not found` even when the package exists.
- Install `passwd` when using Debian slim images and creating users/groups.
- Make optional heavy tools build args instead of defaults. For example:

```dockerfile
ARG INSTALL_BITWARDEN_CLI=false
ARG INSTALL_DOCKER_CLI=false
RUN if [ "$INSTALL_BITWARDEN_CLI" = "true" ]; then apt-get update && apt-get install -y nodejs npm && npm install -g @bitwarden/cli; fi
```

This keeps the default image build fast and portable.

## Keeping the portable copy updated

For Ryan's Hermes portable container, prefer automation over a one-time copy:

- `sync-from-host.sh`: rsyncs `~/.hermes/` into `data/.hermes/` with a lock and restrictive permissions.
- `update-image.sh`: syncs first, then rebuilds the image. Use `docker compose build --no-cache hermes` when `HERMES_VERSION` is empty and the goal is to pick up the latest `hermes-agent` from pip.
- `use-docker-gateway.sh`: syncs first, stops/disables the host gateway service, then starts the Docker gateway.
- `docker-status.sh`: compact status helper for `docker compose ps`, `hermes --version`, and state size.

Systemd user timers are a good default:

```text
hermes-docker-portable-sync.timer         # every 15 min
hermes-docker-portable-image-update.timer # weekly, e.g. Sunday 03:30
```

Keep timer logs terse and never print `.env`, tokens, or auth files.

## Validation checklist

```bash
docker compose config -q
docker compose build <service>
docker compose run --rm --entrypoint hermes hermes --version
./scripts/sync-from-host.sh
systemctl --user is-active hermes-docker-portable-sync.timer
systemctl --user is-enabled hermes-docker-portable-sync.timer
```

Do not start a migrated gateway automatically when the host gateway may already be running with the same Telegram token; warn about duplicate gateway/bot conflicts. If Ryan says he wants to switch to Docker now, run the dedicated switch script instead of starting Docker on top of the host gateway.

## Portable backup script pattern

Write backups outside the directory being archived to avoid `file changed while reading` or truncated tarballs:

```bash
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUT="${1:-$(dirname "$ROOT")/app-portable-backup-$(date +%Y%m%d_%H%M%S).tar.gz}"
cd "$ROOT/.."
tar --warning=no-file-changed --ignore-failed-read -czf "$OUT" app-docker-portable
chmod 600 "$OUT"
```

Always validate the archive after creation:

```bash
tar -tzf "$OUT" >/tmp/portable-backup-list.txt
wc -l /tmp/portable-backup-list.txt
```

If validation fails with `unexpected end of file`, delete the archive and regenerate it; do not deliver an unvalidated backup.

## Documentation step

When Ryan asks to put the procedure in Obsidian, create a practical Markdown note with:

- objective and security warning;
- directory structure;
- exact commands for current machine and new machine;
- validation commands;
- troubleshooting section;
- checklist;
- wikilinks to relevant command/network notes.
