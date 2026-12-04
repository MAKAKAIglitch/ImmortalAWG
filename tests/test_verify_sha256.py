#!/usr/bin/env python3
"""Offline tests for official release SHA-256 manifest parsing."""
from __future__ import annotations

import hashlib
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERIFIER = ROOT / "scripts" / "verify-sha256.py"


class VerifySha256Tests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.directory = Path(self.temp.name)
        self.payload = self.directory / "sdk.tar.zst"
        self.payload.write_bytes(b"test SDK bytes")
        self.digest = hashlib.sha256(self.payload.read_bytes()).hexdigest()

    def tearDown(self) -> None:
        self.temp.cleanup()

    def run_verifier(self, manifest_text: str) -> subprocess.CompletedProcess[str]:
        manifest = self.directory / "sha256sums"
        manifest.write_text(manifest_text, encoding="utf-8")
        return subprocess.run(
            [sys.executable, str(VERIFIER), str(manifest), str(self.payload)],
            check=False, capture_output=True, text=True,
        )

    def test_gnu_manifest_filename(self) -> None:
        result = self.run_verifier(f"{self.digest}  sdk.tar.zst\n")
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_gnu_manifest_dot_slash_and_binary_marker(self) -> None:
        result = self.run_verifier(f"{self.digest} *./sdk.tar.zst\n")
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_bsd_manifest(self) -> None:
        result = self.run_verifier(f"SHA256 (sdk.tar.zst) = {self.digest}\n")
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_mismatch_is_rejected(self) -> None:
        result = self.run_verifier(f"{'0' * 64}  sdk.tar.zst\n")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("SHA-256 mismatch", result.stderr)

    def test_missing_entry_is_rejected(self) -> None:
        result = self.run_verifier(f"{self.digest}  other-file.tar.zst\n")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("found 0", result.stderr)


if __name__ == "__main__":
    unittest.main()
