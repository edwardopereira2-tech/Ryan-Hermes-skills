# Telegram gateway systemd install conflict

Session-derived operational pattern for Hermes Gateway + Telegram.

## Scenario

A Telegram bot was configured and reachable, but `hermes gateway status` initially showed the gateway stopped. A manual `hermes gateway run` was started to verify the bot, then the user asked to run `hermes gateway install` to make it persistent.

## Observed sequence

1. Initial state:
   ```text
   ✗ Gateway is not running
   Telegram ✓ configured (home: @HermesAgenteRyan_bot)
   Gateway Service: stopped
   ```
2. Manual run connected successfully:
   ```text
   Connected to Telegram (polling mode)
   ✓ telegram connected
   Gateway running with 1 platform(s)
   ```
3. Telegram API `getMe` also returned `ok: true`, confirming the token was valid and API was reachable.
4. A Telegram message from an unknown sender produced:
   ```text
   Blocked unauthorized user <id> in chat <id>
   ```
   This confirmed the bot was receiving updates; the issue was authorization, not connectivity.
5. `hermes gateway install` installed and enabled the user service, but systemd initially failed because the manually-started gateway was still running:
   ```text
   Gateway already running (PID ...)
   Use 'hermes gateway restart' to replace it,
   or 'hermes gateway stop' to kill it first.
   ```
6. Fix: kill/stop the manual process, then `hermes gateway restart`.
7. Final healthy state:
   ```text
   ✓ User gateway service is running
   Connected to Telegram (polling mode)
   ✓ telegram connected
   Gateway running with 1 platform(s)
   ✓ Systemd linger is enabled (service survives logout)
   ```

## Practical lesson

When converting a manually-started gateway into a systemd service, do not stop after install. Check whether the service is actually active. If systemd is restart-looping because a manual `hermes gateway run` is already alive, stop the manual process and restart the service.

## Benign-but-actionable warning

This warning can appear even while the gateway is healthy:

```text
Forbidden: the bot can't send messages to the bot
Home-channel startup notification failed for telegram:@<botname>
```

Interpretation: the configured home channel points at the bot itself. Telegram bots cannot message bots. The gateway can still be connected and responsive to authorized human users/chats.
