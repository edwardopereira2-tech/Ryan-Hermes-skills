# Profile-specific skills + Obsidian project docs sync

Use this reference when Ryan asks broadly to "subir tudo para meu GitHub" during a project documentation/development session, especially when the active Hermes profile has project-specific skills and the project documentation lives in Obsidian.

## Scope pattern

For the `manutencao` profile, the useful sync scope is usually:

- active profile skills: `/home/ryan/.hermes/profiles/manutencao/skills/`
- project docs from Obsidian: `/home/ryan/Área de trabalho/Base Linux/07 - Projetos/Manutencao Oficina/`
- repo: `/home/ryan/github/hermes-infra-skills`
- destination paths:
  - `.hermes/profiles/manutencao/skills/`
  - `projects/manutencao-oficina/`

Only copy Markdown project documentation unless Ryan explicitly asks to version binary exports or generated app/code artifacts.

## Safe command pattern

```bash
REPO='/home/ryan/github/hermes-infra-skills'
PROJECT='/home/ryan/Área de trabalho/Base Linux/07 - Projetos/Manutencao Oficina'
PROFILE_SKILLS='/home/ryan/.hermes/profiles/manutencao/skills'

mkdir -p "$REPO/.hermes/profiles/manutencao" "$REPO/projects"
rsync -a --delete "$PROFILE_SKILLS/" "$REPO/.hermes/profiles/manutencao/skills/"
rsync -a --delete --include='*/' --include='*.md' --exclude='*' \
  "$PROJECT/" "$REPO/projects/manutencao-oficina/"
```

## Exclude generated/runtime Hermes state

After rsync, remove these from the repo copy and add ignore rules if missing:

```bash
rm -rf "$REPO/.hermes/profiles/manutencao/skills/.hub"
rm -rf "$REPO/.hermes/profiles/manutencao/skills/.curator_backups"
rm -f "$REPO/.hermes/profiles/manutencao/skills/.usage.json" \
      "$REPO/.hermes/profiles/manutencao/skills/.usage.json.lock" \
      "$REPO/.hermes/profiles/manutencao/skills/.curator_state" \
      "$REPO/.hermes/profiles/manutencao/skills/.bundled_manifest"
```

Recommended `.gitignore` patterns:

```gitignore
.hermes/**/skills/.hub/
.hermes/**/skills/.curator_backups/
.hermes/**/skills/.usage.json
.hermes/**/skills/.usage.json.lock
.hermes/**/skills/.curator_state
.hermes/**/skills/.bundled_manifest
```

Rationale: `.hub` can contain huge index/scan caches; curator backups can include tarballs and old cron snapshots; usage/state files are runtime metadata, not skill source.

## GitHub auth fallback

If `gh auth status` is not logged in, do not stop if GitHub SSH works. Validate with:

```bash
ssh -T git@github.com 2>&1 || true
```

A successful SSH message is sufficient for `git push` to `git@github.com:ryanmarel/hermes-infra-skills.git`.

## Validation checklist

Before commit/push:

```bash
python3 "$REPO/scripts/generate_skills_catalog.py"
git -C "$REPO" status --short
# Scan broad enough to catch real secrets, then inspect hits; examples in docs are okay.
grep -RInE '(TELEGRAM_BOT_TOKEN=|OPENAI_API_KEY=sk-|ANTHROPIC_API_KEY=sk-|GITHUB_TOKEN=gh[pousr]_|BEGIN (RSA|OPENSSH) PRIVATE KEY|BW_SESSION=)' \
  "$REPO/projects/manutencao-oficina" "$REPO/.hermes/profiles/manutencao/skills" || true
```

After push:

```bash
git -C "$REPO" status --short --branch
git -C "$REPO" rev-parse HEAD
git -C "$REPO" ls-remote origin refs/heads/main
find "$REPO/.hermes/profiles/manutencao/skills" -name 'SKILL.md' | wc -l
find "$REPO/projects/manutencao-oficina" -type f -name '*.md' | wc -l
test ! -d "$REPO/.hermes/profiles/manutencao/skills/.hub" && echo 'OK: .hub não versionado'
test ! -d "$REPO/.hermes/profiles/manutencao/skills/.curator_backups" && echo 'OK: curator_backups não versionado'
```

## Recovery if unwanted runtime files were committed

If runtime/cache files were committed and pushed, remove them immediately, add ignore rules, amend the commit, and force-push with lease if the bad commit is the just-created tip and nobody else has based work on it:

```bash
git -C "$REPO" add -A
git -C "$REPO" commit --amend --no-edit
git -C "$REPO" push --force-with-lease origin main
```

Never use blind `--force`; prefer `--force-with-lease`.
