# Upstream source review

Checked on 2026-12-04.

## Kernel module

- Upstream: https://github.com/amnezia-vpn/amneziawg-linux-kernel-module
- Purpose: official AmneziaWG Linux kernel module.
- Repository visibility: public.
- GitHub popularity at review time: 569 stars, 146 forks.
- License stated by upstream: GPL-2.0.
- The upstream README documents building against a full kernel source tree; it does not provide an OpenWrt/ImmortalWrt package recipe by itself.

The project should package this source through the ImmortalWrt build system, not run the upstream generic `make install` instructions on the router.

## OpenWrt integration

The native OpenWrt setup consists of separate components:
- kernel module;
- userspace AWG tools;
- LuCI/netifd protocol integration.

Amnezia's OpenWrt documentation describes selecting the AmneziaWG protocol when creating a network interface. That protocol package is separate from the kernel module.

## Compatibility rule

The build pipeline must compare the exact `kernel` dependency from the generated IPK control metadata against the router's exact installed kernel package version. Architecture and kernel release string are additional checks, not substitutes for the ABI dependency.

## References

- Kernel module source: https://github.com/amnezia-vpn/amneziawg-linux-kernel-module
- Amnezia OpenWrt installation guide: https://docs.amnezia.org/documentation/instructions/openwrt-os-awg/
- Amnezia kernel module documentation: https://docs.amnezia.org/documentation/instructions/install-amneziawg-kernel-module-linux/
