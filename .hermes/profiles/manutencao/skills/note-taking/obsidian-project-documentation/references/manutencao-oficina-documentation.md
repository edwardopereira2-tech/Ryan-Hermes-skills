# Manutencao Oficina project documentation workflow

Use this reference when Ryan discusses the maintenance/workshop/PCM system project and wants ideas, decisions, research, requirements, or project evolution documented in Obsidian.

## Project paths

- Vault: `/home/ryan/Área de trabalho/Base Linux`
- Project folder: `/home/ryan/Área de trabalho/Base Linux/07 - Projetos/Manutencao Oficina`
- Main map: `/home/ryan/Área de trabalho/Base Linux/07 - Projetos/Manutencao Oficina/00 - Mapa do Projeto Manutencao Oficina.md`
- Context note from Gemini/direction: `/home/ryan/Área de trabalho/Base Linux/07 - Projetos/Manutencao Oficina/09 - Contexto Gemini e Direcao Inicial.md`
- Evolution log: `/home/ryan/Área de trabalho/Base Linux/07 - Projetos/Manutencao Oficina/10 - Registro de Ideias e Evolucao do Projeto.md`

## Workflow

1. Treat Obsidian as the official project documentation base for this project.
2. When Ryan provides ideas, decisions, requirements, research requests, process findings, or scope changes in chat, document them in the project folder instead of leaving them only in the conversation.
3. For substantial new topics, create a numbered Markdown note in the project folder and add a wikilink to the main map under `## Notas principais`.
4. Also add a short entry/link in `10 - Registro de Ideias e Evolucao do Projeto.md` so the evolution trail remains easy to follow.
5. Prefer practical structure: context, idea/need, pain solved, impact, priority, related notes, open questions, next actions.
6. Keep the current product direction explicit: no direct Protheus integration in the initial phase; focus first on process discovery, spreadsheets, people, MVP operational control, and visual management/dashboard.

## Existing relevant notes

- `00 - Mapa do Projeto Manutencao Oficina.md`: project index/map.
- `10 - Registro de Ideias e Evolucao do Projeto.md`: living evolution log.
- `11 - Pesquisa PCM Gestao de Manutencao e Indicadores.md`: research note covering PCM, maintenance management methods, indicators, MVP metrics, data fields, workflow, Kanban statuses, priority model, risks, screens, questions for workshop visit, and initial data model.

## Useful pattern for research notes

- Start with an executive summary tied to the maintenance/workshop project.
- Separate theory from project application.
- Include recommended MVP indicators before advanced indicators.
- End with concrete implications for screens, data fields, workflow, and risks.
- Include consulted sources at the bottom when external research was used.

## PCM research topics already captured

The PCM research note captured these concepts for reuse:

- PCM role: planning, scheduling, controlling, prioritizing, registering history, coordinating resources, and measuring maintenance work.
- Maintenance types: corrective, preventive, predictive, detective, and improvement maintenance.
- Management methods: PDCA, 5W2H, Pareto, 5 Whys, Ishikawa, FMEA/FMECA, RCM, TPM, Kanban, and criticality matrix.
- Indicators: MTBF, MTTR, availability, backlog, preventive compliance, planned maintenance percentage, rework/reincidence, response time, order cycle time, OEE, cost by asset, parts consumption, schedule adherence.
- MVP indicators: open orders by status/priority, delayed orders, preventive due/overdue, waiting for parts, backlog, top equipment by calls, top failure causes, response time, conclusion time, corrective vs preventive, rework.
- Minimum order data: opening date/time, requester, area, equipment, location, description, type, priority, criticality, impact, status, responsible, planned/real dates, downtime, cause, solution, validation, observations.
