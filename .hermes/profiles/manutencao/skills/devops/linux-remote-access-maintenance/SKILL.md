---
name: linux-remote-access-maintenance
description: Maintain Linux remote-access clients such as AnyDesk, including clean uninstall/reinstall workflows, service validation, and preserving user-owned files.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [linux, remote-access, anydesk, apt, systemd, troubleshooting]
    related_skills: [ssh-access-management]
---

# Linux Remote Access Maintenance

## When to use

Use this skill when the user asks to troubleshoot, remove, reinstall, or validate a Linux remote-access desktop client such as AnyDesk.

## Workflow

1. Identify installation method and current state.
   - Check OS/release.
   - Check installed package, command path, services, processes, and configured package repository.
   - For Debian/Ubuntu AnyDesk examples: `dpkg -l | grep -i anydesk`, `command -v anydesk`, `systemctl status anydesk`, and repo files under `/etc/apt/sources.list.d/`.

2. Stop services and processes safely.
   - Stop the systemd service first.
   - Avoid broad `pkill -f` inside a shell that could terminate the active command session unexpectedly.
   - If killing processes is needed, target exact PIDs after inspection.

3. Purge package and system/user config.
   - Use package-manager purge for installed packages.
   - Remove application config/log/crash residue that belongs to the app.
   - Preserve user-created content such as recordings/downloads unless the user explicitly asks to delete it.

4. Reinstall from the configured/official repository.
   - Update package lists.
   - Install the package.
   - Reload systemd if units changed.
   - Enable and start service.

5. Verify the result.
   - Confirm package status/version.
   - Confirm service is enabled and active.
   - Confirm expected processes are running.
   - Confirm fresh config files were recreated.

## AnyDesk Debian/Ubuntu pattern

Clean reinstall pattern:

```bash
sudo systemctl stop anydesk 2>/dev/null || true
sudo DEBIAN_FRONTEND=noninteractive apt-get purge -y anydesk
sudo DEBIAN_FRONTEND=noninteractive apt-get autoremove -y
sudo rm -rf /etc/anydesk /var/log/anydesk.trace /var/crash/_usr_bin_anydesk.*.crash ~/.anydesk
sudo systemctl daemon-reload
sudo apt-get update
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y anydesk
sudo systemctl daemon-reload
sudo systemctl enable --now anydesk
```

Verification pattern:

```bash
dpkg -s anydesk | sed -n '1,12p'
systemctl is-enabled anydesk
systemctl is-active anydesk
pgrep -a -i anydesk || true
```

## Pitfalls

- Do not delete user media folders such as `~/Vídeos/AnyDesk` or `~/Videos/AnyDesk` unless explicitly requested; those are likely recordings, not app config.
- A purge may leave the APT repository file in place; this is useful for reinstalling and is not itself a broken leftover.
- Package postinst/prerm scripts may print harmless messages about stopping a service that is not loaded after purge.
- If a command is interrupted after stopping the service, inspect actual package/service/process state before continuing instead of repeating the whole command blindly.

## Completion criteria

- Package installed cleanly.
- Service enabled and active.
- Main service/tray processes visible if expected for the desktop session.
- Old config was removed and fresh config recreated.
- User-owned recordings/downloads were preserved unless deletion was explicitly requested.
