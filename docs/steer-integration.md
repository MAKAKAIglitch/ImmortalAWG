# Steer integration through Zapret Manager

## Confirmed upstream

The user's Steer is installed and managed by **StressOzz/Zapret-Manager**:
https://github.com/StressOzz/Zapret-Manager

The Zapret Manager documentation describes Steer as supporting a ready-made AmneziaWG interface as a selectable tunnel. The manager has a separate AmneziaWG page where the AWG interface is created, repaired and managed; Steer routes selected services through that existing interface.

Therefore ImmortalAmnezia's primary responsibility is to provide a working native AmneziaWG stack on the user's exact ImmortalWrt kernel. Do not fork, replace, reinstall, or patch Steer unless source inspection and a reproducible test prove a missing compatibility requirement.

## Components expected by Zapret Manager

The upstream manager checks for these packages when deciding whether AmneziaWG is installed:

- `kmod-amneziawg`
- `amneziawg-tools`
- `luci-proto-amneziawg`

The manager also manages a separate AWG network interface in UCI (the upstream shell code checks `network.AWG`). The exact interface naming and configuration must be confirmed from the installed manager version before writing installation or migration scripts.

## Intended user workflow

1. Install the ABI-matched `kmod-amneziawg` package.
2. Install compatible `amneziawg-tools` and `luci-proto-amneziawg`.
3. Use Zapret Manager's existing AmneziaWG page to create and bring up the AWG interface.
4. Open Steer → Connection and select the existing AmneziaWG interface as the tunnel.
5. Verify a selected service is routed through AWG while unrelated traffic remains direct.

## Non-goals

- Do not implement another Steer UI.
- Do not replace Zapret Manager.
- Do not rewrite Steer routing rules or its configuration.
- Do not remove/recreate the user's existing Steer sections.
- Do not modify Zapret Manager backups, schedules, DNS, firewall or unrelated settings.
- Do not create a second AWG interface if the manager already owns one.

## Validation checklist

- [ ] The generated kernel module's exact `kernel (= ...)` dependency equals the router's installed kernel package version.
- [ ] `modprobe amneziawg` succeeds and the module is listed by `lsmod`.
- [ ] `awg version` and `awg show` work.
- [ ] Zapret Manager recognizes all three packages as installed.
- [ ] Zapret Manager's AmneziaWG page can create and start an AWG interface.
- [ ] The existing Steer UI lists that AWG interface as a selectable tunnel.
- [ ] A test service selected in Steer actually exits through AWG.
- [ ] Existing Steer configuration and Zapret Manager settings remain unchanged.

## Source references

- Zapret Manager: https://github.com/StressOzz/Zapret-Manager
- Its README describes Steer's AmneziaWG interface selection and the separate AmneziaWG management page.
- Its installer source checks for `amneziawg-tools`, `luci-proto-amneziawg`, and `kmod-amneziawg` as the installed AWG stack.
