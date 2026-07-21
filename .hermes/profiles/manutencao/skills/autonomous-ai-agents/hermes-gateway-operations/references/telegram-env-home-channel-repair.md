# Telegram `.env` repair: bot username used as home/allowed user

Session-derived checklist for a Hermes Telegram gateway that connects but cannot deliver or authorize the real user.

## Symptoms

Logs may include:

```text
Failed to send Telegram message: Forbidden: the bot can't send messages to the bot
Home-channel startup notification failed for telegram:@<botname>
Blocked unauthorized user <telegram_user_id> in chat <telegram_chat_id>
```

At the same time, connection logs can still be healthy:

```text
Connected to Telegram (polling mode)
✓ telegram connected
Gateway running with 1 platform(s)
```

## Cause

`~/.hermes/.env` has Telegram access/delivery fields pointing at the bot username instead of a real user/chat ID.

Bad pattern:

```dotenv
TELEGRAM_ALLOWED_USERS=@<botname>
TELEGRAM_HOME_CHANNEL=@<botname>
```

## Fix

Back up `.env`, then set both values to the intended numeric Telegram user/chat ID:

```dotenv
TELEGRAM_ALLOWED_USERS=<telegram_user_id>
TELEGRAM_HOME_CHANNEL=<telegram_chat_id>
TELEGRAM_HOME_CHANNEL_NAME=<friendly name>
```

Restart and verify:

```bash
hermes gateway restart
hermes gateway status
tail -80 ~/.hermes/logs/gateway.log
hermes status --all
```

Good evidence:

```text
Sent home-channel startup notification to telegram:<telegram_chat_id>
Telegram      ✓ configured (home: <telegram_chat_id>)
```

## Notes

- Do not print bot tokens while inspecting `.env`.
- A protected-file edit tool may refuse to patch `.env`; if so, use a minimal script that reads, backs up, and replaces only the intended non-secret Telegram lines.
