#!/usr/bin/env python3
"""Verify downloaded release files against a GNU or BSD SHA-256 manifest."""
from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

GNU = re.compile(r"^([0-9a-fA-F]{64})\\s+[* ]?(.+?)\\s*$")
BSD = re.compile(r"^SHA256 \\((.+)\\) = ([0-9a-fA-F]{64})$")


def normalize(name: str) -> str:
    name = name.strip()
    if name.startswith("*"):
        name = name[1:]
    while name.startswith("./"):
        name = name[2:]
    return name


def entries(manifest: Path):
    for line in manifest.read_text(encoding="utf-8-sig").splitlines():
        match = BSD.match(line.strip())
        if match:
            yield normalize(match.group(1)), match.group(2).lower()
            continue
        match = GNU.match(line)
        if match:
            yield normalize(match.group(2)), match.group(1).lower()


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def verify(manifest: Path, file_path: Path) -> None:
    target = file_path.name
    matches = [value for name, value in entries(manifest)
               if name == target or name.endswith("/" + target)]
    if len(matches) != 1:
        raise ValueError(
            f"{target}: expected exactly one SHA-256 entry in {manifest}, "
            f"found {len(matches)}"
        )
    actual = digest(file_path)
    if actual != matches[0]:
        raise ValueError(
            f"{target}: SHA-256 mismatch; expected {matches[0]}, got {actual}"
        )
    print(f"OK: SHA-256 {target} {actual}")


def main() -> int:
    if len(sys.argv) < 3:
        print("Usage: verify-sha256.py MANIFEST FILE [FILE ...]", file=sys.stderr)
        return 2
    manifest = Path(sys.argv[1])
    try:
        for name in sys.argv[2:]:
            verify(manifest, Path(name))
    except (OSError, ValueError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
