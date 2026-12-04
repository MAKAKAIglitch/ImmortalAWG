#!/usr/bin/env python3
"""Offline tests for the IPK metadata/ABI gate."""
from __future__ import annotations

import io
import subprocess
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERIFIER = ROOT / "scripts" / "verify-ipk.py"
GOOD_ABI = "6.6.159~23375d261da0c0e9da36857794905cf7-r1"


def make_ipk(path: Path, package: str, architecture: str, depends: str) -> None:
    control = (
        f"Package: {package}\n"
        "Version: 1\n"
        f"Architecture: {architecture}\n"
        f"Depends: {depends}\n"
    ).encode()
    tar_buffer = io.BytesIO()
    with tarfile.open(fileobj=tar_buffer, mode="w:gz") as archive:
        info = tarfile.TarInfo("./control")
        info.size = len(control)
        archive.addfile(info, io.BytesIO(control))
    payload = tar_buffer.getvalue()
    name = b"control.tar.gz"
    header = (
        name.ljust(16)
        + b"0".ljust(12)
        + b"0".ljust(6)
        + b"0".ljust(6)
        + b"100644".ljust(8)
        + str(len(payload)).encode().ljust(10)
        + b"`\n"
    )
    path.write_bytes(b"!<arch>\n" + header + payload + (b"\n" if len(payload) % 2 else b""))


def make_tar_ipk(path: Path, package: str, architecture: str, depends: str) -> None:
    control = (
        f"Package: {package}\n"
        "Version: 1\n"
        f"Architecture: {architecture}\n"
        f"Depends: {depends}\n"
    ).encode()
    control_buffer = io.BytesIO()
    with tarfile.open(fileobj=control_buffer, mode="w:gz") as archive:
        info = tarfile.TarInfo("./control")
        info.size = len(control)
        archive.addfile(info, io.BytesIO(control))
    outer_buffer = io.BytesIO()
    with tarfile.open(fileobj=outer_buffer, mode="w:gz") as archive:
        for name, payload in (
            ("debian-binary", b"2.0\n"),
            ("control.tar.gz", control_buffer.getvalue()),
            ("data.tar.gz", b""),
        ):
            info = tarfile.TarInfo(name)
            info.size = len(payload)
            archive.addfile(info, io.BytesIO(payload))
    path.write_bytes(outer_buffer.getvalue())


class VerifyIpkTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.directory = Path(self.temp.name)
        make_ipk(self.directory / "kmod-amneziawg.ipk", "kmod-amneziawg",
                 "aarch64_generic", f"kernel (={GOOD_ABI})")
        make_ipk(self.directory / "amneziawg-tools.ipk", "amneziawg-tools",
                 "aarch64_generic", "kmod-amneziawg")
        make_ipk(self.directory / "luci-proto-amneziawg.ipk",
                 "luci-proto-amneziawg", "all",
                 "amneziawg-tools, luci-lib-uqr, resolveip")
        make_ipk(self.directory / "luci-lib-uqr.ipk", "luci-lib-uqr",
                 "all", "libc")
        make_ipk(self.directory / "resolveip.ipk", "resolveip",
                 "aarch64_generic", "libc")

    def tearDown(self) -> None:
        self.temp.cleanup()

    def run_verifier(self, abi: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(VERIFIER), "--directory", str(self.directory),
             "--kernel-abi", abi, "--architecture", "aarch64_generic"],
            check=False, capture_output=True, text=True,
        )

    def test_resolveip_source_is_pinned_to_immortalwrt_release(self) -> None:
        recipe = (ROOT / "package" / "resolveip" / "Makefile").read_text()
        source = (ROOT / "package" / "resolveip" / "src" / "resolveip.c").read_text()
        provenance = (ROOT / "package" / "resolveip" / "UPSTREAM.md").read_text()
        self.assertIn("PKG_NAME:=resolveip", recipe)
        self.assertIn("$(CURDIR)/src/resolveip.c", recipe)
        self.assertIn("4d0b5cb709a111add123018c7ce4941997e78fec", provenance)
        self.assertIn(r'printf("%s\\n", ipaddr);', source)

    def test_exact_abi_and_required_packages_pass(self) -> None:
        result = self.run_verifier(GOOD_ABI)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("All required IPK metadata checks passed.", result.stdout)

    def test_tar_container_ipk_is_supported(self) -> None:
        for path in self.directory.glob("*.ipk"):
            path.unlink()
        make_tar_ipk(self.directory / "kmod-amneziawg.ipk", "kmod-amneziawg",
                     "aarch64_generic", f"kernel (={GOOD_ABI})")
        make_tar_ipk(self.directory / "amneziawg-tools.ipk", "amneziawg-tools",
                     "aarch64_generic", "kmod-amneziawg")
        make_tar_ipk(self.directory / "luci-proto-amneziawg.ipk",
                     "luci-proto-amneziawg", "all",
                     "amneziawg-tools, luci-lib-uqr, resolveip")
        make_tar_ipk(self.directory / "luci-lib-uqr.ipk", "luci-lib-uqr",
                     "all", "libc")
        make_tar_ipk(self.directory / "resolveip.ipk", "resolveip",
                     "aarch64_generic", "libc")
        result = self.run_verifier(GOOD_ABI)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_missing_luci_runtime_dependency_is_rejected(self) -> None:
        (self.directory / "resolveip.ipk").unlink()
        result = self.run_verifier(GOOD_ABI)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Missing required packages: resolveip", result.stderr)

    def test_wrong_kernel_abi_is_rejected(self) -> None:
        result = self.run_verifier("6.6.159~" + "a" * 32 + "-r1")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("ABI MISMATCH", result.stderr)

    def test_wrong_architecture_is_rejected(self) -> None:
        path = self.directory / "kmod-amneziawg.ipk"
        make_ipk(path, "kmod-amneziawg", "x86_64", f"kernel (={GOOD_ABI})")
        result = self.run_verifier(GOOD_ABI)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("wrong architecture", result.stderr)

    def test_optional_russian_translation_is_accepted(self) -> None:
        make_ipk(self.directory / "luci-i18n-amneziawg-ru.ipk",
                 "luci-i18n-amneziawg-ru", "all", "luci-proto-amneziawg")
        result = self.run_verifier(GOOD_ABI)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("optional package luci-i18n-amneziawg-ru", result.stdout)

    def test_optional_package_wrong_architecture_is_rejected(self) -> None:
        make_ipk(self.directory / "luci-i18n-amneziawg-ru.ipk",
                 "luci-i18n-amneziawg-ru", "x86_64", "luci-proto-amneziawg")
        result = self.run_verifier(GOOD_ABI)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("wrong architecture", result.stderr)


if __name__ == "__main__":
    unittest.main()
