---
name: hermes-skill-library-sync
description: "Sync Hermes local skill libraries with a GitHub repository: inspect installed skills, pull upstream updates, copy local skills into a versioned repo, scan for secrets, generate a catalog, commit, push, and verify."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [hermes, skills, github, backup, sync, catalog]
    related_skills: [github-repo-management, github-pr-workflow, hermes-agent-skill-authoring]
---

# Hermes Skill Library Sync

## Purpose

Use this skill to safely synchronize Ryan's local Hermes skills with a GitHub repository.

Expected outcome:

- upstream skill-pack updates are pulled first;
- local `~/.hermes/skills` content is backed up;
- GitHub-updated skills are copied into the local Hermes library;
- local skills are copied back into the versioned repo;
- non-skill state/cache files are excluded;
- secrets are scanned before commit;
- a catalog is regenerated;
- changes are committed and pushed;
- final reply is short: repo URL, counts, commit, status.

## When to Use

Use when the user says:

- "veja se tem atualizações das skills do GitHub";
- "envie para meu Git o que tem na minha máquina";
- "atualize minhas skills";
- "faça backup das skills no GitHub";
- "sincronize skill pack";
- "suba tudo para o meu GitHub" after a Hermes profile/project documentation session.

When the request includes both active-profile skills and Obsidian project docs, follow `references/profile-project-docs-sync.md`.

## Safe Workflow

### 1. Inspect first

```bash
gh auth status
git -C ~/github/hermes-infra-skills remote -v
git -C ~/github/hermes-infra-skills status --short --branch
find ~/.hermes/skills -name SKILL.md | wc -l
```

If a repo does not exist, locate or create the intended repo before copying files.

### 2. Pull upstream before local sync

```bash
cd ~/github/hermes-infra-skills
git fetch --all --prune
git pull --ff-only upstream main || git pull --ff-only origin main
```

For Ryan's own backup repo, prefer:

```text
origin   git@github.com:ryanmarel/hermes-infra-skills.git
upstream git@github.com:clfigueiredo/hermes-infra-skills.git
```

### 3. Backup before overwriting

```bash
mkdir -p ~/backups
tar --warning=no-file-changed --ignore-failed-read -czf \
  ~/backups/hermes-infra-skills-before-sync-$(date +%Y%m%d_%H%M%S).tar.gz \
  .hermes/skills README.md SKILLS-CATALOG.md docs 2>/dev/null || true
```

### 4. Two-way sync pattern

Import GitHub updates into local Hermes:

```bash
rsync -a ~/github/hermes-infra-skills/.hermes/skills/ ~/.hermes/skills/
```

Copy local Hermes skills into the repo:

```bash
rsync -a ~/.hermes/skills/ ~/github/hermes-infra-skills/.hermes/skills/
```

### 5. Remove non-skill state before commit

```bash
cd ~/github/hermes-infra-skills
rm -rf \
  .hermes/skills/.bundled_manifest \
  .hermes/skills/.curator_backups \
  .hermes/skills/.curator_state \
  .hermes/skills/.hub \
  .hermes/skills/.usage.json \
  .hermes/skills/.usage.json.lock
```

### 6. Secret scan before commit

```bash
rg -n -i \
  'TELEGRAM_BOT_TOKEN|OPENAI_API_KEY|ANTHROPIC_API_KEY|BEGIN (RSA|OPENSSH) PRIVATE KEY|BW_SESSION|GITHUB_TOKEN|password\s*=|senha\s*=|api[_-]?key\s*=|secret\s*=' \
  ~/github/hermes-infra-skills || true
```

If anything real appears, redact or remove it before commit.

### 7. Regenerate catalog

Use a deterministic `scripts/generate_skills_catalog.py` that scans `.hermes/skills/**/SKILL.md`, reads frontmatter `name`/`description`, updates `SKILLS-CATALOG.md`, and updates README summary.

```bash
python3 scripts/generate_skills_catalog.py
```

### 8. Commit and push

```bash
git config user.name 'Ryan'
git config user.email 'ryanmarel@users.noreply.github.com'
git add .hermes/skills README.md SKILLS-CATALOG.md scripts/generate_skills_catalog.py
git commit -m "chore: sync local Hermes skills catalog"
git push -u origin main
```

### 9. Verify

```bash
git status --short --branch
git log --oneline -1
gh repo view ryanmarel/hermes-infra-skills --json nameWithOwner,url,isPrivate,defaultBranchRef
find .hermes/skills -name SKILL.md | wc -l
find ~/.hermes/skills -name SKILL.md | wc -l
```

## Final Response Shape

```text
Feito.
- Repo: <url>
- Skills no repo/local: <N>/<N>
- Commit: <sha> <message>
- Status: limpo
```

## Pitfalls

- Do not commit `.usage.json`, curator state, hub cache, or runtime files.
- Do not push to someone else's repo as `origin` unless Ryan explicitly asked. Keep the original source as `upstream`.
- Do not paste tokens from `gh auth status`; GitHub masks them, but still avoid unnecessary output.
- Do not commit before pulling upstream updates.
- Do not treat bundled/hub skills as editable during curation unless the user explicitly asked to version the local copies.
- If `gh` is not logged in but SSH to GitHub succeeds, push with `git` over SSH instead of blocking on `gh auth login`.
- When syncing profile-specific skills, exclude `.hub`, `.curator_backups`, `.usage.json`, `.curator_state`, and `.bundled_manifest`; these are generated/runtime state, not useful source.
- For Obsidian project docs, sync Markdown notes into a project folder such as `projects/manutencao-oficina/` and avoid binary/generated artifacts unless Ryan explicitly asks.
