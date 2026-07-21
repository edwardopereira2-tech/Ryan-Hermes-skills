# Ryan enp2s0 static profile pattern

This reference captures a reusable NetworkManager pattern from Ryan's Linux workstation.

## Context

Observed interfaces included:

- `wlp3s0` with Wi-Fi/default-route connectivity.
- `enp2s0` as physical Ethernet with VLAN subinterfaces.
- Existing VLAN profiles:
  - `VLAN-130` on `enp2s0.130`, IP `10.130.20.252/23`.
  - `VLAN-140` on `enp2s0.140`, IP `10.140.20.252/23`.

The user requested static profiles on the base interface `enp2s0`:

- `10.148.100.252/24` created but left down.
- `10.148.110.252/24` created but left down.
- `10.148.3.252/24` created but left down.
- `10.148.8.252/24` with route `10.148.0.0/16 via 10.148.8.254`.

## Applied profile pattern

Create inactive profiles with autoconnect disabled:

```bash
nmcli connection add type ethernet ifname enp2s0 con-name ENP2S0-10.148.100-DOWN \
  ipv4.method manual ipv4.addresses 10.148.100.252/24 \
  ipv4.never-default yes ipv6.method disabled connection.autoconnect no
```

Create the routed management profile without a default route:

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

## Duplicate IP outcome

Activation of `10.148.8.252/24` failed because NetworkManager detected the IP already in use:

```text
IP address 10.148.8.252 cannot be configured because it is already in use in the network by host 4C:BC:48:E7:7D:E6
```

Correct response pattern:

1. Do not force the IP silently.
2. Keep/create the profile but set `connection.autoconnect no`.
3. Report the conflicting MAC to the user.
4. Ask for a free IP or explicit confirmation to override duplicate-address detection.

Command used to stop repeated attempts:

```bash
nmcli connection modify ENP2S0-10.148.8 connection.autoconnect no
```

## Validation commands

```bash
nmcli -f NAME,TYPE,DEVICE,AUTOCONNECT connection show | grep -E 'ENP2S0|NAME'
for c in ENP2S0-10.148.8 ENP2S0-10.148.100-DOWN ENP2S0-10.148.110-DOWN ENP2S0-10.148.3-DOWN; do
  echo "[$c]"
  nmcli -g ipv4.addresses,ipv4.routes,connection.autoconnect connection show "$c"
done
nmcli device status
ip -br addr show enp2s0
ip route | grep '^10\.148' || true
```
