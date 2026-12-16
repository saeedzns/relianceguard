"""M10 final evaluation (protocol v1). Runs ONCE on the held-out reader x case block.

Guards (real run):
  * results/PROTOCOL_FREEZE.md and results/freeze_manifest.json must exist;
  * every file hash in the freeze manifest must match the working tree;
  * the git working tree must be clean;
  * results/final_v1/results.json must NOT exist (no silent reruns);
  * an attempt record is appended to results/final_v1/ATTEMPTS.log BEFORE test data are read.

--dry-run rehearses the identical code path with the development block standing in for the
test block (in-sample, meaningless numbers) and writes to experiments/dryrun/.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import platform
import subprocess
import sys
import time
import traceback
from pathlib import Path

import numpy as np
import pandas as pd
import sklearn

from relianceguard.config import ROOT, load_config
from relianceguard.data.access import load_development, load_final_evaluation
from relianceguard.data.reads import DECISION_TIME_COLS
from relianceguard.experiments.evaluate import (
    ReaderRecalibrator,
    evaluate,
    extensions,
    pooled_meta_expert_check,
    reliance_design3,
)
from relianceguard.policies.core import fit_policies

FREEZE_DOC = ROOT / "results/PROTOCOL_FREEZE.md"
FREEZE_MANIFEST = ROOT / "results/freeze_manifest.json"


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True,
                          check=True).stdout.strip()


def check_guards(out: Path) -> str:
    if not FREEZE_DOC.exists() or not FREEZE_MANIFEST.exists():
        raise SystemExit("protocol not frozen: refusing to run final evaluation")
    man = json.loads(FREEZE_MANIFEST.read_text())
    bad = [f for f, h in man["files"].items() if sha256_file(ROOT / f) != h]
    if bad:
        raise SystemExit(f"frozen files changed since freeze: {bad}")
    if git("status", "--porcelain"):
        raise SystemExit("git working tree not clean")
    if (out / "results.json").exists():
        raise SystemExit("final results already exist; v1 cannot be rerun (see protocol)")
    return git("rev-parse", "HEAD")


def log_attempt(out: Path, msg: str) -> None:
    out.mkdir(parents=True, exist_ok=True)
    with (out / "ATTEMPTS.log").open("a") as f:
        f.write(f"{dt.datetime.now(dt.UTC).isoformat()} {msg}\n")


def run(dry_run: bool) -> int:
    cfg = load_config()
    out = ROOT / ("experiments/dryrun" if dry_run else "results/final_v1")
    commit = "DRY-RUN" if dry_run else check_guards(out)
    log_attempt(out, f"START commit={commit} dry_run={dry_run} pid={os.getpid()}")
    t_all = time.perf_counter()
    try:
        dev = load_development()
        t0 = time.perf_counter()
        fitted = fit_policies(dev, cfg)
        reader_cal = ReaderRecalibrator(cfg.targets, cfg["models"]["platt_C"],
                                        cfg["models"]["prob_clip"]).fit(dev[dev["with_ai"] == 1])
        t_fit = time.perf_counter() - t0
        log_attempt(out, "models fitted on development block; loading evaluation block")

        test = dev if dry_run else load_final_evaluation()
        log_attempt(out, f"evaluation block loaded: {len(test)} reads")
        ai = test[test["with_ai"] == 1].reset_index(drop=True)
        nai = test[test["with_ai"] == 0].reset_index(drop=True)
        t0 = time.perf_counter()
        scores = fitted.scores(ai[DECISION_TIME_COLS])
        t_score = time.perf_counter() - t0

        reps, seed = cfg["bootstrap"]["replicates"], cfg["bootstrap"]["seed"]
        res, per_read = evaluate(ai, scores, nai, cfg, reps, seed, sesoi=cfg["sesoi"])
        r = res["results"]
        r["extensions"] = extensions(ai, scores, cfg, reps, seed, reader_cal,
                                     ai_cal=fitted.calibrator)
        r["reliance_design3_S4"] = reliance_design3(test, cfg, reps, seed)
        r["pooled_meta_expert_E6"] = pooled_meta_expert_check(ai, cfg)

        # E3: alternative reference standard (policies unchanged; outcomes relabelled)
        res_alt, _ = evaluate(ai, scores, nai, cfg, reps, seed, sesoi=cfg["sesoi"], label="yalt")
        r["E3_alternative_reference"] = res_alt["results"]["confirmatory"]

        # E2: reader-population shift - fit on dev teleradiology readers, evaluate on VinMac
        dev_tele = dev[dev["site_vietnam"] == 0]
        ai_viet = ai[ai["site_vietnam"] == 1].reset_index(drop=True)
        if len(ai_viet) and len(dev_tele):
            f2 = fit_policies(dev_tele, cfg)
            s2 = f2.scores(ai_viet[DECISION_TIME_COLS])
            r2, _ = evaluate(ai_viet, s2, nai[nai["site_vietnam"] == 1], cfg, reps, seed,
                             sesoi=cfg["sesoi"])
            r["E2_site_shift_tele_to_vinmac"] = {
                "n_ai_reads": int(len(ai_viet)),
                "confirmatory_contrasts": r2["results"]["confirmatory"]}

        r["runtime_seconds"] = {"fit_all_models": t_fit, "score_eval_block": t_score,
                                "total": time.perf_counter() - t_all}
        r["environment"] = {"python": platform.python_version(), "numpy": np.__version__,
                            "pandas": pd.__version__, "sklearn": sklearn.__version__,
                            "platform": platform.platform(), "cpus": os.cpu_count()}
        r["provenance"] = {"git_commit": commit, "dry_run": dry_run,
                           "config_sha256": sha256_file(ROOT / "configs/experiment.json"),
                           "partition_sha256": sha256_file(ROOT / "data/manifests/partition_v1.json"),
                           "raw_data_sha256": sha256_file(ROOT / cfg["raw_file"]),
                           "timestamp_utc": dt.datetime.now(dt.UTC).isoformat()}
        if dry_run:
            r["WARNING"] = "DRY RUN: development block evaluated in-sample. Numbers are meaningless."

        out.mkdir(parents=True, exist_ok=True)
        res["curves"].to_csv(out / "budget_curves.csv", index=False)
        res["diffs"].to_csv(out / "policy_differences.csv", index=False)
        per_read.to_csv(out / "per_read_outputs.csv", index=False)
        (out / "results.json").write_text(json.dumps(r, indent=1, default=float))
        hashes = {p.name: sha256_file(p) for p in sorted(out.iterdir())
                  if p.is_file() and p.name not in ("output_manifest.json", "ATTEMPTS.log")}
        (out / "output_manifest.json").write_text(json.dumps(hashes, indent=1))
        log_attempt(out, "COMPLETED; outputs written and hashed")
    except Exception:
        log_attempt(out, "FAILED:\n" + traceback.format_exc())
        raise
    print(json.dumps(r["confirmatory"], indent=1))
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    sys.exit(run(ap.parse_args().dry_run))
