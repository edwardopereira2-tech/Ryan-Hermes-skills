# Hermes GPT + Gemini MoA example

Session-derived setup for a user who already had Hermes running on `openai-codex:gpt-5.5` and wanted to add Gemini as a simultaneous consultant.

## Non-interactive config pattern

Before writing config, create a backup of `~/.hermes/config.yaml`.

Add a preset like this under `moa.presets`:

```yaml
gpt-gemini:
  enabled: true
  reference_models:
    - provider: openai-codex
      model: gpt-5.5
    - provider: google
      model: google/gemini-3-flash-preview
  aggregator:
    provider: openai-codex
    model: gpt-5.5
  reference_temperature: null
  aggregator_temperature: null
  max_tokens: 4096
  reference_max_tokens: 1200
  fanout: user_turn
```

Then set:

```yaml
moa:
  default_preset: gpt-gemini
```

Leave `model.provider` unchanged until Gemini credentials exist. This preserves the working GPT-only session.

## Credential step

Tell the user to add the Gemini key interactively instead of pasting it into chat:

```bash
hermes auth add gemini --type api-key
# or, depending on provider alias support:
hermes auth add google --type api-key
```

Hermes also recognizes:

- `GEMINI_API_KEY`
- `GOOGLE_API_KEY`

## Verification

```bash
hermes moa list
```

Expected listing should show:

```text
* gpt-gemini
  Reference models:
    1. openai-codex:gpt-5.5
    2. google:google/gemini-3-flash-preview
  Aggregator: openai-codex:gpt-5.5
```

Use with:

```text
/moa sua pergunta aqui
```

Only after credentials are configured, optionally make it the default session model:

```bash
hermes config set model.provider moa
hermes config set model.default gpt-gemini
```

Restart Hermes or use `/reset` after persistent changes.
