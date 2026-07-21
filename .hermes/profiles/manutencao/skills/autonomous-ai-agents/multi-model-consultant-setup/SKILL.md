---
name: multi-model-consultant-setup
description: "Configure multi-model consultant/advisor workflows where multiple LLM providers answer simultaneously and an aggregator produces the final response. Includes Hermes MoA setup patterns and credential-safe provider onboarding."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [multi-agent, moa, mixture-of-agents, providers, gemini, gpt]
    created_by: agent
---

# Multi-Model Consultant Setup

Use this skill when the user wants to add another model account/provider as a simultaneous “consultor”, combine GPT with Gemini/Claude/DeepSeek/etc., configure a Mixture-of-Agents style workflow, or compare simultaneous MoA against fallback-provider behavior.

## Core idea

First distinguish two different user intents:

- Simultaneous consultant/MoA: multiple models analyze the same prompt, then an aggregator/finalizer model reads advisor outputs and returns the final answer. This improves cross-checking but costs more because it performs multiple model calls.
- Fallback chain: one primary model is used normally; a secondary provider/model is tried only when the primary fails with rate-limit, 5xx/overload, connection, or exhaustion errors. This is the right choice when the user says “quando um acabar”, “depois que um acabar”, “fallback”, “reserva”, or asks whether simultaneous mode divides or duplicates token spend.

A multi-model consultant setup usually has:

- Reference/advisor models: independent models that analyze the same prompt.
- Aggregator/finalizer model: the model that reads advisor outputs and returns the final answer.
- A preset/name: a reusable configuration so the user can invoke the same model team later.

For Hermes Agent, simultaneous mode maps to MoA presets under the `moa:` section of `~/.hermes/config.yaml` and can be invoked with `/moa <prompt>` or selected as a session model through the MoA provider. Fallback mode maps to top-level `fallback_providers` and is inspected with `hermes fallback list`.

## Safety and credential handling

- Do not ask the user to paste API keys into chat.
- Prefer interactive credential commands such as `hermes auth add <provider> --type api-key`, or instruct the user to set `GEMINI_API_KEY`/`GOOGLE_API_KEY` themselves.
- It is fine to inspect whether a credential is set, but do not print its value.
- Do not make MoA the default model until required credentials exist; otherwise the user may lose a working primary model.

## Hermes fallback workflow

Use this instead of MoA when the user wants the second provider only after the first is unavailable/exhausted.

1. Inspect the current chain:

   ```bash
   hermes fallback list
   ```

2. Add provider credentials interactively, without exposing keys in chat:

   ```bash
   hermes auth add gemini --type api-key
   # or
   hermes auth add google --type api-key
   ```

3. Add a fallback entry. Prefer `hermes fallback add` when an interactive TTY is available. In headless/non-interactive work, back up `~/.hermes/config.yaml` and update YAML directly:

   ```yaml
   model:
     provider: openai-codex
     default: gpt-5.5

   fallback_providers:
     - provider: google
       model: google/gemini-3-flash-preview
   ```

   Remove legacy `fallback_model` if migrating to the chain form.

4. If you previously created a simultaneous MoA preset during the same setup and the user corrected the intent to fallback, remove or disable that preset so `/moa` does not accidentally spend on both models.

5. Verify without revealing secrets:

   ```bash
   hermes fallback list
   hermes auth list gemini
   hermes -z 'Responda apenas: OK' --provider google -m google/gemini-3-flash-preview --toolsets safe
   ```

## Hermes MoA workflow

1. Load/consult the Hermes Agent documentation or `hermes-agent` skill first, because provider names and model IDs change.

2. Inspect current config and existing MoA presets:

   ```bash
   hermes config path
   hermes config env-path
   hermes moa list
   ```

3. Add the provider credential interactively. For Gemini, either provider alias may be accepted depending on Hermes version:

   ```bash
   hermes auth add gemini --type api-key
   # or
   hermes auth add google --type api-key
   ```

   Gemini is also recognized through `GEMINI_API_KEY` or `GOOGLE_API_KEY` in the Hermes env file.

4. Create or update a class-level MoA preset in config. A common GPT + Gemini shape:

   ```yaml
   moa:
     default_preset: gpt-gemini
     active_preset: ""
     presets:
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

5. Verify the preset:

   ```bash
   hermes moa list
   ```

6. Usage options:

   - One prompt only: `/moa <prompt>`
   - Make MoA the default only after credentials are configured:

     ```bash
     hermes config set model.provider moa
     hermes config set model.default gpt-gemini
     ```

   Restart Hermes or start a new session (`/reset`) after persistent config changes.

## Pitfalls

- Simultaneous MoA does not split token spend; it usually increases spend because the prompt goes to every advisor and then the aggregator reads the advisor outputs. If the user asks about cost or “dividir gasto”, explain this before making MoA the default.
- If the user says they want the second account/provider only “depois que um acabar”, configure `fallback_providers`, not MoA.
- `hermes moa configure` is interactive. For a non-interactive session, safely patch `config.yaml` with YAML tooling and create a backup first.
- Provider aliases matter: Gemini may appear as `google`, `gemini`, or `google-ai-studio` in UI/help, but the MoA slot provider should match Hermes’ provider ID for runtime calls.
- Do not use `moa` as a reference or aggregator provider inside a MoA preset; that would recurse and Hermes rejects/drops it.
- Keep the aggregator on a reliable model if the user wants the final voice/style to remain consistent while adding a second consultant.

## References

- `references/hermes-gpt-gemini-moa.md` — session-derived example for adding Gemini as a simultaneous consultant while preserving GPT as aggregator.
