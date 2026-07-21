---
name: obsidian-artifact-workflows
description: "Create and maintain practical Obsidian notes from chat artifacts, uploaded documents, command references, migration steps, and translated material; write detailed content to the vault while replying briefly with the note path/link."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [obsidian, notes, artifacts, translation, documentation]
    related_skills: [obsidian, token-economy]
---

# Obsidian Artifact Workflows

## Purpose

Use this skill when Ryan asks to put information into Obsidian, translate a document into Obsidian, create a command reference, or document a workflow.

The core pattern is: **full detail in the note, short confirmation in chat**.

## Workflow

1. Resolve the vault path. For Ryan, the observed vault is often:

```text
/home/ryan/Área de trabalho/Base Linux
```

2. Choose the right folder:

| Content type | Folder |
|---|---|
| Quick/raw notes | `00 - Entrada/` |
| Inventory/equipment | `01 - Inventario/` |
| Networks/access profiles | `02 - Redes/` |
| Troubleshooting | `03 - Troubleshooting/` |
| Packet capture/Wireshark | `04 - Wireshark/` |
| Commands/procedures | `05 - Comandos/` |

3. Create or update a Markdown note with practical structure:

- clear title;
- source/context line;
- translated/organized sections;
- fenced command blocks;
- warnings/tips with Obsidian callouts;
- wikilinks to related notes.

4. Update the index when appropriate:

```text
00 - Inicio/Mapa da Base Linux.md
```

Add a wikilink like:

```text
[[Nome da Nota]]
```

5. Reply briefly:

```text
Feito.
Nota: `.../Nome da Nota.md`
Link: `[[Nome da Nota]]`
```

Do not paste the full note into Telegram unless Ryan asks.

## Translation Pattern

When Ryan sends English command/help text and says to put it translated in Obsidian:

- Keep real command names unchanged, e.g. `/reload-skills`, `docker compose`, `systemctl`.
- Translate explanations and UI meanings into Portuguese.
- Organize large command lists by category.
- Add examples Ryan can copy.
- Add warnings for dangerous commands such as reset/rollback/yolo/stop.

## Pitfalls

- Do not add automatic translation in normal chat; only translate when Ryan explicitly asks.
- Do not create long chat reports after writing a note.
- Do not write to an unresolved `$OBSIDIAN_VAULT_PATH`; use a concrete absolute path.
- Do not overwrite `Notas Soltas.md` unless the user explicitly asks; prefer new organized notes and index links.
