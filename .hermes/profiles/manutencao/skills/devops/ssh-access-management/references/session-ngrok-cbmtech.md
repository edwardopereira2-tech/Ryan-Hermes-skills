# Session example: ngrok TCP SSH + key alias

This reference records the reusable pattern from a session where the user wanted Hermes to access an SSH server exposed through ngrok TCP.

## Server shape

- User/host/port form: `<user>@0.tcp.sa.ngrok.io -p <port>`
- Direct key test before authorization may return: `Permission denied (publickey,password)`.
- Do not automate the password. Set up a key and have the user authorize it manually.

## Local setup pattern

1. Create a purpose-specific key, e.g.:

   ```bash
   ssh-keygen -t ed25519 -a 100 -f ~/.ssh/id_ed25519_<name> -C "<name>-$(date +%Y%m%d)" -N ""
   ```

2. Start/reuse a stable agent and add the key:

   ```bash
   mkdir -p ~/.ssh/agent
   if [ -f ~/.ssh/agent/env ]; then . ~/.ssh/agent/env >/dev/null 2>&1 || true; fi
   if [ -z "${SSH_AUTH_SOCK:-}" ] || ! ssh-add -l >/dev/null 2>&1; then
     ssh-agent -a ~/.ssh/agent/sock > ~/.ssh/agent/env
     . ~/.ssh/agent/env >/dev/null
   fi
   ssh-add ~/.ssh/id_ed25519_<name>
   ```

3. Add an alias in `~/.ssh/config`:

   ```sshconfig
   Host <alias>
     HostName 0.tcp.sa.ngrok.io
     Port <port>
     User <user>
     IdentityFile ~/.ssh/id_ed25519_<name>
     IdentitiesOnly yes
     AddKeysToAgent yes
   ```

   If file tools refuse to write `~/.ssh/config`, create a temp file and install it securely:

   ```bash
   umask 077
   tmp=$(mktemp)
   # write config content to "$tmp"
   install -m 600 "$tmp" ~/.ssh/config
   rm -f "$tmp"
   ```

4. Give the user the public key or `ssh-copy-id` command. The user enters the password manually:

   ```bash
   ssh-copy-id -i ~/.ssh/id_ed25519_<name>.pub -p <port> <user>@0.tcp.sa.ngrok.io
   ```

5. Verify after authorization:

   ```bash
   ssh <alias> 'echo connected; whoami; hostname; pwd'
   ```

## Expected success signal

A successful verification prints something like:

```text
connected
<user>
<hostname>
/home/<user>
```
