# Vaultwarden + Bitwarden CLI (`bw`) + SSH Workflow

Use this reference when Ryan asks Hermes to access an infrastructure host using credentials stored in his self-hosted Vaultwarden.

## Safe sequence

1. Confirm `bw` points at the Vaultwarden URL and is unlocked:
   ```bash
   export PATH="$HOME/.local/bin:$PATH"
   export BW_SESSION="$(cat /home/ryan/docker/vaultwarden/.bw_session)"
   bw status --raw
   ```
   Completion criterion: status is `unlocked`.

2. Sync before every operational use. Ryan may update the password in the web vault after a failed login:
   ```bash
   bw sync >/dev/null
   ```

3. Read the item without printing the password. Only print safe fields: item name, username, URI/IP, and whether a password exists.

4. Check reachability before login attempts:
   ```bash
   ping -c 2 -W 2 <host>
   timeout 5 bash -lc '</dev/tcp/<host>/22' && echo open || echo closed
   ```

5. For password SSH from `bw`, use a PTY-based script (Python `pty`/`select`) to answer the password prompt. Redact the password defensively from all captured output before printing. Prefer running only safe identification commands first:
   ```bash
   whoami
   hostname
   . /etc/os-release && echo "$PRETTY_NAME"
   uname -srmo
   uptime -p
   ```

6. If SSH fails with `Permission denied (publickey,password)`, do not assume the host is down. Report the distinction:
   - ping reachable / SSH port open
   - credentials found / password exists
   - login denied
   Then ask Ryan to correct the item or update the password in Vaultwarden.

7. If Ryan says to retry, sync the vault again before retrying. A changed password length/revision date is a useful signal that the credential was updated.

8. When using a PTY-driven SSH script, keep reading/draining the PTY briefly after `waitpid` reports process exit. Otherwise, output produced after password entry can be lost and you may falsely think the command returned no data. Redact password prompt lines with a narrow regex; avoid greedy line deletion that can remove the useful output following the prompt.

## Security rules

- Never print the password, master password, `BW_SESSION`, admin tokens, or hashes.
- Never ask Ryan to paste the password into Telegram.
- If a local session file is needed, instruct Ryan to create it locally with mode `600`:
  ```bash
  bw unlock --raw > /home/ryan/docker/vaultwarden/.bw_session
  chmod 600 /home/ryan/docker/vaultwarden/.bw_session
  ```
- In final reports, show `has_password=True` or `senha preservada`, not the secret value.

## Reporting pattern

When successful, report only:

| Field | Example |
|---|---|
| Host | `10.148.8.27` |
| User | `cbmtech` |
| SSH login | success/failure |
| OS | `Ubuntu ...` |
| Hostname | from remote command |
| Kernel | from `uname` |
| Uptime | from `uptime -p` |

Translate first-use English terms for Ryan, e.g. **English:** *uptime* / **Português:** tempo ligado sem reiniciar.
