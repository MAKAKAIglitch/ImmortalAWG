# Steer integration

## Goal

Steer must be able to use an AmneziaWG interface as an ordinary VPN egress/tunnel. The project must not replace Steer, rewrite its configuration, or introduce a second routing manager.

## Expected runtime contract

1. The kernel module loads successfully and registers the AmneziaWG link type.
2. The AWG tools and netifd protocol handler are installed as a compatible set.
3. The user can create an interface such as `awg0` through the normal OpenWrt network interface system.
4. The interface appears in the system's network status and is reported as an available tunnel to Steer.
5. Steer can select that interface using its existing tunnel-selection mechanism.
6. Starting/stopping the AWG interface does not overwrite unrelated Steer, firewall, DNS, or Zapret Manager settings.

## Important distinction

The LuCI protocol package only makes the interface configurable in LuCI/netifd. It does not automatically add AWG support to every third-party routing manager. Steer compatibility must be verified against the actual Steer version and its tunnel discovery/selection implementation.

## Validation checklist

- [ ] `ip link` shows the AWG interface after it is brought up.
- [ ] `wg show` or `awg show` reports the expected peer state.
- [ ] netifd reports the interface as up.
- [ ] Steer's own UI/CLI lists the AWG interface as a selectable tunnel.
- [ ] A test client routed by Steer uses the AWG egress.
- [ ] Stopping AWG causes Steer to handle the unavailable tunnel according to its existing behavior.
- [ ] Existing Steer and Zapret Manager settings remain unchanged.

## Information needed to implement the exact adapter

Record the exact Steer project URL and installed package version. Then inspect its source/configuration to determine whether it discovers tunnels through netifd, UCI, interface names, ubus, or a fixed protocol allow-list. Do not guess or patch Steer until that is confirmed.
