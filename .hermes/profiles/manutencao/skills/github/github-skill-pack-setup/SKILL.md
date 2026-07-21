---
name: github-skill-pack-setup
description: Use when a user wants Hermes connected to GitHub for repo operations and wants to discover, clone, or install Hermes-compatible skill packs from GitHub repositories. Covers SSH + gh authentication, no-sudo gh install, repo inspection, local skill-pack import, and validation.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [github, skills, setup, authentication, ssh, gh-cli, skill-packs]
    related_skills: [github-auth, github-repo-management, hermes-agent-skill-authoring]
---

# GitHub + Hermes Skill Pack Setup

## Overview

Use this skill when a user wants Hermes to work with GitHub repositories and install reusable skills published in GitHub repos. The reliable default is:

- **SSH** for Git operations: clone, pull, push, branches, commits.
- **GitHub CLI (`gh`)** for GitHub API operations: repo metadata, issues, PRs, releases, repo lists, and authenticated downloads.
- **Category-level local skill import** for repos that expose a `.hermes/skills/<category>/<skill>/SKILL.md` tree.

The goal is a working setup, not just instructions. Verify every stage with real commands before reporting success.

## When to Use

Use for:

- Connecting a fresh Hermes environment to the user's GitHub account.
- Enabling Hermes to clone/edit/push GitHub repositories.
- Reading repository information, issues, PRs, Actions runs, and releases via `gh`.
- Inspecting another user's public GitHub repositories for Hermes skills.
- Installing a whole pack of local Hermes skills from a GitHub repo.

Do not use for:

- Reviewing code changes inside a specific PR; use a code review skill.
- Publishing a new skill to the public registry; use the Hermes skill authoring/publishing workflow.
- Storing user tokens in memory or chat. Never ask the user to paste GitHub tokens into the conversation.

## Recommended Setup Pattern

### 1. Detect the current GitHub state

Run:

```bash
git --version
gh --version 2>/dev/null || echo "gh not installed"
gh auth status 2>/dev/null || echo "gh not authenticated"
git config --global credential.helper 2>/dev/null || echo "no git credential helper"
git config --global user.name 2>/dev/null || true
git config --global user.email 2>/dev/null || true
```

Completion criterion: you know whether Git, `gh`, existing auth, and Git identity are already configured.

### 2. Prefer SSH + gh for Hermes

Explain the choice briefly:

- SSH avoids handling GitHub passwords/tokens for normal Git operations.
- `gh` gives Hermes authenticated API access for repo metadata, issues, PRs, releases, and searches.
- Together they support both code work and GitHub information retrieval.

Completion criterion: user understands why SSH + `gh` is the recommended path.

### 3. Install `gh` without sudo when needed

If `gh` is missing and sudo is unavailable, install the official GitHub CLI tarball into the user's home directory:

```bash
mkdir -p ~/.local/bin ~/.local/opt
latest=$(python3 - <<'PY'
import json, urllib.request
with urllib.request.urlopen('https://api.github.com/repos/cli/cli/releases/latest', timeout=20) as r:
    print(json.load(r)['tag_name'].lstrip('v'))
PY
)
cd /tmp
file="gh_${latest}_linux_amd64.tar.gz"
python3 - <<PY
import urllib.request
url='https://github.com/cli/cli/releases/download/v${latest}/gh_${latest}_linux_amd64.tar.gz'
urllib.request.urlretrieve(url, f'/tmp/{file}')
PY
rm -rf "$HOME/.local/opt/gh" "/tmp/gh_${latest}_linux_amd64"
tar -xzf "/tmp/$file" -C /tmp
mv "/tmp/gh_${latest}_linux_amd64" "$HOME/.local/opt/gh"
ln -sf "$HOME/.local/opt/gh/bin/gh" "$HOME/.local/bin/gh"
export PATH="$HOME/.local/bin:$PATH"
gh --version
```

If future shells need the path:

```bash
printf '\n# User-local binaries\nexport PATH="$HOME/.local/bin:$PATH"\n' >> ~/.bashrc
```

Completion criterion: `gh --version` works from the active shell.

### 4. Create or reuse an SSH key

Check first:

```bash
mkdir -p ~/.ssh && chmod 700 ~/.ssh
ls -la ~/.ssh/*.pub 2>/dev/null || true
```

If no suitable key exists:

```bash
ssh-keygen -t ed25519 -C "hermes-agent@$(hostname)" -f ~/.ssh/id_ed25519 -N ""
cat ~/.ssh/id_ed25519.pub
```

Tell the user to add only the **public** key at:

```text
https://github.com/settings/keys
```

Use a title such as `Hermes Agent <hostname>`.

Completion criterion: the public key is added to GitHub by the user.

### 5. Verify SSH and configure GitHub URL rewriting

```bash
ssh -o StrictHostKeyChecking=accept-new -T git@github.com 2>&1 || true
git config --global url."git@github.com:".insteadOf "https://github.com/"
git config --global --get-regexp '^url\.'
```

Expected SSH success contains:

```text
You've successfully authenticated, but GitHub does not provide shell access.
```

Completion criterion: SSH auth succeeds and HTTPS GitHub clone URLs are rewritten to SSH.

### 6. Authenticate GitHub CLI

```bash
export PATH="$HOME/.local/bin:$PATH"
gh auth login --hostname github.com --git-protocol ssh --web
```

If `gh` asks to upload the SSH key but the user already added it manually, choose **Skip**. Then have the user complete the browser/device-code flow.

Verify:

