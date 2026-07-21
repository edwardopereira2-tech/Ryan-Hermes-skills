# Como colaborar

Este repositório contém skills do Hermes Agent organizadas para uso e evolução colaborativa.

## Formas de colaboração

Existem duas formas principais de outra pessoa colaborar:

1. **Fork + Pull Request** — recomendado para colaboração aberta.
2. **Colaborador direto** — recomendado apenas para pessoas de confiança, pois permite enviar alterações diretamente ao repositório.

## Opção 1 — Fork + Pull Request

Fluxo recomendado para qualquer pessoa contribuir sem precisar de permissão direta no repositório.

### 1. Fazer fork

No GitHub, a pessoa acessa:

```text
https://github.com/ryanmarel/Ryan-Hermes-skills
```

Depois clica em **Fork**.

### 2. Clonar o fork

```bash
git clone git@github.com:USUARIO/Ryan-Hermes-skills.git
cd Ryan-Hermes-skills
```

Ou via HTTPS:

```bash
git clone https://github.com/USUARIO/Ryan-Hermes-skills.git
cd Ryan-Hermes-skills
```

### 3. Adicionar o repositório original como upstream

```bash
git remote add upstream https://github.com/ryanmarel/Ryan-Hermes-skills.git
git remote -v
```

### 4. Criar uma branch para alteração

```bash
git checkout -b feat/nome-da-melhoria
```

Exemplos:

```bash
git checkout -b docs/melhora-readme
git checkout -b feat/nova-skill-zabbix
git checkout -b fix/ajuste-skill-fastapi
```

### 5. Fazer alterações e revisar

Antes de commitar:

```bash
git status
git diff
```

Verifique:

- não incluir `.env`;
- não incluir senhas, tokens, chaves ou credenciais;
- não incluir cache interno do Hermes;
- não incluir `.hub`, `.curator_backups`, `.usage.json` ou arquivos temporários;
- manter o conteúdo em Markdown claro e organizado.

### 6. Commitar

Use mensagens simples e objetivas:

```bash
git add .
git commit -m "docs: improve skill usage instructions"
```

Tipos recomendados:

```text
docs: documentação
feat: nova skill ou nova melhoria
fix: correção
chore: manutenção/organização
refactor: reorganização sem mudar objetivo
```

### 7. Enviar a branch para o fork

```bash
git push -u origin feat/nome-da-melhoria
```

### 8. Abrir Pull Request

No GitHub, abrir PR do fork para:

```text
ryanmarel/Ryan-Hermes-skills → main
```

Descrição recomendada do PR:

```markdown
## O que mudou
- ...

## Por que mudou
- ...

## Como validar
- ...

## Checklist
- [ ] Não inclui segredos
- [ ] Não inclui cache/estado interno do Hermes
- [ ] Markdown revisado
- [ ] Skill tem objetivo claro
```

## Opção 2 — Colaborador direto

Use somente para pessoas de confiança.

Quem for colaborador direto poderá clonar o repositório e enviar branches diretamente para o repositório original.

### Fluxo para colaborador direto

```bash
git clone git@github.com:ryanmarel/Ryan-Hermes-skills.git
cd Ryan-Hermes-skills
git checkout -b feat/minha-alteracao
# editar arquivos
git add .
git commit -m "feat: add minha alteracao"
git push -u origin feat/minha-alteracao
```

Depois abrir Pull Request para `main`.

Mesmo colaborador direto deve evitar commit direto na `main`.

## Sincronizar com o repositório principal

Antes de começar uma alteração nova:

```bash
git checkout main
git pull origin main
```

Se estiver usando fork:

```bash
git checkout main
git fetch upstream
git merge upstream/main
git push origin main
```

## Regras de segurança

Nunca versionar:

```text
.env
*.env
*.key
*.pem
*.crt
*.p12
*.pfx
*.gpg
.hermes/**/skills/.hub/
.hermes/**/skills/.curator_backups/
.hermes/**/skills/.usage.json
.hermes/**/skills/.usage.json.lock
.hermes/**/skills/.curator_state
.hermes/**/skills/.bundled_manifest
```

Antes de enviar alterações, rode uma busca simples:

```bash
grep -RInE 'TOKEN|PASSWORD|SECRET|API_KEY|BEGIN RSA|BEGIN OPENSSH|BW_SESSION|senha|password' . --exclude-dir=.git || true
```

Se aparecer segredo real, remova antes do commit.

## Estrutura principal

```text
.hermes/profiles/manutencao/skills/
README.md
SKILLS-CATALOG.md
scripts/generate_skills_catalog.py
```

## Atualizar catálogo

Depois de adicionar ou remover skills:

```bash
python3 scripts/generate_skills_catalog.py
git add SKILLS-CATALOG.md README.md
git commit -m "docs: update skills catalog"
```

## Padrão recomendado para nova skill

Cada skill deve ter um `SKILL.md` com frontmatter básico:

```markdown
---
name: nome-da-skill
description: Explique quando usar esta skill.
---

# Nome da Skill

## Quando usar

## Passos

## Validação

## Cuidados
```

## Fluxo ideal de PR

```text
Criar branch → Alterar → Revisar diff → Testar/validar → Commit → Push → Pull Request → Revisão → Merge
```
