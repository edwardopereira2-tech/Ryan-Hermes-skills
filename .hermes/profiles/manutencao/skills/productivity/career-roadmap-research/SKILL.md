---
name: career-roadmap-research
description: Use when the user asks to analyze job postings, compare role requirements, identify skill gaps, or recommend courses/certifications for career progression. Especially useful for infrastructure, cloud, DevOps, monitoring/observability, support, and telecom-to-cloud transition roles.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [career, jobs, courses, certifications, cloud, devops, observability, learning-roadmap]
---

# Career Roadmap Research

## Purpose

Turn real job postings into a practical learning roadmap: required skills, gap analysis, course/certification priorities, and a study order that fits the user's background.

For Ryan, default to Portuguese, practical and direct. He has telecom/infrastructure experience, Zabbix/Grafana, Docker, Linux, network troubleshooting, and is interested in remote Cloud/Operations roles.

## Workflow

1. **Inspect the source first**
   - Open the job posting or company career page.
   - Capture the exact requirements, responsibilities, model (remote/hybrid/presential), date and application deadline when visible.
   - If the site is paginated, inspect all relevant pages before concluding.

2. **Extract requirements by role**
   For each job, capture:
   - title;
   - seniority;
   - work mode;
   - responsibilities;
   - hard requirements;
   - desirable skills/certifications;
   - language requirement;
   - tools/platforms mentioned.

3. **Normalize into skill categories**
   Group requirements into durable categories, for example:
   - Cloud provider: Azure, AWS, GCP, OCI;
   - Compute/network/storage/identity/security;
   - Containers/Kubernetes/Rancher;
   - IaC/automation: Terraform, Ansible, Bicep/ARM, PowerShell, Shell, Python;
   - Observability: Zabbix, Grafana, Dynatrace, Azure Monitor, CloudWatch, logs/traces/metrics;
   - ITSM: ITIL, incident/problem/change, war room, RCA;
   - OS/middleware/database;
   - English/communication.

4. **Map to the user's current background**
   - Mark likely strengths from known context.
   - Mark gaps and weak spots.
   - Do not overstate certainty; say “provável lacuna” when the user has not confirmed experience.

5. **Recommend courses/certifications by priority**
   Order by employability impact:
   - First: blockers for most roles;
   - Second: repeated requirements;
   - Third: differentiators.

6. **Give a study path**
   Provide phases:
   - **Fase 1 — candidatura rápida**: what to learn first to apply confidently;
   - **Fase 2 — profundidade operacional**: hands-on tools and labs;
   - **Fase 3 — diferencial**: advanced certs/specialization.

7. **Prefer artifacts for detail**
   If the user asks for detailed notes, save the full roadmap in Obsidian/Markdown and reply with the path/link only.

## Output Template

```markdown
## Resumo direto

Melhor rota: `<stack principal>`.
Vaga mais alinhada hoje: `<vaga>`.
Maior lacuna: `<lacuna>`.

## Requisitos em comum

| Área | Requisito | Prioridade |
|---|---|---|
| Cloud | Azure/AWS/GCP | Alta |

## Cursos/certificações recomendados

| Ordem | Curso/certificação | Motivo |
|---:|---|---|
| 1 | AZ-104 | Base principal para Cloud Operations |

## Roteiro sugerido

### Fase 1 — 30 dias
- ...

### Fase 2 — 60 dias
- ...

### Fase 3 — 90+ dias
- ...
```

## Ryan-specific guidance

When Ryan asks about cloud/operations vacancies similar to TIVIT roles, prioritize:

1. **AZ-104 — Microsoft Azure Administrator**
2. **Azure Networking / AZ-700 fundamentals**
3. **Kubernetes + AKS + Rancher**
4. **Terraform / IaC**
5. **PowerShell + Azure CLI**
6. **Dynatrace Associate**
7. **Zabbix/Grafana advanced observability**
8. **ITIL Foundation**
9. **Linux + Windows Server administration**
10. **Technical English**

See `references/tivit-cloud-ops-roadmap.md` for the extracted requirements and course mapping from the TIVIT Cloud Operations / Middleware analysis.

## Pitfalls

- Do not recommend generic courses without tying them to actual posting requirements.
- Do not assume a course is required just because it is popular.
- Do not claim a job is aligned with the user unless you map it to known experience.
- Do not paste huge posting text into chat; keep exact extracted details in a reference file if needed.
