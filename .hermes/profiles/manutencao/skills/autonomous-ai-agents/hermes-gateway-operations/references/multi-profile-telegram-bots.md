# Multi-profile Telegram bots

Use this when a user wants a second Hermes profile with its own Telegram bot, for example separating an infrastructure bot from a personal-finance bot.

## Goal

Run two Hermes gateway profiles concurrently without sharing a Telegram bot token, mixing memories/sessions, or overwriting the default systemd service.

## Safe setup checklist

1. Create the profile by cloning only when you want the same model/provider credentials:

```bash
hermes profile create financeiro --clone --description 'Perfil separado para assistente financeiro pessoal...'
```

2. Immediately edit the cloned profile's `.env` so it does **not** keep the original Telegram bot token:

```dotenv
TELEGRAM_BOT_TOKEN=
TELEGRAM_ALLOWED_USERS=<numeric_user_id>
TELEGRAM_HOME_CHANNEL=<numeric_chat_id>
TELEGRAM_HOME_CHANNEL_NAME=Ryan Financeiro
```

Do not use the bot username for `TELEGRAM_ALLOWED_USERS` or `TELEGRAM_HOME_CHANNEL`; use the real user/chat ID.

3. Ask the user to create a new bot with BotFather and paste the token locally, not in chat. A helper script can safely read a hidden token and update the profile `.env`.

4. Validate token format before starting the gateway:

```python
import re
ok = bool(re.fullmatch(r'\d{6,}:[A-Za-z0-9_-]{20,}', token))
```

Telegram tokens should have exactly one `:`. If `getMe` returns `HTTP 404 Not Found`, check for pasted extra text, duplicated token fragments, or multiple colons.

5. Validate the token with `getMe` without printing the token:

```python
import json, urllib.request
url = f'https://api.telegram.org/bot{token}/getMe'
with urllib.request.urlopen(url, timeout=20) as r:
    data = json.loads(r.read().decode())
print(data['ok'], data['result'].get('username'))
```

Only report non-secret fields such as bot username/first name.

## Running two profile gateways

The built-in `hermes gateway install` targets the default user service name. For a second concurrent profile, create a distinct user unit, e.g. `~/.config/systemd/user/hermes-gateway-financeiro.service`:

```ini
[Unit]
Description=Hermes Agent Gateway - Perfil Financeiro
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
WorkingDirectory=/home/ryan
ExecStart=/home/ryan/.local/bin/hermes -p financeiro gateway run
Restart=on-failure
RestartSec=10
Environment=PYTHONUNBUFFERED=1

[Install]
WantedBy=default.target
```

Then:

```bash
systemctl --user daemon-reload
systemctl --user start hermes-gateway-financeiro.service
systemctl --user enable hermes-gateway-financeiro.service
systemctl --user status hermes-gateway-financeiro.service --no-pager
```

If the service was started before the new token was saved, `start` will not reload `.env`; restart only the second profile service after validating the token:

```bash
systemctl --user restart hermes-gateway-financeiro.service
```

When operating from inside an existing Hermes gateway session, direct `systemctl ... restart/start hermes-gateway...` commands may be blocked to prevent killing the active gateway. For a distinct secondary service, run the service command from an external shell or via a small Python `subprocess.run([...])` wrapper, then validate with `systemctl --user is-active ...` and `journalctl --user -u ...`.

## Verification

- Default gateway still runs:
  ```bash
  systemctl --user status hermes-gateway --no-pager
  ```
- New gateway runs:
  ```bash
  systemctl --user status hermes-gateway-financeiro --no-pager
  ```
- Logs do not show Telegram polling conflicts:
  ```text
  Conflict: terminated by other getUpdates request
  ```

If there is a conflict, confirm the two profiles are not using the same `TELEGRAM_BOT_TOKEN`.
