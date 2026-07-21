---
name: career-learning-roadmaps
description: Analyze job postings against the user's profile, extract requirements, identify skill/certification gaps, recommend courses/certifications, and create structured Obsidian learning roadmaps with links, checklists, and study plans.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [career, jobs, courses, certifications, obsidian, study-plan]
    related_skills: [obsidian, token-economy]
---

# Career Learning Roadmaps

Use this skill when the user asks to analyze job openings, compare requirements with their current skills, recommend courses/certifications, or save a study plan in Obsidian.

## Workflow

1. **Source-first**: inspect the actual job posting/page when a URL or document is provided.
2. Extract for each role:
   - title;
   - work model;
   - responsibilities;
   - hard requirements;
   - desirable requirements;
   - certifications;
   - deadline if visible.
3. Map requirements into skill areas:
   - cloud/platform;
   - networking;
   - Linux/Windows;
   - containers/Kubernetes;
   - IaC/automation;
   - monitoring/observability;
   - ITIL/process;
   - language/communication.
4. Compare with known user profile/context, but do not overclaim. Mark gaps as likely when not verified.
5. Recommend courses/certifications in priority order, with official links where possible.
6. If the user asks to save in Obsidian, create a folder with an index map plus separate notes for roles, course links, study plan, and checklist.
7. Keep the chat reply short: path, note links, and validation.

## Recommended Obsidian structure

```text
<vault>/06 - Carreira/<Topic>/
├── 00 - Mapa <Topic>.md
├── 01 - <Role 1>.md
├── 02 - <Role 2>.md
├── 03 - <Role 3>.md
├── 04 - Cursos Recomendados e Links.md
├── 05 - Plano de Estudos 90 Dias.md
└── 06 - Checklist de Competencias.md
```

Also update the vault's main map/index note when one exists.

## Course-link policy

Prefer official/provider-neutral links first:

- Microsoft Learn for Azure certifications and Azure services.
- Kubernetes official docs/training page for Kubernetes foundations.
- HashiCorp Developer for Terraform tutorials/certification.
- Dynatrace University for Dynatrace.
- Zabbix official training for Zabbix.
- Grafana official tutorials/docs for Grafana.
- AXELOS/PeopleCert official pages for ITIL.

Use local-language pages when available, but do not add automatic translation of unrelated content.

## Certification analysis

Classify each certification as:

| Classification | Meaning |
|---|---|
| Required | The posting explicitly says it is mandatory. |
| Desired | The posting says desirable/differential. |
| Strategic | Not required, but strongly improves fit. |

Do not tell the user a certification is mandatory unless the source says so.

## Output shape in chat

For a quick analysis:

```markdown
## Prioridade
1. Certification/course
2. Certification/course

## Melhor encaixe
<role>

## Gaps principais
- gap
```

For Obsidian creation:

```markdown
Feito.
Pasta: `<absolute path>`
Notas: N
Mapa: `[[...]]`
```

## Pitfalls

- Do not recommend only generic courses; tie each course to a requirement from the job posting.
- Do not create a long chat report if the user asked to save in Obsidian; put the detail in notes and reply with handles.
- When job details are dynamic, capture the date and source URL in the note.
- If a site blocks API access, use browser-visible text and clearly state any limitation.
