#!/usr/bin/env python3
"""Verify IPK control metadata without installing or executing package contents."""
from __future__ import annotations

import argparse
import io
import re
import tarfile
from pathlib import Path


def ar_members(data: bytes):
    if not data.startswith(b"!<arch>\n"):
        raise ValueError("Not an ar archive (invalid IPK)")
    pos = 8
    while pos < len(data):
        header = data[pos:pos + 60]
        if len(header) != 60 or header[58:60] != b"`\n":
            raise ValueError("Malformed ar member header")
        name = header[:16].decode("ascii", "replace").strip().rstrip("/")
        size = int(header[48:58].decode("ascii").strip())
        start = pos + 60
        payload = data[start:start + size]
        if len(payload) != size:
            raise ValueError("Truncated ar member")
        yield name, payload
        pos = start + size + (size % 2)


def control_archives(data: bytes):
    """Yield control.tar payloads from both legacy ar and tar-based IPKs."""
    if data.startswith(b"!<arch>\n"):
        for name, payload in ar_members(data):
            if name.startswith("control.tar"):
                yield payload
        return

    # Newer OpenWrt package builders may wrap debian-binary,
    # control.tar.* and data.tar.* in an outer tar archive.
    try:
        with tarfile.open(fileobj=io.BytesIO(data), mode="r:*") as outer:
            for member in outer.getmembers():
                if member.isfile() and member.name.rsplit("/", 1)[-1].startswith("control.tar"):
                    raw = outer.extractfile(member)
                    if raw is not None:
                        yield raw.read()
    except tarfile.TarError as exc:
        raise ValueError("Unsupported IPK container (not ar or tar)") from exc


def control_fields(ipk: Path) -> dict[str, str]:
    data = ipk.read_bytes()
    for payload in control_archives(data):
        with tarfile.open(fileobj=io.BytesIO(payload), mode="r:*") as archive:
            member = next((m for m in archive.getmembers()
                           if m.name.lstrip("./") == "control"), None)
            if member is None:
                continue
            raw = archive.extractfile(member)
            if raw is None:
                continue
            fields: dict[str, str] = {}
            current = None
            for line in raw.read().decode("utf-8", "replace").splitlines():
                if line[:1].isspace() and current:
                    fields[current] += " " + line.strip()
                elif ":" in line:
                    key, value = line.split(":", 1)
                    current = key
                    fields[key] = value.strip()
            return fields
    raise ValueError(f"{ipk.name}: control file not found")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--directory", type=Path, required=True)
    parser.add_argument("--kernel-abi", required=True)
    parser.add_argument("--architecture", default="aarch64_generic")
    args = parser.parse_args()

    expected = {
        "kmod-amneziawg": "kernel module",
        "amneziawg-tools": "userspace tools",
        "luci-proto-amneziawg": "LuCI/netifd protocol",
        "luci-lib-uqr": "LuCI QR library dependency",
        "resolveip": "DNS resolver dependency",
    }
    optional = {"luci-i18n-amneziawg-ru"}
    found: dict[str, Path] = {}
    for ipk in sorted(args.directory.glob("*.ipk")):
        fields = control_fields(ipk)
        package = fields.get("Package", "")
        if package not in expected and package not in optional:
            continue
        if package in found:
            raise SystemExit(f"Duplicate package: {package}")
        if fields.get("Architecture") not in (args.architecture, "all"):
            raise SystemExit(
                f"{package}: wrong architecture {fields.get('Architecture')!r}"
            )
        depends = fields.get("Depends", "")
        if package == "luci-proto-amneziawg":
            dependency_names = {
                item.strip().split()[0].split("(")[0]
                for item in depends.split(",")
                if item.strip()
            }
            required_luci_dependencies = {"luci-lib-uqr", "resolveip"}
            missing_luci_dependencies = required_luci_dependencies - dependency_names
            if missing_luci_dependencies:
                raise SystemExit(
                    "luci-proto-amneziawg metadata is missing dependencies: "
                    + ", ".join(sorted(missing_luci_dependencies))
                )
        if package == "kmod-amneziawg":
            exact = re.compile(
                r"kernel\s*\(\s*=\s*" + re.escape(args.kernel_abi) + r"\s*\)"
            )
            if not exact.search(depends):
                raise SystemExit(
                    f"ABI MISMATCH: {package} Depends={depends!r}; "
                    f"expected kernel (= {args.kernel_abi})"
                )
        found[package] = ipk
        print(f"OK: {package} | Architecture={fields.get('Architecture')} | {ipk.name}")
        if package == "kmod-amneziawg":
            print(f"OK: exact kernel ABI {args.kernel_abi}")

    missing = set(expected) - set(found)
    if missing:
        raise SystemExit("Missing required packages: " + ", ".join(sorted(missing)))
    for package in sorted(optional):
        if package in found:
            print(f"OK: optional package {package}")
        else:
            print(f"INFO: optional package {package} was not produced")
    print("All required IPK metadata checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
