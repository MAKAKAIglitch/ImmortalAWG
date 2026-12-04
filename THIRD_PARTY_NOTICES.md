# Third-party notices

The MIT license in the repository root applies only to original project-authored material where no different license or third-party copyright notice is present. It does not replace or override upstream licenses.

| Component | Origin / pinned source | License |
|---|---|---|
| AmneziaWG Linux kernel module | `amnezia-vpn/amneziawg-linux-kernel-module` at `63ed35de3d3f135b17e8eae0b84949e7700303be` | GPL-2.0 |
| AmneziaWG tools | `amnezia-vpn/amneziawg-tools` at `ee0f0a9aa34ff0a0da4b3433b9512781cfe02843` | GPL-2.0 |
| LuCI AmneziaWG protocol | `2Grey/awg-openwrt` recipe revision `7c92bf59fd028621adf0572415b91d532faed3c5`; upstream component from AmneziaWG/OpenWrt LuCI | Apache-2.0 |
| `luci-lib-uqr` | ImmortalWrt 24.10.7 SDK feeds | MIT |
| `resolveip` | ImmortalWrt `v24.10.7`, commit `4d0b5cb709a111add123018c7ce4941997e78fec`; local copy in `package/resolveip/` | GPL-2.0-only |
| Russian LuCI translation package | Built from the pinned LuCI AmneziaWG recipe when available | Apache-2.0 |

The `2Grey/awg-openwrt` repository does not declare a repository-level license at the reviewed revision. Its package recipes are fetched at a fixed commit during the build and are not copied into this repository. Do not treat the MIT license here as relicensing those recipes or their outputs.

The downloadable IPK bundle contains a mixture of components under their respective upstream licenses. Preserve the package metadata, copyright notices and license texts when redistributing it. The exact upstream revisions and review notes are recorded in `docs/upstream-review.md` and `package/resolveip/UPSTREAM.md`.
