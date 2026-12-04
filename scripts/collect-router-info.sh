#!/bin/sh
# Read-only diagnostic collector for ImmortalAmnezia.
# Does not print network credentials, UCI configs, public IPs, hostnames or MAC addresses.
set -eu

section() {
    printf '\n===== %s =====\n' "$1"
}

section "Firmware"
if [ -r /etc/openwrt_release ]; then
    # Only non-identifying release/build fields.
    grep -E '^(DISTRIB_ID|DISTRIB_RELEASE|DISTRIB_REVISION|DISTRIB_TARGET|DISTRIB_ARCH|DISTRIB_TAINTS)=' /etc/openwrt_release || true
else
    echo "/etc/openwrt_release not found"
fi

section "Kernel"
uname -r
if command -v opkg >/dev/null 2>&1; then
    opkg status kernel 2>/dev/null | grep -E '^(Package|Version|Architecture|Status):' || true
elif command -v apk >/dev/null 2>&1; then
    apk info -a kernel 2>/dev/null | head -n 12 || true
fi

section "Package architectures"
if command -v opkg >/dev/null 2>&1; then
    opkg print-architecture 2>/dev/null || true
elif command -v apk >/dev/null 2>&1; then
    apk --print-arch 2>/dev/null || true
fi

section "Relevant installed packages"
if command -v opkg >/dev/null 2>&1; then
    opkg list-installed 2>/dev/null | grep -Ei '(^|[- ])(amneziawg|awg|wireguard|steer|luci-proto)' || true
elif command -v apk >/dev/null 2>&1; then
    apk info 2>/dev/null | grep -Ei '(amneziawg|awg|wireguard|steer|luci-proto)' || true
fi

section "Steer executable/service discovery"
for cmd in steer steerctl; do
    if command -v "$cmd" >/dev/null 2>&1; then
        command -v "$cmd"
    fi
done
if [ -d /etc/init.d ]; then
    find /etc/init.d -maxdepth 1 -type f -iname '*steer*' -print 2>/dev/null || true
fi

section "Kernel module state"
if command -v lsmod >/dev/null 2>&1; then
    lsmod | grep -Ei '(amnezia|wireguard)' || true
fi
if [ -d /lib/modules/"$(uname -r)" ]; then
    find /lib/modules/"$(uname -r)" -type f \( -iname '*amnezia*' -o -iname '*wireguard*' \) -print 2>/dev/null || true
fi

section "End"
echo "Diagnostic only: no settings were changed."
