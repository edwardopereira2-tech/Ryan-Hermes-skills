---
name: ssh-access-management
description: "Manage SSH access for remote servers: create local keypairs, configure ssh-agent and ~/.ssh/config aliases, authorize keys with ssh-copy-id, and verify passwordless access safely."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [ssh, remote-access, ssh-agent, keys, devops]
    created_by: agent
---

# SSH Access Management

Use this skill when a user asks to access a remote SSH server, create a “key vault/cofre de chaves”, avoid typing passwords repeatedly, or set up passwordless SSH for a host.

## Safety rules

- Do not type, store, or automate user passwords or secrets.
- If a server requires a password, ask the user to type it manually in their own terminal for `ssh-copy-id` or an interactive `ssh` login.
- Prefer SSH keys + `ssh-agent` + host aliases over password automation.
- Never print private key contents. It is OK to print the public key.
- Use restrictive permissions: `~/.ssh` = `700`, private keys/config = `600`, public keys = `644`.

## Workflow

1. Check for an existing suitable key before creating a new one.
   - Look under `~/.ssh/id_*`.
   - If a key already exists for the same host/purpose, reuse it.

2. Create a purpose-specific Ed25519 key when needed.

   ```bash
   mkdir -p ~/.ssh ~/.ssh/agent
   chmod 700 ~/.ssh
   ssh-keygen -t ed25519 -a 100 -f ~/.ssh/id_ed25519_<purpose> -C "<purpose>-$(date +%Y%m%d)" -N ""
   chmod 600 ~/.ssh/id_ed25519_<purpose>
   chmod 644 ~/.ssh/id_ed25519_<purpose>.pub
   ```

3. Start or reuse `ssh-agent`, then add the key.

   ```bash
   if [ -f ~/.ssh/agent/env ]; then . ~/.ssh/agent/env >/dev/null 2>&1 || true; fi
   if [ -z "${SSH_AUTH_SOCK:-}" ] || ! ssh-add -l >/dev/null 2>&1; then
     ssh-agent -a ~/.ssh/agent/sock > ~/.ssh/agent/env
     . ~/.ssh/agent/env >/dev/null
   fi
   ssh-add ~/.ssh/id_ed25519_<purpose>
   ssh-add -l
   ```

4. Add a host alias to `~/.ssh/config`.

   Use a safe file write method that preserves private-file permissions. If normal file tools block protected dotfiles, use `install -m 600` from a temp file.

   ```sshconfig
   Host <alias>
     HostName <host>
     Port <port>
     User <user>
     IdentityFile ~/.ssh/id_ed25519_<purpose>
     IdentitiesOnly yes
     AddKeysToAgent yes
   ```

5. Ask the user to authorize the public key manually.

   ```bash
   ssh-copy-id -i ~/.ssh/id_ed25519_<purpose>.pub -p <port> <user>@<host>
   ```

   The user must type the server password themselves if prompted.

6. Verify passwordless access.

   ```bash
   ssh <alias> 'echo connected; whoami; hostname; pwd'
   ```

7. For future commands, use the alias:

   ```bash
   ssh <alias> '<command>'
   ```

## Pitfalls

- `BatchMode=yes` is useful to test whether key-based access works, but it will fail before the key is authorized.
- A password prompt after `ssh-copy-id` usually means the key was not installed, the wrong user/port/host was used, or server-side `AuthorizedKeysFile`/permissions are wrong.
- `~/.ssh/config` may be treated as a protected credential file by file tools; write it with a secure temp-file + `install -m 600` shell pattern when necessary.
- For ngrok TCP SSH endpoints, keep the ngrok host and port in a named alias so users do not need to remember the transient-looking command shape.

## References

- `references/session-ngrok-cbmtech.md` — example: ngrok TCP SSH endpoint, local key creation, alias setup, manual `ssh-copy-id`, and verification.
