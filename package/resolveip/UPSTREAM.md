# resolveip source provenance

- Upstream repository: https://github.com/immortalwrt/immortalwrt
- Upstream release tag: `v24.10.7`
- Immutable release commit: `4d0b5cb709a111add123018c7ce4941997e78fec`
- GitHub reports the annotated release tag signature as valid.
- Original source path: `package/network/utils/resolveip/src/resolveip.c`
- Original recipe path: `package/network/utils/resolveip/Makefile`
- Upstream package license: GPL-2.0.

The C source in this directory is copied from the exact ImmortalWrt v24.10.7 release commit. The local Makefile preserves the upstream package name, release version, license and install path, and adds only an explicit local-source staging step so the package can be built inside the matching SDK. The official SDK does not expose `package/network/utils/resolveip/compile` as a make target.

No functional modifications to the upstream C source are intended.
