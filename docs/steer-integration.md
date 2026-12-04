# Steer integration through Zapret Manager

## Confirmed support in Zapret Manager

Steer is provided and managed by **StressOzz/Zapret-Manager**:
https://github.com/StressOzz/Zapret-Manager

The current Zapret Manager backend explicitly supports an existing AmneziaWG interface as Steer's external tunnel:

- The `steer_action warp_iface <interface>` action accepts an interface only when `network.<interface>.proto=amneziawg`.
- `do_steer_warp_iface` sets the Steer tunnel mode to `iface:<interface>`, brings the existing AWG tunnel into use, and routes selected Steer services through it.
- The UI labels this mode **«Интерфейс AmneziaWG»** and explains that the interface remains managed on the AmneziaWG tab; Steer does not delete or rewrite its configuration when switching modes.
- The AWG interface is not created by Steer. It must first exist in netifd/UCI.

This is the integration supported by this project. Do not patch or replace Steer.

## Packages required by Zapret Manager

The manager checks for:
- `kmod-amneziawg`
- `amneziawg-tools`
- `luci-proto-amneziawg`

It may also offer the optional Russian translation package `luci-i18n-amneziawg-ru`.

The backend's `_st_install_awg` routine returns immediately when the kernel module is loaded, the `awg` command exists, and the netifd protocol file is present. If the required stack is missing, it attempts to download packages from its configured standard OpenWrt release mirrors. ImmortalAmnezia must therefore install the complete native stack first, so Steer can use it without attempting an incompatible standard-OpenWrt kmod download.

## Expected user workflow

1. Install the ABI-matched `kmod-amneziawg`, `amneziawg-tools`, and `luci-proto-amneziawg` packages.
2. Load the native module and confirm `awg` works.
3. In Zapret Manager → AmneziaWG, create the AWG interface and load the required `.conf` file.
4. In Zapret Manager → Steer → WARP, choose **«Интерфейс AmneziaWG»** and select the interface created in the AmneziaWG tab.
5. Select the services that should pass through Steer. Steer routes those services through the selected AWG interface.
6. Verify that the AWG interface stays managed by the AmneziaWG page and that Steer does not recreate or delete it.

## Non-goals

- Do not implement another Steer UI or a new routing manager.
- Do not patch or replace Steer.
- Do not overwrite existing Steer sections or service selections.
- Do not delete or recreate an AWG interface managed by Zapret Manager's AmneziaWG page.
- Do not modify Zapret Manager backups, DNS, firewall or unrelated settings.

## Validation checklist

- [ ] The generated kernel module's exact `kernel (= ...)` dependency equals the router's installed kernel package version.
- [x] `modprobe amneziawg` succeeds and the module is listed by `lsmod` on the validated NanoPi R3S target.
- [ ] `awg version` and `awg show` work.
- [x] The `amneziawg` netifd protocol handler is exposed through `ubus` on the validated target.
- [ ] Zapret Manager recognizes all three required packages as installed.
- [ ] Zapret Manager's AmneziaWG page can create and start an AWG interface.
- [ ] Steer's **«Интерфейс AmneziaWG»** mode accepts that interface.
- [x] Steer diagnostics confirmed WARP traffic flow, three connected WARP tunnels, and NAT on the validated target.
- [ ] Existing Steer configuration and Zapret Manager settings remain unchanged.

## Source locations checked

- https://github.com/StressOzz/Zapret-Manager/blob/main/Zapret-Manager.sh
- https://github.com/StressOzz/Zapret-Manager/blob/main/ZapretManager_LuCI.sh
- https://github.com/2Grey/awg-openwrt
