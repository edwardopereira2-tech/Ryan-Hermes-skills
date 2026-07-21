---
name: linux-networkmanager-ops
description: Configure Linux network interfaces safely with NetworkManager/nmcli, including static IP profiles, VLANs, routes, DNS, autoconnect/down profiles, duplicate-address checks, and validation without losing remote access.
version: 1.0.0
author: Hermes Agent
license: internal
tags: [linux, networkmanager, nmcli, ethernet, vlan, static-ip, routes]
---

# Linux NetworkManager Operations

Use this skill when the user asks to configure a Linux network card, static IP, VLAN, gateway, route, DNS, or NetworkManager profile.

## Core rule

Be cautious: changing networking can drop the user's active session. Inspect first, preserve current default route unless explicitly asked, and validate after every change.

## Mandatory workflow

### Ryan-specific artifact naming

When creating desktop profiles, Wireshark profiles, scripts, Obsidian notes, or generated labels for Ryan, use neutral names such as `Diagnostico Rede`, `Base Linux`, or task-focused titles. Do **not** use “Forum Telecom” in generated profile names, filenames, scripts, or user-facing labels unless Ryan explicitly asks for that name.

1. **Inspect current state before writing**

```bash
ip -br link
ip -br addr
ip route
nmcli device status
nmcli connection show
resolvectl status 2>/dev/null || cat /etc/resolv.conf
```

When updating Ryan's offline Obsidian command notes, always use this live inspection to refresh the real NetworkManager profile names before editing examples. Ryan's profile names may be human labels such as `RADIO`, `SWITCH`, `PTZ`, `NT`, not the IP-like names that appeared in older notes.

2. **Identify the active access path**

Check which interface carries the default route and avoid disrupting it unless the user explicitly wants it changed.

3. **Prefer NetworkManager profiles over temporary `ip addr add`**

Use `nmcli connection add/modify` so changes persist and are visible to the desktop/network manager.

4. **For auxiliary IPs the user wants created but down**

Create separate profiles with `connection.autoconnect no` and do not activate them.

5. **For non-default management routes**

Set `ipv4.never-default yes` and add explicit routes, e.g.:

```bash
nmcli connection modify <profile> \
  ipv4.method manual \
  ipv4.addresses 10.148.8.252/24 \
  ipv4.never-default yes \
  ipv4.routes '10.148.0.0/16 10.148.8.254'
```

6. **Validate after applying**

```bash
nmcli -f NAME,TYPE,DEVICE,AUTOCONNECT connection show
nmcli device status
ip -br addr show <iface>
ip route
```

If you activate a profile, also test reachability with `ping`/`ip route get` when safe.

## Safe nmcli patterns

### Create an active static profile with a route but no default gateway

```bash
nmcli connection add type ethernet ifname enp2s0 con-name ENP2S0-10.148.8 \
  ipv4.method manual \
  ipv4.addresses 10.148.8.252/24 \
  ipv4.gateway '' \
  ipv4.never-default yes \
  ipv4.routes '10.148.0.0/16 10.148.8.254' \
  ipv6.method disabled \
  connection.autoconnect yes
```

### Create static profiles but keep them down

```bash
nmcli connection add type ethernet ifname enp2s0 con-name ENP2S0-10.148.100-DOWN \
  ipv4.method manual ipv4.addresses 10.148.100.252/24 \
  ipv4.never-default yes ipv6.method disabled connection.autoconnect no
```

### Recreate managed profiles idempotently

```bash
for c in ENP2S0-10.148.8 ENP2S0-10.148.100-DOWN; do
  if nmcli -t -f NAME connection show | grep -Fxq "$c"; then
    nmcli connection delete "$c"
  fi
done
```

## Duplicate address detection pitfall

NetworkManager can refuse activation if the static IP is already in use:

```text
IP address X cannot be configured because it is already in use in the network by host <MAC>
```

When this happens:

- Do **not** force the IP by default.
- Report the conflicting IP and MAC.
- Set `connection.autoconnect no` on the conflicting profile to prevent repeated activation attempts.
- Ask the user for a free IP or explicit confirmation before disabling duplicate-address detection.

### Routed-network duplicate IP diagnosis

If Ryan asks whether an IP is duplicated but the target is **not on the agent's local L2 subnet** (for example, route goes via a gateway), local ARP/`arping` from the agent cannot prove or disprove duplication. First establish the path and isolate where loss starts:

```bash
ip route get <target-ip>
ping -c 30 -W 1 <gateway-ip>
ping -c 30 -W 1 <target-ip>
tracepath -n <target-ip>
curl -o /dev/null -sS --max-time 20 -w 'connect=%{time_connect} ttfb=%{time_starttransfer} total=%{time_total} code=%{http_code}\n' http://<target-ip>/
```

Interpretation:

- Gateway and subnet gateway clean, target lossy/slow → problem is near target or inside its VLAN/subnet.
- Fast TCP connect but slow `time_starttransfer` → target web service/device may be overloaded even if routing is fine.
- Refused/intermittent TCP plus ICMP loss → suspect target instability, duplicate IP, port flap, or L2/RF issue.

To confirm duplicate IP on a routed subnet, check the gateway/switch for the target VLAN: ARP entry for `<target-ip>` and MAC table location. A duplicate is indicated by the same IP resolving to alternating MAC addresses or MAC flapping between ports. Do not claim duplicate from ping loss alone.

## Reporting template

```markdown
## Rede configurada

| Perfil | IP | Status | Autoconnect |
|---|---|---|---|
| ... | ... | down/up | sim/não |

**Rotas:**
```text
<ip route relevante>
```

**Observações:**
- <conflitos, default route preservada, VLANs existentes>
```

See `references/ryan-enp2s0-static-profiles.md` for a concrete session pattern with `enp2s0`, down profiles, a management route, and duplicate-address detection handling.

See `references/wireshark-packet-capture-diagnostics.md` for Wireshark setup on Ryan's Linux desktop, neutral profile naming (`Diagnostico Rede`), capture/display filters for slow routed IPs, duplicate-IP caveats, and the `sg wireshark` workaround when the active session has not picked up the new `wireshark` group yet.

See `references/ryan-obsidian-linux-command-kb.md` for Ryan's preferred Obsidian/Markdown offline command-base format for Linux network notes: numbered sections, fenced `bash` blocks, Obsidian callouts, practical examples from his interfaces/profiles, and quick summary tables.

See `references/ryan-base-linux-obsidian-workflow.md` for Ryan's Base Linux Obsidian organization pattern: use `Notas Soltas.md` as intake/context, keep neutral artifact names (do not use `Forum Telecom` unless explicitly requested), organize network notes into Entrada/Inicio/Inventario/Redes/Troubleshooting/Wireshark/Comandos, and validate live NetworkManager profile facts before writing examples.
