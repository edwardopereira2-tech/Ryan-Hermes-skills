# Ollama Hermes profile validation notes

Session-derived notes for configuring a Hermes profile to run local/offline with Ollama.

## Working target

Profile shape used successfully:

```yaml
model:
  provider: ollama
  base_url: http://127.0.0.1:11434/v1
  default: llama3.1:8b-hermes
  api_key: ollama
  context_length: 65536
  ollama_num_ctx: 65536
agent:
  reasoning_effort: none
terminal:
  backend: local
  cwd: /home/ryan/Área de trabalho/Base Linux
```

## Why not just any Ollama model?

A model can advertise `tools` in `ollama list`/`/api/tags` and still fail Hermes-style tool calling. In the observed session:

- `qwen2.5-coder:7b` answered text prompts but returned tool calls as plain JSON/text instead of emitting OpenAI-compatible `tool_calls`.
- `llama3.1:8b` produced real OpenAI-compatible `tool_calls` via `http://127.0.0.1:11434/v1/chat/completions`.

The durable lesson is not that a specific model is always bad/good; it is that Hermes must be tested with a real tool call after selecting a local model.

## Creating a Hermes-specific large-context Ollama tag

If Hermes needs 64K context and Ollama loads the base model with a small runtime context, create a profile-specific model tag:

```text
FROM llama3.1:8b
PARAMETER num_ctx 65536
```

Build:

```bash
ollama create llama3.1:8b-hermes -f /path/to/Modelfile
```

Then point Hermes at `llama3.1:8b-hermes` and verify after load:

```bash
ollama ps
```

Expected shape:

```text
NAME                  ... CONTEXT
llama3.1:8b-hermes    ... 65536
```

## Verification commands

Text smoke test:

```bash
hermes -p offline chat -q 'Responda em português uma frase curta dizendo que está funcionando.' -Q
```

Tool-call test:

```bash
hermes -p offline chat -q 'Use a ferramenta terminal para executar pwd. Depois responda com o resultado.' --toolsets terminal -Q
```

Filesystem/local KB test:

```bash
hermes -p offline chat -q 'Use a ferramenta terminal para executar: ls -1 "/home/ryan/Área de trabalho/Base Linux" | head. Depois responda exatamente a saída.' --toolsets terminal -Q
```

## Interpretation

Success means the Hermes CLI run, the Ollama endpoint, the selected model template, context sizing, and Hermes tool dispatch all worked together. Do not declare the setup complete from `ollama run` alone.
