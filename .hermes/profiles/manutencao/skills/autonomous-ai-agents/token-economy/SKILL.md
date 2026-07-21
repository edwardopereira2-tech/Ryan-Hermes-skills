---
name: token-economy
description: Use when the user asks to reduce token usage, avoid long reports, keep Hermes concise, summarize large context, optimize prompts/skills, or work in a token/cost-sensitive way. Enforces concise Portuguese output, source-first inspection, compact tool results, and explicit criteria for when detail is worth the token cost.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [tokens, cost, concision, context, efficiency, portuguese]
    related_skills: [hermes-agent]
---

# Token Economy

## Overview

Use this skill to keep Hermes useful while spending fewer tokens. The goal is **not** to be vague; it is to spend tokens only where they change the outcome: facts, commands, decisions, risks, and verification.

Default language for Ryan: **Portuguese, direct and practical**. Do not add automatic English translations. Do not produce long reports unless the user asks for a report, audit, handoff, documentation, or the task needs traceability.

## When to Use

Load this skill when the user asks for any of these:

- economizar tokens, reduzir custo, responder curto, resumir, direto ao ponto;
- evitar relatório, evitar tradução, evitar explicação longa;
- otimizar um prompt, skill, contexto, cron job, relatório ou documentação;
- trabalhar com arquivos/logs grandes, muitos outputs, dashboards, Zabbix/Grafana, Docker/Hermes;
- qualquer tarefa repetitiva em que respostas longas atrapalham.

Do **not** use this skill to omit safety checks, backups, validation, or required evidence. Token economy cuts filler, not correctness.

## Response Policy

1. **Answer-first.** Start with the result or next command. Add details only after.
   - Done: `Feito. Arquivo: ...`
   - Not done: `Bloqueado por ...`
   - Need decision: `Escolha A/B porque ...`

2. **No automatic translation.** Keep English only when it is part of a command, log, UI label, filename, key, or exact error.

3. **No long report by default.** Use short bullets unless the user requested documentation, audit, report, checklist, or step-by-step.

4. **Prefer tables only when they compress information.** A 2-column table is good for config summaries; a paragraph is better for one fact.

5. **End with action, not essay.** If there is a next useful command, provide it. If the job is done, stop.

## Tool Economy

Use tools to stay correct, but keep tool output compact.

1. **Batch independent reads/searches.** Use parallel calls for unrelated discovery.

2. **Filter at the source.** Prefer commands that return only needed fields:

```bash
systemctl --user is-active SERVICE
systemctl --user list-timers 'hermes-*' --no-pager
```

Instead of dumping full status/logs.

3. **Use file/search tools before shell text dumps.** For files, use `read_file`, `search_files`, and `patch`. Avoid `cat`, broad `grep`, or full log dumps.

4. **Limit logs.** Start with last 50-100 lines, then expand only if needed:

```bash
journalctl --user -u SERVICE -n 80 --no-pager
```

5. **Summarize large outputs locally.** Use Python/`execute_code` to parse/filter huge JSON/CSV/logs before returning content to the conversation.

6. **Avoid repeated confirmation loops.** If the default action is clear and safe, do it. Ask only when ambiguity changes the action or risk.

## Context Economy

When context is large:

1. **State assumptions in one line.** Example: `Assumi que o alvo é a dashboard UID ad9t4w7.`

2. **Preserve handles, not dumps.** Keep paths, URLs, IDs, commands, and validation status. Do not paste full JSON/config unless needed.

3. **Use artifacts for detail.** Put long documentation into Obsidian/Markdown/CSV, then reply with the path.

4. **When compacting a workflow, keep:**
   - objective;
   - files changed;
   - commands that succeeded/failed;
   - backup paths;
   - validation result;
   - next action.

5. **Drop:**
   - repeated tool noise;
   - generic explanations;
   - old alternatives no longer relevant;
   - huge raw outputs already saved to files.

## Output Shapes

### Simple done

```text
Feito.
Arquivo: `...`
Validação: OK
```

### Change summary

```text
Feito.
- Alterado: ...
- Backup: ...
- Validação: ...
```

### Blocker

```text
Não consegui concluir: <causa real>.
Tentei: <1-2 ações>.
Próximo passo: <ação curta>.
```

### Decision request

```text
Posso fazer de dois jeitos:
A) <mais seguro>
B) <mais rápido>
Recomendo A porque <motivo>.
```

## Detail Budget

Use this budget unless the user asks otherwise:

| Task type | Default detail |
|---|---|
| Quick command/status | 1-3 bullets |
| Config/change applied | 3-6 bullets + paths |
| Troubleshooting | symptom, cause, fix, validation |
| Documentation/Obsidian | full step-by-step in file; short chat reply |
| Report/audit | structured sections only if requested |
| Dangerous change | include backup + rollback + validation |

## Common Pitfalls

1. **Cutting evidence.** Do not remove the one line that proves the work succeeded. Keep validation output/status.

2. **Replacing detail with vagueness.** `OK` alone is not enough when a service, backup, or config was changed. Include the handle/path/status.

3. **Overusing tables.** Tables cost tokens when there are only one or two facts.

4. **Repeating the user's request.** Do not restate the full request unless clarifying a decision.

5. **Writing reports after every action.** Ryan prefers practical/direct responses. Save detailed reports for explicit report/documentation requests.

6. **Tool spam.** If one script can safely inspect and summarize multiple things, use it instead of many verbose shell calls.

## Verification Checklist

- [ ] Response starts with result, blocker, or direct next command.
- [ ] No automatic translation was added.
- [ ] No long report unless requested or required by risk.
- [ ] Paths/URLs/IDs are included instead of raw dumps.
- [ ] Tool outputs were filtered or summarized before entering context.
- [ ] Backups and validation are still reported for side-effecting changes.
- [ ] Final answer stops when the user has what they need.
