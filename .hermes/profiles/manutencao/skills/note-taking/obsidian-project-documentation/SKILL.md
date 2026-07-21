---
name: obsidian-project-documentation
description: Document Ryan's project conversations into Obsidian as an organized project knowledge base, with maps, evolution logs, requirements, research notes, decisions, and next actions.
platforms: [linux]
---

# Obsidian Project Documentation

Use this skill when Ryan asks to document a project, capture ideas from chat into Obsidian, organize requirements/research/decisions, or maintain a project knowledge base over multiple sessions.

This is a class-level workflow skill. Use it together with the general `obsidian` skill for the mechanics of reading/writing Markdown notes.

## Core rule

Ryan expects project conversations to become organized Obsidian documentation, not just chat answers.

When Ryan provides ideas, decisions, requirements, research requests, process findings, or scope changes for an active project:

1. identify the correct project folder/map;
2. create or update the relevant Markdown note;
3. link it from the project map when it is a substantial topic;
4. add a short evolution entry when the project direction changed or a new major artifact was created;
5. summarize what was documented and where.

## Preferred note structure

For new project notes, use practical sections such as:

- context;
- objective;
- idea or need raised;
- pain/problem solved;
- impact expected;
- decisions made;
- requirements or fields;
- workflow/process;
- risks/pitfalls;
- open questions;
- next actions;
- sources consulted, when applicable.

Use wikilinks between project notes, especially from the map/index note.

## Research-note pattern

When Ryan requests research for a project:

1. research the topic from credible sources when tools are available;
2. translate the topic into practical implications for the project;
3. separate theory from application;
4. include an MVP recommendation section;
5. include risks and data requirements;
6. list consulted sources at the bottom;
7. save the result as a numbered note in the project folder;
8. update the project map and evolution log.

## Maintenance/workshop project

For Ryan's maintenance/workshop/PCM system project, use these reference files:

- `references/manutencao-oficina-documentation.md` — general project documentation direction.
- `references/manutencao-oficina-technical-requirements-patterns.md` — technical requirements patterns for API-first architecture, PostgreSQL, Android/web integration, spreadsheet import/comparison, dashboards, and PowerPoint export.
- `references/manutencao-oficina-dev-protocol.md` — development protocol, installed support skills, validation/reporting workflow, and safety notes for the maintenance system build.

Key durable direction for that project:

- Obsidian is the official documentation/base of consultation.
- Initial phase is process discovery, spreadsheet consolidation, people/responsibility mapping, and an MVP for operational control/visual management.
- Do not make direct Protheus integration part of the initial scope unless Ryan explicitly changes direction.
- Prefer practical outputs: checklists, flows, requirements, dashboard ideas, data fields, indicators, roadmap, and pending decisions.

## Pitfalls

- Do not leave substantial project ideas only in chat.
- Do not create isolated notes without linking them from the project map.
- Do not over-focus on code before scope/process is clear.
- Do not turn research into generic theory only; always add project-specific implications.
- Do not create too many tiny notes for one thought; consolidate into an appropriate class-level project note or evolution log entry.
