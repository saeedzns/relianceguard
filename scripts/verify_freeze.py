"""Verify that frozen protocol files and final outputs are byte-identical to their manifests.

Exit code 1 if any hashed file changed or is missing. Read-only.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def check(manifest: Path, files: dict[str, str], base: Path) -> list[str]:
    bad = []
    for rel, h in files.items():
        p = base / rel
        if not p.exists():
            bad.append(f"{manifest.name}: missing {rel}")
        elif sha256(p) != h:
            bad.append(f"{manifest.name}: changed {rel}")
    return bad


def main() -> int:
    bad: list[str] = []
    fm = ROOT / "results" / "freeze_manifest.json"
    bad += check(fm, json.loads(fm.read_text())["files"], ROOT)
    om = ROOT / "results" / "final_v1" / "output_manifest.json"
    if om.exists():
        files = json.loads(om.read_text())
        bad += check(om, files, om.parent)
    for b in bad:
        print("FAIL", b)
    n = len(json.loads(fm.read_text())["files"])
    print("OK: freeze manifest and final outputs verified" if not bad else f"{len(bad)} problems",
          f"({n} frozen files)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
