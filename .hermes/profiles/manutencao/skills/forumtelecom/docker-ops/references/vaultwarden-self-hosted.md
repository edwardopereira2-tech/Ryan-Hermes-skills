# Vaultwarden self-hosted com Docker Compose

Use esta referência quando o usuário quiser um cofre de senhas self-hosted compatível com Bitwarden para inventário de infraestrutura, servidores, switches, rádios, Zabbix/Grafana e credenciais operacionais.

## Padrão seguro inicial

- Deploy em Compose, não `docker run` ad-hoc.
- Bind local por padrão: `127.0.0.1:8088:80` até configurar HTTPS/Tailscale/túnel.
- Dados persistentes em `./data:/data`.
- Arquivo de ambiente com nome explícito, por exemplo `vaultwarden.env`; evite arquivo `.env` no diretório do Compose quando houver hashes com `$`, porque o Docker Compose tenta interpolar variáveis.
- `vaultwarden.env` deve ter permissão `0600`.
- `SIGNUPS_ALLOWED=true` só durante criação do primeiro usuário; depois recomendar `false`.
- Criar script de backup que arquiva `data/` e mantém retenção local mínima.

## Compose mínimo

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

## `vaultwarden.env` mínimo

```env
DOMAIN=http://localhost:8088
SIGNUPS_ALLOWED=true
INVITATIONS_ALLOWED=false
WEBSOCKET_ENABLED=true
ADMIN_TOKEN=<argon2id phc hash, com $ escapado como $$ para Compose>
```

## Gotcha: ADMIN_TOKEN Argon2 + Docker Compose

Vaultwarden recomenda `ADMIN_TOKEN` como hash Argon2 PHC. O formato contém vários `$`:

```text
$argon2id$v=19$m=...,t=...,p=...$salt$hash
```

No Docker Compose, valores de `env_file` ainda podem passar por interpolação. Se o hash estiver no arquivo usado pelo Compose e os `$` não forem escapados, o container pode receber valor truncado/corrompido e os logs mostram erros como:

```text
The "argon2id" variable is not set. Defaulting to a blank string.
The configured Argon2 PHC in `ADMIN_TOKEN` is invalid: 'invalid Base64 encoding'
```

Correção:

1. Não use `.env` como nome do arquivo de segredos da stack; use `vaultwarden.env`.
2. Escape cada `$` do hash como `$$` no arquivo lido pelo Compose.
3. Verifique que dentro do container o valor volta a começar com `$argon2id$`.

Exemplo de escape programático:

```python
from pathlib import Path
import re, os
p = Path('vaultwarden.env')
text = p.read_text()
m = re.search(r'^ADMIN_TOKEN=(.+)$', text, re.M)
val = m.group(1).replace('$$', '$').strip().strip("'\"")
esc = val.replace('$', '$$')
p.write_text(text[:m.start(1)] + esc + text[m.end(1):])
os.chmod(p, 0o600)
```

Verificação sem vazar o segredo:

```bash
python3 - <<'PY'
import json, subprocess
j = subprocess.check_output(['docker', 'inspect', 'vaultwarden'])
val = ''
for e in json.loads(j)[0]['Config']['Env']:
    if e.startswith('ADMIN_TOKEN='):
        val = e.split('=', 1)[1]
print('container_admin_token_is_argon2=', val.startswith('$argon2id$'))
print('container_admin_token_len=', len(val))
PY
```

## Validação

```bash
docker compose ps
docker compose logs --tail 80 vaultwarden
curl -fsS http://127.0.0.1:8088/alive
curl -I http://127.0.0.1:8088/
```

Critério de pronto:

- Container `healthy`.
- `/alive` responde.
- Logs não mostram erro de `ADMIN_TOKEN` nem crash loop.
- Serviço exposto somente localmente até haver plano de HTTPS/acesso remoto.

## Backup simples

```bash
#!/usr/bin/env bash
set -euo pipefail
BASE="/home/ryan/docker/vaultwarden"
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

## Publicação privada com Tailscale Serve

Para acesso por celular/notebook sem abrir porta no roteador, prefira Tailscale Serve:

```bash
tailscale status
tailscale ip -4
tailscale serve --bg 8088
tailscale serve status
```

Erros comuns e correções:

- `Serve is not enabled on your tailnet.` → o usuário precisa ativar Serve pelo link mostrado pelo CLI no painel Tailscale.
- `Access denied: serve config denied` → rode uma vez `sudo tailscale set --operator=$USER`, ou use `sudo tailscale serve --bg 8088`.

O status esperado fica parecido com:

```text
https://<host>.<tailnet>.ts.net (tailnet only)
|-- / proxy http://127.0.0.1:8088
```

Depois atualize o `DOMAIN` para a URL HTTPS final:

```env
DOMAIN=https://<host>.<tailnet>.ts.net
```

Recrie o container e valide HTTPS:

```bash
docker compose up -d --force-recreate --no-build
curl -fsS https://<host>.<tailnet>.ts.net/alive
curl -I -sS https://<host>.<tailnet>.ts.net/
```

## Próximos passos seguros

- Para celular/rede externa, prefira Tailscale Serve ou Cloudflare Tunnel antes de expor porta pública.
- Se for usar domínio público, publicar atrás de reverse proxy com HTTPS.
- Após criar o usuário principal, recomendar desabilitar novos cadastros (`SIGNUPS_ALLOWED=false`) e convites (`INVITATIONS_ALLOWED=false`), recriar o container e verificar esses valores no ambiente do container sem imprimir segredos.
