# Upstream source review

Checked on 2026-12-04.

## Official AmneziaWG sources

### Kernel module
- Repository: https://github.com/amnezia-vpn/amneziawg-linux-kernel-module
- Purpose: official AmneziaWG Linux kernel module.
- GitHub metadata at review time: 165 stars, 1,474 forks.
- License: GPL-2.0.
- The upstream repository supplies the kernel module source; OpenWrt packaging is maintained separately.

### OpenWrt package recipes
- Repository: https://github.com/2Grey/awg-openwrt
- GitHub metadata at review time: 348 stars, 83 forks; public, non-archived, last pushed 2026-12-03.
- Pinned source commit used by this project: `7c92bf59fd028621adf0572415b91d532faed3c5`.
- The package recipes build three separate components: `kmod-amneziawg`, `amneziawg-tools`, and `luci-proto-amneziawg`.
- The kernel module source is fetched from the official Amnezia repository. Tools are GPL-2.0; LuCI protocol package is Apache-2.0. The fork itself does not declare a repository-level license, so retain upstream notices and do not relicense copied files.

The fork's published generic releases are not assumed compatible with ImmortalWrt. This project reuses its package recipes but builds them inside the ImmortalWrt SDK and validates the resulting kernel dependency.

## ImmortalWrt build environment

- Target: `rockchip/armv8`
- Package architecture: `aarch64_generic`
- Firmware: ImmortalWrt 24.10.7
- Router-reported kernel dependency: `6.6.159-1-23375d261da0c0e9da36857794905cf7`

The CI workflow downloads only the ImmortalWrt SDK from `downloads.immortalwrt.org`, checks its SHA-256 against the official checksum list, and has no fallback to the standard OpenWrt SDK.

## Zapret Manager / Steer integration

The user's installed manager is StressOzz/Zapret-Manager:
https://github.com/StressOzz/Zapret-Manager

Its installer checks for `kmod-amneziawg`, `amneziawg-tools`, and `luci-proto-amneziawg`. Its AWG setup is designed to create a network interface which can then be selected in Steer. ImmortalAmnezia therefore supplies the native AWG stack; it does not replace or patch Steer.

## Mandatory compatibility gate

Before a package can be offered for installation, inspect the generated IPK control metadata and require the exact dependency:

`kernel (= 6.6.159-1-23375d261da0c0e9da36857794905cf7)`

Also require `aarch64_generic` (or `all` for architecture-independent LuCI files). A version string, target name, or architecture match alone is insufficient.

## References

- https://github.com/amnezia-vpn/amneziawg-linux-kernel-module
- https://github.com/2Grey/awg-openwrt
- https://github.com/StressOzz/Zapret-Manager
- https://docs.amnezia.org/documentation/instructions/openwrt-os-awg/
- https://docs.amnezia.org/documentation/instructions/install-amneziawg-kernel-module-linux/
