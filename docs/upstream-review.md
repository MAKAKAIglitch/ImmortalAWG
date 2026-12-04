# Upstream source review

Checked on 2026-12-04.

## Official AmneziaWG sources

### Kernel module
- Repository: https://github.com/amnezia-vpn/amneziawg-linux-kernel-module
- Purpose: AmneziaWG Linux kernel module.
- GitHub metadata at review time: 570 stars, 146 forks; public, non-archived.
- License: GPL-2.0.
- Source tag used by the package recipe: `v3.1.20261113-02`.
- Resolved immutable source commit: `63ed35de3d3f135b17e8eae0b84949e7700303be`.

### Userspace tools
- Repository: https://github.com/amnezia-vpn/amneziawg-tools
- Purpose: `awg` command, netifd protocol helper and watchdog.
- GitHub metadata at review time: 315 stars, 91 forks; public, non-archived.
- License: GPL-2.0.
- Source tag used by the package recipe: `v3.1.20260812`.
- Resolved immutable source commit: `ee0f0a9aa34ff0a0da4b3433b9512781cfe02843`.

The two source tags were resolved through the GitHub refs API. The CI replaces the tag references in the pinned package recipes with these exact commit hashes before building, so package source downloads do not rely on a movable tag.

## OpenWrt package recipes

- Repository: https://github.com/2Grey/awg-openwrt
- GitHub metadata at review time: 348 stars, 83 forks; public, non-archived; last pushed 2026-12-03.
- Pinned package-recipe commit: `7c92bf59fd028621adf0572415b91d532faed3c5`.
- The commit is not signed by GitHub's verified-signature mechanism. The project pins its full SHA and separately pins the two upstream Amnezia source commits above.
- The pinned AWG package recipes build three components: `kmod-amneziawg`, `amneziawg-tools`, and `luci-proto-amneziawg`. The build also bundles `luci-lib-uqr` (MIT, LuCI feed) and `resolveip` (GPL-2.0, ImmortalWrt base tree) from the exact SDK/feed revisions because they are declared runtime dependencies of `luci-proto-amneziawg`.
- The LuCI package contains Russian PO translations; the build optionally captures `luci-i18n-amneziawg-ru`.
- The fork has no repository-level license declaration. Keep the upstream license notices; do not relicense copied files.

The fork's published generic releases are not assumed compatible with ImmortalWrt. This project reuses the package recipes but builds them inside the exact ImmortalWrt release SDK and checks the resulting kernel dependency.

## ImmortalWrt build environment

- Target: `rockchip/armv8`
- Package architecture: `aarch64_generic`
- Firmware: ImmortalWrt 24.10.7
- Expected `kernel` package version from the official 24.10.7 SDK: `6.6.159~23375d261da0c0e9da36857794905cf7-r1`.
- The similar string `6.6.159-1-23375d261da0c0e9da36857794905cf7` is the kmods feed directory key, not the `Depends: kernel (= ...)` version.
- Official release SDK and build configuration are fetched from `downloads.immortalwrt.org/releases/24.10.7/targets/rockchip/armv8/`.
- CI verifies SHA-256 for the SDK, `config.buildinfo`, and `feeds.buildinfo`; feed revisions are pinned from the release's own feed manifest.

## resolveip package

- Upstream repository: https://github.com/immortalwrt/immortalwrt
- Release tag: `v24.10.7`
- Immutable commit: `4d0b5cb709a111add123018c7ce4941997e78fec`
- The annotated tag signature is reported valid by GitHub.
- Source path: `package/network/utils/resolveip/src/resolveip.c`
- License: GPL-2.0.
- The SDK does not expose the original `package/network/utils/resolveip/compile` target. ImmortalAmnezia therefore vendors the C source from the exact release commit and uses a small local package recipe to stage and compile it inside the same SDK. The C source is kept unchanged.

## Zapret Manager / Steer integration

The user's installed manager is StressOzz/Zapret-Manager:
https://github.com/StressOzz/Zapret-Manager

Its backend accepts an existing interface whose UCI protocol is `amneziawg` through Steer's `warp_iface` mode. ImmortalAmnezia therefore supplies the native AWG stack; it does not replace or patch Steer.

## Mandatory compatibility gate

Before a package can be offered for installation, inspect the generated IPK control metadata and require the exact dependency:

`kernel (= 6.6.159~23375d261da0c0e9da36857794905cf7-r1)`

Also require `aarch64_generic` (or `all` for architecture-independent LuCI files), and include both `luci-lib-uqr` and `resolveip` in the bundle. The expected version must be cross-checked against the router `Version` field from `opkg status kernel`; do not use the kmods directory key as the package dependency. A kernel release number, target name, or architecture match alone is insufficient.

## References

- ImmortalWrt 24.10 kernel dependency formula (`include/kernel.mk`): https://github.com/immortalwrt/immortalwrt/blob/openwrt-24.10/include/kernel.mk

- https://github.com/amnezia-vpn/amneziawg-linux-kernel-module
- https://github.com/amnezia-vpn/amneziawg-tools
- https://github.com/2Grey/awg-openwrt
- https://github.com/StressOzz/Zapret-Manager
- https://docs.amnezia.org/documentation/instructions/openwrt-os-awg/
- https://docs.amnezia.org/documentation/instructions/install-amneziawg-kernel-module-linux/
