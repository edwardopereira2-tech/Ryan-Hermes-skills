# Wireshark packet-capture diagnostics for routed IP slowness/duplicate-IP checks

Use when Ryan wants Wireshark configured to diagnose a slow IP, possible duplicate address, TCP retransmissions, or HTTP delays from his Linux desktop.

## Naming preference

Use neutral artifact names such as `Diagnostico Rede`, `wireshark-setup-rede.sh`, or `Captura Rede`. Do **not** use company/customer names in Wireshark profiles, scripts, labels, or generated files unless Ryan explicitly asks.

## Determine the right interface and capture filter

First find the route to the target:

```bash
ip route get <target-ip>
ip -br addr
```

For the observed case `10.148.3.109`, the path was:

```text
10.148.3.109 via 10.148.8.254 dev enp2s0 src 10.148.8.252
```

Use the routed interface (`enp2s0` here) and a capture filter that includes the target and gateway:

```bash
host 10.148.3.109 or host 10.148.8.254
```

Useful capture filters:

```text
host <target-ip>
host <target-ip> or host <gateway-ip>
host <target-ip> and tcp port 80
arp
arp and host <target-ip>     # only useful if the target is on the same L2 segment
```

## Display filters to save in the Wireshark profile

```text
ip.addr == <target-ip>
ip.addr == <target-ip> && tcp.port == 80
tcp.analysis.retransmission || tcp.analysis.fast_retransmission || tcp.analysis.lost_segment || tcp.analysis.duplicate_ack
ip.addr == <target-ip> && (tcp.analysis.retransmission || tcp.analysis.fast_retransmission || tcp.analysis.lost_segment || tcp.analysis.duplicate_ack || tcp.analysis.zero_window)
arp.duplicate-address-detected || arp.duplicate-address-frame
arp && (arp.src.proto_ipv4 == <target-ip> || arp.dst.proto_ipv4 == <target-ip>)
ip.addr == <target-ip> && icmp
```

## Configure capture permissions on Ubuntu/Pop!_OS

Install and permit non-root capture:

```bash
sudo apt update
sudo DEBIAN_FRONTEND=noninteractive apt install -y wireshark tshark
sudo dpkg-reconfigure wireshark-common   # choose Yes/Sim for non-root capture
sudo usermod -aG wireshark "$USER"
sudo setcap cap_net_raw,cap_net_admin+eip /usr/bin/dumpcap
getcap /usr/bin/dumpcap
```

Expected:

```text
/usr/bin/dumpcap cap_net_admin,cap_net_raw=eip
```

Important: after `usermod -aG wireshark`, the currently logged-in desktop session may still not include the new group. `id` may omit `wireshark` even though `getent group wireshark` lists the user. A full logout/login or reboot fixes normal launching.

Quick verification without logout:

```bash
sg wireshark -c 'id; dumpcap -D | head'
```

If that works, permissions are correct and only the active session group list is stale.

## Launch Wireshark without logout on Wayland/COSMIC

When the desktop session has not been restarted yet, launch Wireshark inside the `wireshark` group with the graphical environment variables from the user session:

```bash
sg wireshark -c 'env \
  XDG_RUNTIME_DIR=/run/user/1000 \
  DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus \
  WAYLAND_DISPLAY=wayland-1 \
  QT_QPA_PLATFORM="wayland;xcb" \
  wireshark -C "Diagnostico Rede" -i enp2s0 -k -f "host 10.148.3.109 or host 10.148.8.254"'
```

If launching from a non-GUI shell without `WAYLAND_DISPLAY`/`DISPLAY`, Wireshark may fail with Qt errors such as “could not connect to display”. Borrow the env vars from a GUI process (`cosmic-comp`, Telegram, etc.) or ask Ryan to open it from the desktop after logout/login.

## Interpreting routed duplicate-IP checks

If the target is routed (different subnet), local ARP on Ryan's host will usually only show the gateway, not the target. Duplicate-IP confirmation must be done on the target VLAN/gateway/switch by checking ARP/MAC movement:

```rsc
/ip arp print detail where address=<target-ip>
/interface bridge host print where mac-address=<mac>
```

Wireshark on Ryan's routed host is still useful for TCP retransmissions, resets, HTTP response delay, ICMP loss, and whether slowness is before/after the gateway.

## Obsidian note outputs for this task class

When Ryan asks for Wireshark/network troubleshooting documentation, write practical offline Markdown notes in his local command knowledge base, using Obsidian wikilinks, numbered sections, callouts, tables, and fenced `bash` blocks. Keep generated note/script/profile names neutral.

Good note targets used in this class:

```text
/home/ryan/Área de trabalho/Base Linux/Wireshark - Analise de Redes.md
/home/ryan/Área de trabalho/Base Linux/Troubleshooting de Redes - Metodos.md
```

Cross-link from the existing Linux command note so Ryan can navigate from general Linux networking to packet capture and troubleshooting:

```markdown
[[Wireshark - Analise de Redes]]
[[Troubleshooting de Redes - Metodos]]
```

