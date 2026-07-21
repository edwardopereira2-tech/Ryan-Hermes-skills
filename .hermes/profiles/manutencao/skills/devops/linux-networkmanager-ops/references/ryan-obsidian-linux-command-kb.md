# Ryan's Obsidian Linux command knowledge base

Use this reference when Ryan asks to build or maintain his offline Linux/network command notes in Obsidian.

## Vault/location used in this session

Ryan moved his Linux command document into an Obsidian vault/folder at:

```text
/home/ryan/Área de trabalho/Base Linux/
```

The preferred note file created for Obsidian was:

```text
/home/ryan/Área de trabalho/Base Linux/Comandos Linux.md
```

The old plain file existed as:

```text
/home/ryan/Área de trabalho/Base Linux/Comandos Linux
```

Keep the `.md` version as the main Obsidian note because Obsidian renders Markdown with code highlighting.

## Formatting pattern Ryan liked/asked for

For offline command notes:

- use Markdown `.md` files;
- organize by numbered sections and clear headings;
- wrap commands in fenced `bash` blocks;
- use Obsidian callouts for cautions and tips:

```markdown
> [!warning] Atenção
> Antes de derrubar uma conexão, confira se ela não é sua internet ou acesso remoto.
```

- include examples from Ryan's actual environment when useful;
- include a current interface/profile map near the top of the note;
- include quick summary tables at the end for fast offline lookup;
- use Obsidian wikilinks between related notes;
- keep generated names neutral and task-focused. Do **not** use “Forum Telecom” in note titles, filenames, Wireshark profile names, scripts, or labels unless Ryan explicitly asks.

For Wireshark/network troubleshooting documentation, good note names are:

```text
Wireshark - Analise de Redes.md
Troubleshooting de Redes - Metodos.md
```

Include practical sections for capture/display filters, OSI-layer troubleshooting, ping/MTR/tracepath, `curl -w`, TCP retransmissions, ARP/IP duplicate diagnosis, MAC flapping, loops/broadcast storms, DNS, DHCP, VLAN, MTU, iperf, firewall/NAT, and per-symptom checklists.

## Current profile/name mapping captured

When updating Ryan's note, inspect live state first; as of this session the important names were:

| Uso | Interface | Perfil NetworkManager | IP/configuração | Status esperado |
|---|---|---|---|---|
| Internet cabeada/USB | `enx00e04c680639` | `Internet` | DHCP, observed `192.168.148.32/24` | UP |
| Wi-Fi | `wlp3s0` | `CBM-Dispositivos` | DHCP, observed `172.16.25.12/23` | UP |
| Rede NT / gerência 10.148 | `enp2s0` | `NT` | `10.148.8.252/24`, route `10.148.0.0/16 via 10.148.8.254` | UP |
| VLAN 130 | `enp2s0.130` | `VLAN-130` | `10.130.20.252/23` | UP |
| VLAN 140 | `enp2s0.140` | `VLAN-140` | `10.140.20.252/23` | UP |
| Rádio | `enp2s0` | `RADIO` | `10.148.100.252/24` | DOWN / autoconnect no |
| Switch | `enp2s0` | `SWITCH` | `10.148.110.252/24` | DOWN / autoconnect no |
| PTZ/câmera | `enp2s0` | `PTZ` | `10.148.3.252/24` | DOWN / autoconnect no |

Important correction: Ryan's note once used IP-like profile names (`10.148.100`, `10.148.110`, `10.148.3`), but the current profile names are `RADIO`, `SWITCH`, and `PTZ`. Update commands to use the current profile names after live inspection:

```bash
nmcli connection up "RADIO"
nmcli connection down "RADIO"

nmcli connection up "SWITCH"
nmcli connection down "SWITCH"

nmcli connection up "PTZ"
nmcli connection down "PTZ"
```

## Content Ryan wanted preserved

Ryan's core command set includes:

```bash
# Deixar conexão UP
nmcli connection up "NOME DA REDE"

# Deixar conexão DOWN
nmcli connection down "NOME DA REDE"

# Status das interfaces/dispositivos
nmcli device status

# Mostrar todas as conexões salvas
nmcli connection show

# Mostrar IPs resumidos
ip -br addr

# Adicionar IP temporário na placa
sudo ip addr add 10.148.8.252/24 dev enp2s0

# Remover IP temporário da placa
sudo ip addr del 10.148.8.252/24 dev enp2s0
```

## Explanation to include for temporary IPs

`sudo ip addr add 10.148.8.252/24 dev enp2s0` adds an IP only to the current live interface state. It is useful for quick testing, emergency access, diagnostics, or validating a network before making persistent NetworkManager changes. It may disappear after reboot, NetworkManager restart, or interface reconnection.

For persistent config, prefer:

```bash
nmcli connection modify "NT" ipv4.method manual ipv4.addresses 10.148.8.252/24
nmcli connection modify "NT" ipv4.never-default yes
nmcli connection modify "NT" ipv4.routes "10.148.0.0/16 10.148.8.254"
nmcli connection up "NT"
```
