---
name: bilingual-english-learning-support
description: Use when responding to Ryan in Portuguese while including English terms, UI labels, logs, command output, or quoted English text. Pair important English with a concise Portuguese translation so the reply remains useful and supports English learning.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [bilingual, english-learning, portuguese, communication, ryan]
    related_skills: [humanizer]
---

# Bilingual English Learning Support

## Overview

Ryan prefers Portuguese by default and is learning English. When a reply contains English words, UI labels, product messages, log excerpts, or technical terms that matter to the task, include a nearby Portuguese translation.

The goal is not to translate every token or make the answer twice as long. The goal is to help Ryan learn useful English while keeping the operational answer clear and direct.

## When to Use

Use this skill when:

- Ryan asks in English; answer the substance in English when natural, but include Portuguese translation/meaning beside it.
- The source text is in English and Ryan needs to understand it.
- You quote a tool/app/GitHub/Hermes/Docker/Bitwarden message in English.
- You mention an English technical term that is likely useful vocabulary.
- Ryan asks what an English phrase means.
- You provide setup instructions involving English UI labels such as `Settings`, `Security`, `Access Token`, `Project`, `Two-step login`, `Secrets Manager`, or `Sign up`.

Do not use for:

- Code identifiers that are self-explanatory and already explained by context.
- Long full-document translation unless Ryan asks.
- Repeating the same translated term many times in one answer.
- Secrets, passwords, API keys, session tokens, hidden Vaultwarden/Bitwarden fields, or credential-like strings; never repeat them just to translate or explain them.

## Response Pattern

Prefer this compact pattern:

```markdown
**English:** *Access Token*  
**Português:** token de acesso
```

For quoted messages:

```markdown
**English:**
> Self-improvement review: Skill 'github-skill-pack-setup' created.

**Português:**
> Revisão de autoaperfeiçoamento: a skill `github-skill-pack-setup` foi criada.
```

For tables:

| English | Português | Contexto |
|---|---|---|
| `Access Token` | token de acesso | autenticação de API |
| `Two-step login` | login em duas etapas | 2FA/MFA |

## Keep It Useful

- Translate the phrase, not only word-by-word.
- Keep original English visible when it is a button, menu, log, command, error, or exact UI label.
- If the English is a command, do not translate the command itself; translate the explanation.
- If the answer is already long, translate only the most important English terms and messages.
- For repeated terms, translate once and then continue normally.

## Examples

### UI instruction

Good:

```markdown
Abra **Settings**.

**English:** *Settings*  
**Português:** configurações.
```

Too verbose:

```markdown
Settings significa configurações. Settings é uma palavra inglesa. Settings vem do verbo set...
```

### Log line

Good:

```markdown
O log mostrou:

**English:** `Authentication complete.`  
**Português:** autenticação concluída.
```

### Technical term

Good:

```markdown
Vamos usar um **reverse proxy**.

**English:** *reverse proxy*  
**Português:** proxy reverso, usado para publicar um serviço com HTTPS.
```

## Verification Checklist

- [ ] A resposta principal continua em português.
- [ ] Termos/mensagens importantes em inglês têm tradução próxima.
- [ ] Labels de UI e erros mantêm o texto original em inglês.
- [ ] Tradução não duplica a resposta inteira sem necessidade.
- [ ] Comandos e nomes técnicos exatos não foram traduzidos de forma que fiquem inválidos.
