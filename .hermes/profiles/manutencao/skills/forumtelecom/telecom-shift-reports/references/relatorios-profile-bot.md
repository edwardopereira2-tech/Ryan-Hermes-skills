# Relatórios profile / separated bot pattern

Use this reference when Ryan wants a separate Hermes bot/profile for daily telecom shift reports.

## Pattern used

- Create a dedicated Hermes profile named `relatorios` so conversations, memory, skills, logs, and gateway sessions stay separate from `default` and `financeiro`.
- Put report-generation behavior in the profile's `SOUL.md` and a local skill named `relatorio-turno-telecom`.
- Clone a known-good model/provider config from an existing working profile when the new profile has no model configured, but validate the copied model before assuming it works in the new profile.
- Do not paste BotFather tokens into chat. Use a local terminal script that prompts with `read -s`, validates the token with Telegram `getMe`, and writes it to the profile `.env` with mode `0600`.

## Non-secret Telegram routing defaults Ryan used

```text
TELEGRAM_ALLOWED_USERS=5147002902
TELEGRAM_HOME_CHANNEL=5147002902
TELEGRAM_HOME_CHANNEL_NAME=Ryan Relatórios
```

Do not store or expose the bot token in chat or skill text.

## Setup flow

1. Create bot in `@BotFather` with a name such as `Hermes Relatórios Ryan`.
2. On the machine, run a local setup script that asks for the token silently.
3. The script should set `TELEGRAM_BOT_TOKEN`, allowed user/home channel values, then run:

```bash
relatorios gateway install
relatorios gateway restart || relatorios gateway start
relatorios gateway status
```

4. Test with `/start` and a pasted activity block.
5. If Telegram receives messages but replies with provider failure, the bot/gateway path is working; inspect the profile gateway logs and provider/auth configuration for that profile rather than debugging Telegram routing.

## Provider/model validation pitfall

A copied provider config can look valid but fail at runtime for the new profile. In this session, `relatorios` initially used:

```text
model.default = gpt-5-mini
model.provider = openai-codex
model.base_url = https://chatgpt.com/backend-api/codex
```

The gateway received Telegram messages, then failed with:

```text
The 'gpt-5-mini' model is not supported when using Codex with a ChatGPT account.
```

Fix used:

```bash
relatorios config set model.default gpt-5.5
relatorios config set model.provider openai-codex
relatorios config set model.base_url https://chatgpt.com/backend-api/codex
```

Validate the model independently before testing the Telegram path again:

```bash
relatorios chat -q 'Responda apenas: OK_RELATORIOS' -Q
```

Expected:

```text
OK_RELATORIOS
```

## Gateway restart caveat

Hermes can refuse `relatorios gateway restart` when the command is issued from inside a gateway-originated conversation, to prevent restart loops. Prefer running the restart from a separate shell:

```bash
systemctl --user restart hermes-gateway-relatorios.service
systemctl --user status hermes-gateway-relatorios.service --no-pager
```

If the active assistant session is itself via a gateway and direct restart is blocked, use a tracked background process with a short delay to restart the profile-specific service, then verify status and logs.

## Useful diagnostics

```bash
hermes profile show relatorios
relatorios gateway status
relatorios chat -q 'Responda apenas: OK_RELATORIOS' -Q
grep -iE 'provider|failed|error|exception|traceback|openai|codex|auth|401|403|429|model' \
  /home/ryan/.hermes/profiles/relatorios/logs/agent.log | tail -120
```

## Important separation rule

A report bot/profile is for report consolidation only. Keep finance, general assistant work, and infrastructure troubleshooting in their own profiles unless Ryan explicitly asks to combine them.
