---
name: telecom-shift-reports
description: Consolidate loose collaborator messages into Forum Telecom/CBM TECH daily telecom shift reports, without separating by collaborator.
version: 1.0.0
author: Hermes Agent
license: internal
tags: [relatorio, telecom, turno, whatsapp, atividades, forumtelecom]
---

# Telecom Shift Reports

Use this skill when Ryan asks to generate, review, automate, or configure workflows for **RELATÓRIO DE TURNO TELECOM** from loose collaborator messages sent via WhatsApp, Telegram, or pasted text.

## Core outcome

Produce one consolidated shift report. Do **not** split the final report by collaborator. Names/hashtags such as `#Ryan`, `#Arthur`, and `#Eduardo` are source markers only.

## Mandatory final format

```text
📋 RELATÓRIO DE TURNO TELECOM

📅 DATA: DD/MM/AA

🛡 SEGURANÇA:
▪️ Sem intercorrências.

🧹 5S:
▪️ Organização e limpeza da sala CBM TECH.

🛠 ATIVIDADES DO TURNO:

✅ Atividade:
Descrição consolidada.

✅ Check-in do sistema de monitoramento da rede DB Gerência.

✅ Monitoramento da rede.

✅ Verificação de conectividade da infraestrutura de telecom.

⚠️ PENDÊNCIAS:
▪️ Sem pendências.
```

## Consolidation rules

1. **Never separate by collaborator** in the final report.
2. Group similar activity names even when spelling/capitalization differs.
   - Example: `Troca de baterias Poste-06`, `Troca Baterias Poste-06`, and `Troca de baterias poste-06` are one activity.
3. Consolidate multiple updates/status messages into one concise activity description.
4. Correct Portuguese, accents, and grammar without changing technical meaning.
5. Preserve telecom/IT terms: TMU, TBS, TW, PTP, PTMP, CFTV, Raspberry, Zabbix, Grafana, OLT, ONU, SFP, RSSI, throughput, controladora, baterias, poste, rack, DB Gerência.
6. Treat `Pendência`, `Pendente`, `Falta`, `Aguardando`, `Necessário`, and `Próximo passo` as pending work and move them to **PENDÊNCIAS**.
7. Do not list pending work as completed activity.
8. If no safety report appears, use exactly `Sem intercorrências.`
9. If a safety report appears, replace the default with the reported incident, corrected only for clarity.
10. If no 5S report appears, use exactly `Organização e limpeza da sala CBM TECH.`
11. If a 5S report appears, replace the default with the reported action or pending issue.
12. Always include these three standard activities near the end of **ATIVIDADES DO TURNO**:
    - `Check-in do sistema de monitoramento da rede DB Gerência.`
    - `Monitoramento da rede.`
    - `Verificação de conectividade da infraestrutura de telecom.`
13. If no pending items were reported, use exactly `Sem pendências.`
14. If the date is missing, get the current system date with a tool before filling `DATA`.

## Example

Input:

```text
#Ryan
Atividade: Troca de baterias Poste-06
Realizado a coleta das baterias no almoxarifado nucleo CBM

#Arthur
Atividade: Troca Baterias Poste-06
Refeito a prensagem dos cabos das baterias e feito a substituição

#eduardo
Atividade: Troca de baterias poste-06
Pendencia: Troca de controladora de carga
```

Output:

```text
📋 RELATÓRIO DE TURNO TELECOM

📅 DATA: DD/MM/AA

🛡 SEGURANÇA:
▪️ Sem intercorrências.

🧹 5S:
▪️ Organização e limpeza da sala CBM TECH.

🛠 ATIVIDADES DO TURNO:

✅ Troca de baterias Poste-06:
Realizada a coleta das baterias no almoxarifado do núcleo CBM, refeita a prensagem dos cabos e concluída a substituição das baterias.

✅ Check-in do sistema de monitoramento da rede DB Gerência.

✅ Monitoramento da rede.

✅ Verificação de conectividade da infraestrutura de telecom.

⚠️ PENDÊNCIAS:
▪️ Poste-06: troca da controladora de carga.
```

## Automation notes

For profile/bot setup details and the report profile pattern Ryan used, see `references/relatorios-profile-bot.md`.
