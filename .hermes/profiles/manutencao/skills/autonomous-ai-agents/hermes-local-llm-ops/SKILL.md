---
name: hermes-local-llm-ops
description: Configure and verify Hermes Agent profiles that run fully local/offline against Ollama or another OpenAI-compatible local LLM endpoint.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [hermes, ollama, local-llm, offline, configuration, tool-calling]
---

# Hermes Local LLM Operations

Use this skill when configuring, continuing, or troubleshooting a Hermes profile meant to run locally/offline with Ollama or another local OpenAI-compatible server.

## Goals

- Keep the main online Hermes profile untouched unless the user explicitly asks otherwise.
- Prefer a separate profile such as `offline` for local/Ollama experiments.
- Verify real agent behavior with live `hermes -p <profile> chat ...` runs, not just `ollama run`.
- Test tool calling explicitly because a model can answer text correctly while failing Hermes tool calls.

## Recommended workflow

1. **Inspect the existing profile state**
   - `hermes profile list`
   - `hermes profile show <profile>`
   - Read `<HERMES_HOME>/profiles/<profile>/config.yaml` if needed.

2. **Check Ollama and available models**
   - `ollama --version`
   - `ollama list`
   - `ollama ps`
   - `curl http://127.0.0.1:11434/api/tags` or the OpenAI-compatible `/v1` endpoint if validating API shape.

3. **Configure Hermes with the Ollama provider, not generic custom unless needed**

   A known-good shape:

   ```yaml
   model:
     provider: ollama
     base_url: http://127.0.0.1:11434/v1
     default: <model-name>
     api_key: ollama
     context_length: 65536
     ollama_num_ctx: 65536
   agent:
     reasoning_effort: none
   terminal:
     backend: local
     cwd: <desired working directory>
   ```

   Notes:
   - `provider: ollama` lets Hermes apply Ollama-specific handling.
   - `api_key: ollama` is a harmless placeholder for OpenAI-compatible clients.
   - `reasoning_effort: none` avoids reasoning-provider settings leaking into simple local models.

4. **Ensure Hermes sees at least 64K context**

   Hermes refuses or warns on models reporting a small context window. For Ollama, create a Hermes-specific model tag if necessary:

   ```text
   FROM llama3.1:8b
   PARAMETER num_ctx 65536
   ```

   Then build it:

   ```bash
   ollama create llama3.1:8b-hermes -f /path/to/Modelfile
   ```

   Point Hermes at the new tag and verify `ollama ps` shows `CONTEXT 65536` after loading.

5. **Verify with progressively stronger tests**

   Text-only smoke test:

   ```bash
   hermes -p <profile> chat -q 'Responda apenas: OK LOCAL' --toolsets safe -Q
   ```

   Terminal tool test:

   ```bash
   hermes -p <profile> chat -q 'Use a ferramenta terminal para executar pwd. Depois responda com o resultado.' --toolsets terminal -Q
   ```

   File/search test if the profile should work with local notes:

   ```bash
   hermes -p <profile> chat -q 'Use a ferramenta search_files para procurar arquivos *.md no diretório atual. Responda só com os nomes encontrados.' --toolsets file -Q
   ```

6. **For Telegram/offline profile use**

   Do not run two gateway profiles with the same Telegram bot token. If the user wants the local profile available from Telegram, configure a separate bot/token and install/start that profile's gateway separately.

## Pitfalls

- **Text success is not tool success.** Some Ollama models can answer normally but emit tool-call JSON as plain text. Always test with a Hermes tool call.
- **Model tool support varies by template.** For example, a coder model may advertise tools but still not produce OpenAI `tool_calls` through Ollama. Try a model/template known to emit real tool calls, then verify.
- **Small runtime context can silently undermine runs.** A config override alone may pass one check but Ollama can still load the model with a smaller runtime context. Verify with `ollama ps`.
- **`terminal.cwd` does not replace explicit path validation.** If the model reports unexpected paths, test with absolute paths to the intended working directory and verify the real output.
- **Doctor warnings about missing online API keys are expected for offline profiles.** Do not treat them as blockers unless the user expects online tools.

## References

- `references/ollama-hermes-profile-validation.md` — condensed session notes on configuring an offline profile, choosing a tool-calling model, and verifying `num_ctx`/tool calls.