```bash
gh auth status
gh api user --jq '{login: .login, id: .id, name: .name}'
```

Completion criterion: `gh auth status` shows the active account and Git operations protocol is SSH.

### 7. Configure Git commit identity if missing

Check:

```bash
git config --global user.name || true
git config --global user.email || true
```

If empty, ask for the name and email the user wants on commits. Do not guess an email.

Completion criterion: commits will have the user's intended identity.

## Discovering Skill Packs in GitHub Repos

When a user shares a GitHub profile or repo and asks about skills:

1. List repositories with `gh repo list <owner> --limit 100 --json ...`.
2. Prioritize repos whose names/descriptions mention `hermes`, `skills`, `agent`, or the domain the user asked about.
3. Inspect repo contents for these layouts:
   - `.hermes/skills/<category>/<skill>/SKILL.md` — most compatible with Hermes.
   - `skills/<skill>/SKILL.md` — likely compatible after category placement.
   - Claude/Codex skill layouts — inspect before copying; they may need adaptation.
4. List candidate skills and ask before installing a large pack unless the user clearly selected an option.

Completion criterion: you know the source repo, exact skill directory layout, and install scope.

## Installing a Local Hermes Skill Pack from GitHub

Use this when the repo already contains a Hermes-compatible tree.

```bash
export PATH="$HOME/.local/bin:$PATH"
mkdir -p "$HOME/github"
if [ -d "$HOME/github/<repo>/.git" ]; then
  cd "$HOME/github/<repo>" && git pull --ff-only
else
  gh repo clone <owner>/<repo> "$HOME/github/<repo>"
fi
```

For source layout `.hermes/skills/<category>`:

```bash
src="$HOME/github/<repo>/.hermes/skills/<category>"
dst="$HOME/.hermes/skills/<category>"
ts=$(date +%Y%m%d_%H%M%S)
if [ -e "$dst" ]; then
  mv "$dst" "$HOME/.hermes/skills/<category>.bak.$ts"
fi
mkdir -p "$HOME/.hermes/skills"
cp -a "$src" "$dst"
```

Validate every skill before declaring success:

```bash
python3 - <<'PY'
from pathlib import Path
import re, sys, yaml
root=Path.home()/'.hermes/skills/<category>'
errors=[]; count=0
for p in sorted(root.glob('*/SKILL.md')):
    count += 1
    content=p.read_text(encoding='utf-8')
    rel=p.relative_to(root)
    if not content.startswith('---'):
        errors.append(f'{rel}: missing opening frontmatter')
        continue
    m=re.search(r'\n---\s*\n', content[3:])
    if not m:
        errors.append(f'{rel}: missing closing frontmatter')
        continue
    fm=yaml.safe_load(content[3:m.start()+3])
    if not isinstance(fm, dict):
        errors.append(f'{rel}: frontmatter is not a mapping')
        continue
    for key in ('name','description'):
        if not fm.get(key):
            errors.append(f'{rel}: missing {key}')
    if len(str(fm.get('description',''))) > 1024:
        errors.append(f'{rel}: description too long')
    if len(content) > 100000:
        errors.append(f'{rel}: skill file too large')
print(f'validated {count} skills')
if errors:
    print('\n'.join(errors)); sys.exit(1)
print('OK')
PY
```

Then verify runtime visibility:

```bash
hermes skills list | grep '<category>' || true
```

If the current chat cannot see a newly installed skill, tell the user to run `/reload-skills`, `/reset`, or start a fresh session depending on surface.

Completion criterion: the pack is copied, validated, visible to Hermes, and one representative skill can be loaded.

## Common Pitfalls

1. **Stopping when `sudo apt install gh` fails.** Use the official user-local tarball install when sudo is unavailable.
2. **Asking the user to paste secrets.** Prefer SSH keys and browser/device-code login. Never request GitHub tokens in chat.
3. **Uploading a duplicate SSH key via `gh`.** If the user already added the public key manually, choose **Skip** in the `gh auth login` prompt.
4. **Declaring setup done after generating a key.** Always verify with `ssh -T git@github.com` and `gh auth status`.
5. **Flattening skill directories.** Preserve category-level structure so related skills remain grouped.
6. **Overwriting existing local skills without backup.** Move the destination to a timestamped `.bak.<timestamp>` path first.
7. **Skipping SKILL.md validation.** A copied pack can exist on disk but fail to load if frontmatter is invalid.
8. **Forgetting the running-session cache.** A freshly copied skill may require `/reload-skills`, `/reset`, or a new session before automatic loading works.

## Verification Checklist

- [ ] Git is installed.
- [ ] `gh` is installed and on PATH.
- [ ] SSH to GitHub authenticates successfully.
- [ ] `gh auth status` shows the intended GitHub account.
- [ ] GitHub Git protocol is SSH.
- [ ] Git URL rewriting is configured if desired.
- [ ] Git commit identity is configured or the user was asked for it.
- [ ] Source skill repo is cloned under a stable local path.
- [ ] Existing local category was backed up before replacement.
- [ ] Every copied `SKILL.md` passed validation.
- [ ] `hermes skills list` or `skill_view` confirms representative skills are available.

## References

- `references/forumtelecom-import-example.md` — concrete example of importing a category-level skill pack from `clfigueiredo/hermes-infra-skills`.
- `references/local-skill-sync-to-github.md` — workflow for syncing upstream GitHub skill updates into Ryan's live `~/.hermes/skills`, copying local skills back into the repo, scanning for secrets, and pushing to `ryanmarel/hermes-infra-skills`.
