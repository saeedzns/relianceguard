"""Build the read-level table, validate it, and create (or verify) the crossed partition.

Outputs:
  data/interim/reads.parquet                (git-ignored; derived from raw data)
  data/manifests/partition_v1.json          (committed; frozen at M9)
  results/data_quality_report.json          (committed)

This script computes NO performance metric. It refuses to overwrite an existing partition
manifest with a different one.
"""

from __future__ import annotations

import hashlib
import json
import sys

from relianceguard.config import ROOT, load_config
from relianceguard.data.partition import Partition, make_partition
from relianceguard.data.reads import build_reads, load_raw, validate_reads


def main() -> int:
    cfg = load_config()
    reads = build_reads(load_raw(cfg), cfg)
    summary = validate_reads(reads, cfg)

    pcfg = cfg["partition"]
    part = make_partition(reads, cfg.targets, pcfg["seed"], pcfg["test_reader_fraction"],
                          pcfg["test_case_fraction"])
    man_path = ROOT / "data/manifests/partition_v1.json"
    manifest = part.to_manifest()
    if man_path.exists():
        old = Partition.from_manifest(json.loads(man_path.read_text()))
        if old != part:
            print("ERROR: regenerated partition differs from the frozen manifest", file=sys.stderr)
            return 1
        print("partition manifest verified (unchanged)")
    else:
        man_path.write_text(json.dumps(manifest, indent=1))
        print(f"wrote {man_path}")

    block = part.block(reads)
    reads = reads.assign(block=block)
    out = ROOT / "data/interim/reads.parquet"
    out.parent.mkdir(parents=True, exist_ok=True)
    reads.to_parquet(out, index=False)

    ai = reads[reads["with_ai"] == 1]
    summary["partition"] = {
        "test_readers": len(part.test_readers), "test_cases": len(part.test_cases),
        "reads_by_block_all": reads["block"].value_counts().to_dict(),
        "ai_reads_by_block": ai["block"].value_counts().to_dict(),
        "ai_reads_test_by_design": ai[ai["block"] == "test"]["design"].value_counts().sort_index()
        .to_dict(),
        "readers_with_test_ai_reads": int(ai[ai["block"] == "test"]["reader"].nunique()),
        "readers_with_dev_ai_reads": int(ai[ai["block"] == "dev"]["reader"].nunique()),
    }
    summary["reads_table_sha256_columns"] = hashlib.sha256(
        ",".join(reads.columns).encode()).hexdigest()
    rep = ROOT / "results/data_quality_report.json"
    rep.parent.mkdir(parents=True, exist_ok=True)
    rep.write_text(json.dumps(summary, indent=1, default=str))
    print(json.dumps(summary, indent=1, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
