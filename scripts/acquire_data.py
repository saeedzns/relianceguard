"""Download the public Collab-CXR files from OSF and verify them against the SHA-256 manifest.

Source: Moehring et al. (2025), Scientific Data 12:739, doi:10.1038/s41597-025-05054-0.
Data: https://osf.io/z7apq/ (doi:10.17605/OSF.IO/Z7APQ), licence CC BY 4.0.
Raw files are written to data/raw/collab_cxr/ (git-ignored) and are never committed.
The chest X-ray images are NOT downloaded: they are under a separate Stanford AIMI usage
agreement and are not needed (policies use only tabular decision-time variables).

Usage: python scripts/acquire_data.py [--verify-only]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "data/manifests/raw_manifest.json"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--verify-only", action="store_true")
    args = ap.parse_args()
    manifest = json.loads(MANIFEST.read_text())
    ok = True
    for f in manifest["files"]:
        dest = ROOT / f["local_path"]
        if not dest.exists() and not args.verify_only:
            dest.parent.mkdir(parents=True, exist_ok=True)
            print(f"downloading {f['url']} -> {dest}")
            req = urllib.request.Request(f["url"], headers={"User-Agent": "relianceguard/0.1"})
            with urllib.request.urlopen(req, timeout=600) as r, dest.open("wb") as out:
                out.write(r.read())
        if not dest.exists():
            print(f"MISSING {dest}")
            ok = False
            continue
        got = sha256(dest)
        match = got == f["sha256"]
        ok &= match
        print(f"{'OK ' if match else 'BAD'} {f['local_path']} sha256={got}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
