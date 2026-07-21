# Sync local Hermes skills to Ryan's GitHub

Use when Ryan asks to check GitHub skill updates, update local skills, and push the skills currently on the machine to his GitHub.

## Repositories

- Upstream source: `git@github.com:clfigueiredo/hermes-infra-skills.git`
- Ryan backup repo: `git@github.com:ryanmarel/hermes-infra-skills.git`
- Local working tree: `/home/ryan/github/hermes-infra-skills`
- Live Hermes skills: `/home/ryan/.hermes/skills`

## Safe sequence

1. Fetch/pull upstream before copying local changes.
2. Backup the repo's `.hermes/skills` directory.
3. Sync repo skills into `~/.hermes/skills` so upstream additions are installed locally.
4. Sync `~/.hermes/skills` back into the repo so Ryan's local skills are versioned.
5. Remove Hermes curator/cache files before committing.
6. Scan for secrets before commit.
7. Commit and push to Ryan's repo as `origin`; keep original source as `upstream`.
8. Verify counts and clean status.

## Commands

```bash
set -euo pipefail
REPO=/home/ryan/github/hermes-infra-skills
cd "$REPO"

git fetch --all --prune
if git remote get-url upstream >/dev/null 2>&1; then
  git pull --ff-only upstream main
else
  git pull --ff-only origin main
fi

mkdir -p /home/ryan/backups
tar --warning=no-file-changed --ignore-failed-read \
  -czf /home/ryan/backups/hermes-infra-skills-before-sync-$(date +%Y%m%d_%H%M%S).tar.gz \
  .hermes/skills README.md SKILLS-CATALOG.md docs 2>/dev/null || true

rsync -a "$REPO/.hermes/skills/" "$HOME/.hermes/skills/"
rsync -a "$HOME/.hermes/skills/" "$REPO/.hermes/skills/"

rm -rf \
  .hermes/skills/.bundled_manifest \
  .hermes/skills/.curator_backups \
  .hermes/skills/.curator_state \
  .hermes/skills/.hub \
  .hermes/skills/.usage.json \
  .hermes/skills/.usage.json.lock
```

## Secret scan

```bash
grep -RInE '(TELEGRAM_BOT_TOKEN|OPENAI_API_KEY|ANTHROPIC_API_KEY|BEGIN (RSA|OPENSSH) PRIVATE KEY|BW_SESSION|GITHUB_TOKEN|password\s*=|senha\s*=|api[_-]?key\s*=|secret\s*=)' \
  .hermes/skills README.md SKILLS-CATALOG.md scripts docs || true
```

If real credentials appear, stop and redact before `git add`.

## Personal repo setup

```bash
if ! gh repo view ryanmarel/hermes-infra-skills >/dev/null 2>&1; then
  gh repo create ryanmarel/hermes-infra-skills \
    --private \
    --description "Backup versionado das skills locais do Hermes Agent"
fi

current_origin=$(git remote get-url origin || true)
if echo "$current_origin" | grep -q 'clfigueiredo/hermes-infra-skills'; then
  git remote rename origin upstream
fi

git remote add origin git@github.com:ryanmarel/hermes-infra-skills.git 2>/dev/null || \
  git remote set-url origin git@github.com:ryanmarel/hermes-infra-skills.git
```

## Commit and verify

```bash
git add .hermes/skills README.md SKILLS-CATALOG.md scripts/generate_skills_catalog.py
git commit -m "chore: sync local Hermes skills catalog"
git push -u origin main

git status --short --branch
find .hermes/skills -name SKILL.md | wc -l
find ~/.hermes/skills -name SKILL.md | wc -l
gh repo view ryanmarel/hermes-infra-skills --json nameWithOwner,url,isPrivate,defaultBranchRef
```

## Report shape

Keep the final report short:

```text
Feito.
Repo: <url>
Commit: <sha> <message>
Skills: repo=<n>, local=<n>
Status: limpo
```
