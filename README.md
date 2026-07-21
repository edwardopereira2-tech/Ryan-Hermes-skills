# Ryan Skills Hermes

Repositório público com skills do Hermes Agent organizadas para reutilização.

## Conteúdo

- Skills do perfil `manutencao` do Ryan.
- Catálogo em Markdown: [SKILLS-CATALOG.md](SKILLS-CATALOG.md)
- Total de skills versionadas: **218**

## Estrutura

```text
.hermes/profiles/manutencao/skills/
```

## Como usar em outra instalação Hermes

A partir da raiz deste repositório:

```bash
mkdir -p ~/.hermes/profiles/manutencao/skills
rsync -a .hermes/profiles/manutencao/skills/ ~/.hermes/profiles/manutencao/skills/
```

Depois reinicie a sessão/gateway do Hermes ou recarregue as skills conforme sua instalação.

## Segurança

Arquivos de cache, estado interno, backups do curator, `.env`, chaves e credenciais não devem ser versionados.
