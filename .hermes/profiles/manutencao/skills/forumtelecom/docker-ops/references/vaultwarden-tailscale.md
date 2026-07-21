# Vaultwarden self-hosted com Docker + Tailscale Serve

Use quando o usuário quiser hospedar um cofre de senhas Bitwarden-compatible localmente e acessá-lo com HTTPS privado via Tailscale.

## Arquitetura segura padrão

- Container: `vaultwarden/server:latest`
- Porta local: bind em `127.0.0.1:<porta>` para não expor na LAN por acidente.
- Publicação privada: `tailscale serve --bg <porta>` gera HTTPS tailnet-only.
- Dados persistentes: volume bind `./data:/data`.
- Config sensível: arquivo `vaultwarden.env` com permissão `0600`.
- Backups: script local que arquiva `data/` e retém os últimos N backups.

## Compose base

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

## Ordem recomendada

1. Subir o Vaultwarden local-only em `127.0.0.1`.
2. Validar `curl http://127.0.0.1:<porta>/alive` e `docker compose ps` healthy.
3. Criar a primeira conta pelo navegador.
4. Desativar cadastro aberto: `SIGNUPS_ALLOWED=false` e `INVITATIONS_ALLOWED=false`.
5. Configurar Tailscale:
   - usuário instala/loga com `sudo tailscale up` quando sudo exige senha.
   - se `tailscale serve` negar permissão, pedir ao usuário rodar `sudo tailscale set --operator=$USER` uma vez.
6. Publicar privado: `tailscale serve --bg <porta>`.
7. Atualizar `DOMAIN=https://<maquina>.<tailnet>.ts.net` no env e recriar container.
8. Validar HTTPS: `curl -fsS https://<fqdn>/alive`.

## ADMIN_TOKEN com Argon2id

Vaultwarden avisa quando `ADMIN_TOKEN` está em texto puro. Gere hash com:

```bash
docker run --rm -it vaultwarden/server:latest /vaultwarden hash --preset owasp
```

Pitfall Docker Compose: hashes PHC contêm `$`. Em arquivo usado por Compose, escape como `$$` no `vaultwarden.env`, para o container receber `$` real.

Valide sem imprimir o token:

```bash
docker inspect vaultwarden \
  | python3 -c 'import json,sys; env=json.load(sys.stdin)[0]["Config"]["Env"]; print(any(e.startswith("ADMIN_TOKEN=$argon2id$") for e in env))'
```

## Backup local

Script típico:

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
```

Cron exemplo:

```cron
15 2 * * * /path/to/vaultwarden/backup.sh >> /path/to/vaultwarden/backups/backup.log 2>&1
```

## Bitwarden CLI (`bw`) contra Vaultwarden

Instalação via npm quando Node/npm existem:

```bash
npm install -g @bitwarden/cli
bw config server https://<fqdn-tailscale>
bw status
```

Login/desbloqueio deve ser feito pelo usuário localmente; nunca pedir senha mestra no chat:

```bash
bw login
export BW_SESSION="$(bw unlock --raw)"
bw sync
```

Para listar itens sem expor senhas, imprimir apenas nome, usuário e URI; nunca imprimir `login.password`.