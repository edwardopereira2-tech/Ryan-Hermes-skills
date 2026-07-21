---
name: hermes-gateway-operations
description: Operate and troubleshoot Hermes Agent gateway services for messaging platforms such as Telegram, including systemd install, manual-process conflicts, and verification.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [hermes, gateway, telegram, systemd, messaging, troubleshooting]
    related_skills: [hermes-agent]
created_by: agent
---

# Hermes Gateway Operations

Use this skill when the user asks whether a Hermes messaging bot is working, wants `hermes gateway install/start/restart/status`, or needs troubleshooting for Telegram/other gateway adapters.

This skill complements the protected `hermes-agent` skill. Load `hermes-agent` first for authoritative command reference, then use this skill for operational sequencing and pitfalls learned in real gateway sessions.

## Fast health check

1. Check gateway runtime state:
   ```bash
   hermes gateway status
   ```
2. Check overall Hermes status and configured messaging platforms:
   ```bash
   hermes status --all
   ```
3. Inspect gateway logs for platform connection evidence:
   ```bash
   tail -120 ~/.hermes/logs/gateway.log
   journalctl --user -u hermes-gateway -n 120 --no-pager
   ```
4. For Telegram, treat these log lines as a successful connection:
   - `Connected to Telegram (polling mode)`
   - `✓ telegram connected`
   - `Gateway running with 1 platform(s)`

## Telegram bot reachability probe

If a Telegram token is configured, a safe API probe is `getMe`. Do not print the token. Read it from `~/.hermes/.env`, call `https://api.telegram.org/bot<TOKEN>/getMe`, and report only non-secret fields such as `username`, `id`, and capability booleans.

A successful `getMe` proves the token is valid and Telegram API is reachable. It does not prove the gateway is running; still verify gateway status/logs.

## Starting temporarily vs installing permanently

For a quick check, `hermes gateway run` can be started in a tracked background process. But if the user asks to make the bot persistent, install and run it as a service:

```bash
hermes gateway install
hermes gateway status
```

The installer normally:
- creates/enables the user systemd unit;
- starts the service;
- enables linger so it survives logout/SSH disconnect.

## Pitfall: manual gateway process blocks the systemd service

If you previously started `hermes gateway run` manually, installing the service may fail or restart-loop with:

```text
Gateway already running (PID ...)
Use 'hermes gateway restart' to replace it,
or 'hermes gateway stop' to kill it first.
```

Fix sequence:

1. Stop the manual process if it was started by Hermes tools:
   - use `process.kill` on the tracked background session, or
   - run `hermes gateway stop` if appropriate.
2. Restart the service:
   ```bash
   hermes gateway restart
   ```
3. Verify:
   ```bash
   hermes gateway status
   journalctl --user -u hermes-gateway -n 80 --no-pager
   tail -80 ~/.hermes/logs/gateway.log
   ```

Do not stop at "service installed" if status shows `activating (auto-restart)` or logs show `Gateway already running`; resolve the process conflict and verify the final state.

## Pitfall: Telegram home channel configured as the bot itself

If logs show:

```text
Forbidden: the bot can't send messages to the bot
Home-channel startup notification failed for telegram:@<botname>
```

The gateway can still be healthy. This usually means the configured home channel points to the bot username, and Telegram bots cannot message bots. Distinguish this from connection failure:

- Healthy despite warning: logs also show `Connected to Telegram`, `✓ telegram connected`, and `Gateway running with 1 platform(s)`.
- Actionable next step: configure the home channel to a real user/chat, or authorize/pair the intended user/chat.

Repair pattern:

1. Identify the intended Telegram user/chat ID from logs such as `Blocked unauthorized user <id> in chat <id>` or from Telegram pairing/channel discovery.
2. Back up `~/.hermes/.env` before editing.
3. Replace bot usernames in Telegram access variables with the numeric user/chat ID:
   ```dotenv
   TELEGRAM_ALLOWED_USERS=<telegram_user_id>
   TELEGRAM_HOME_CHANNEL=<telegram_chat_id>
   TELEGRAM_HOME_CHANNEL_NAME=<friendly name>
   ```
4. Restart and verify:
   ```bash
   hermes gateway restart
   hermes gateway status
   tail -80 ~/.hermes/logs/gateway.log
   hermes status --all
   ```
5. Treat `Sent home-channel startup notification to telegram:<id>` plus `Telegram ✓ configured (home: <id>)` as strong verification that delivery is fixed.

Do not leave `TELEGRAM_ALLOWED_USERS` set to the bot username; that can make the real user appear as `Blocked unauthorized user <id> in chat <id>` even though the adapter is connected.

## Pitfall: unauthorized Telegram user

A log like:

```text
Blocked unauthorized user <id> in chat <id>
```

means the bot is receiving Telegram messages and the gateway is working, but the sender is not authorized. Treat this as an authorization/pairing issue, not a connectivity issue.

Useful next checks:

```bash
hermes pairing list
# then approve the intended request/user using the appropriate pairing approve command
```

## Multi-profile Telegram bots

When creating a second Hermes profile for a separate Telegram bot, do not leave the cloned profile using the original bot token. Two profiles polling the same Telegram bot token cause `getUpdates` conflicts and confusing cross-profile routing.

Safe sequence:

1. Create/clone the profile (`hermes profile create <name> --clone`) only to reuse model/provider config.
2. Immediately blank `TELEGRAM_BOT_TOKEN` in the new profile's `.env` until the new BotFather token is ready.
3. Keep `TELEGRAM_ALLOWED_USERS` and `TELEGRAM_HOME_CHANNEL` as the real numeric user/chat ID, not the bot username.
4. Validate the new token with Telegram `getMe` before starting a gateway. A token with extra text or multiple `:` characters can produce `HTTP 404 Not Found`.
5. Use a distinct systemd unit for concurrent profile gateways (for example `hermes-gateway-financeiro.service`) rather than overwriting the default `hermes-gateway.service`.
6. Start only after token validation and verify both services/logs for polling conflicts.

See `references/multi-profile-telegram-bots.md` for the full checklist and token-validation pattern.

## Reporting to the user

Be direct and separate these states clearly:

- "Gateway stopped" means the bot will not respond.
- "Telegram connected" means the platform adapter is online.
- "Unauthorized user blocked" means the bot received the message but refused it by policy.
- "Service installed and active" means it should persist beyond the current shell/session.

Avoid over-explaining systemd unless the user asks. Provide the exact command run, the final status, and any remaining warning with its practical impact.

## References

- `references/telegram-systemd-install-conflict.md` — session-derived transcript pattern for installing the gateway after a manual Telegram gateway run was already active.
- `references/telegram-env-home-channel-repair.md` — checklist for fixing Telegram `.env` values when the bot username was used as `TELEGRAM_ALLOWED_USERS` / `TELEGRAM_HOME_CHANNEL`.
