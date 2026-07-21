# Ryan Base Linux Obsidian Workflow

Use this reference when Ryan asks to create, reorganize, or improve notes in his Obsidian Base Linux vault for Linux/network operations.

## Vault and source note

Observed vault/root used for Linux/network KB:

```text
/home/ryan/Área de trabalho/Base Linux
```

Ryan explicitly wants the note `Notas Soltas.md` used as context for how he works before creating or reorganizing network documentation. Treat it as an intake/source-of-truth note for equipment families, management networks, and terminology.

## Current organization pattern

Recommended folder structure:

```text
Base Linux/
├── 00 - Entrada/
│   └── Notas Soltas.md
├── 00 - Inicio/
│   └── Mapa da Base Linux.md
├── 01 - Inventario/
│   └── Equipamentos de Infraestrutura.md
├── 02 - Redes/
│   ├── Redes de Gerencia NT e DB.md
│   └── Mapa de Acesso por Perfil de Rede.md
├── 03 - Troubleshooting/
│   ├── Troubleshooting de Redes - Metodos.md
│   ├── Troubleshooting por Sintoma.md
│   └── Troubleshooting por Tipo de Equipamento.md
├── 04 - Wireshark/
│   └── Wireshark - Analise de Redes.md
└── 05 - Comandos/
    ├── Comandos Linux.md
    └── Comandos Rapidos de Rede.md
```

## User naming preference

Ryan prefers neutral names in generated artifacts/configuration. Do **not** use `Forum Telecom` as a profile, file, script, folder, or label unless he explicitly asks for it. Use neutral names such as:

- `Diagnostico Rede`
- `Base Linux`
- `Redes de Gerencia NT e DB`
- `Troubleshooting de Redes`

## Content style

Use practical Markdown notes with:

- clear headings;
- Obsidian wikilinks (`[[Note Name]]`);
- callouts like `[!info]`, `[!warning]`, `[!tip]`;
- fenced `bash`, `text`, or vendor CLI code blocks;
- quick tables for IPs, profiles, symptoms, and commands;
- checklists for troubleshooting.

Do not store passwords, SNMP communities, tokens, or raw backups in notes. Point the user to the password vault for secrets.

## Network facts from Notas Soltas

Equipment families Ryan uses:

- Cisco Switch
- TRENDnet Switch
- Planet Switch
- Ubiquiti antennas
- Intelbras cameras
- Bosch cameras
- Radwin TMU/TBS/HSU radios, point-to-point and multipoint

Management networks:

| Use | Local IP / route | Profile / interface notes |
|---|---|---|
| NT main room access | `10.148.8.252/24`, route `10.148.0.0/16` via `10.148.8.254` | `NT` on `enp2s0` |
| Radwin NT access | `10.148.100.252/24`, likely peer/gateway `10.148.100.254` | `RADIO` on `enp2s0`, usually down/no autoconnect |
| Switch NT access | `10.148.110.252/24`, likely peer/gateway `10.148.110.254` | `SWITCH` on `enp2s0`, usually down/no autoconnect |
| PTZ NT access | `10.148.3.252/24`, likely peer/gateway `10.148.3.254` | `PTZ` on `enp2s0`, usually down/no autoconnect |
| PTZ DB | `10.140.20.252/23`, VLAN 140 | `VLAN-140` on `enp2s0.140` |
| Switch DB | Notas Soltas said `10.130.20.242`; live NetworkManager previously showed `10.130.20.252/23` | `VLAN-130` on `enp2s0.130`; validate before relying on either IP |

NT = Rede de Equipamentos Não Tripulados. DB = rede da empresa gerenciadora. Ryan noted NT and DB are physically separate.

## Workflow for future updates

1. Read `Notas Soltas.md` and existing related notes first.
2. Preserve the intake note; add links from it to organized notes instead of deleting useful raw text.
3. Create or update class-level notes, not one tiny note per incident, unless the user asks for an incident log.
4. Cross-link notes from `Mapa da Base Linux.md`.
5. If live interface/profile facts are needed, inspect NetworkManager before writing IP/profile examples.
6. Prefer neutral artifact names.
