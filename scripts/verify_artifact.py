"""Verify that the committed zipapp contains the reviewed source files."""

from __future__ import annotations

import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARTIFACT = ROOT / "portscanner"
SOURCE_ROOT = ROOT / "src"


def main() -> int:
    if not ARTIFACT.is_file():
        print(f"Missing release artifact: {ARTIFACT}", file=sys.stderr)
        return 1

    mismatches: list[str] = []
    with zipfile.ZipFile(ARTIFACT) as archive:
        members = set(archive.namelist())
        for source in (SOURCE_ROOT / "portscanner").rglob("*.py"):
            member = source.relative_to(SOURCE_ROOT).as_posix()
            if member not in members:
                mismatches.append(f"missing from zipapp: {member}")
                continue
            if archive.read(member) != source.read_bytes():
                mismatches.append(f"content differs: {member}")

    if mismatches:
        print("Release artifact does not match the source tree:", file=sys.stderr)
        for mismatch in mismatches:
            print(f"  - {mismatch}", file=sys.stderr)
        return 1

    print(f"Verified {ARTIFACT.name} against {SOURCE_ROOT / 'portscanner'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
