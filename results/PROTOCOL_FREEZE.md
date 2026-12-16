# Protocol freeze — RelianceGuard v1

- **Frozen:** 2026-12-16T20:27:28Z (UTC)
- **Content frozen = parent commit** `3a6a9057c6734d23f2ef38266c0a22e983035e99` plus this file and `results/freeze_manifest.json`.
  The commit adding this file is the freeze commit; `scripts/run_final_evaluation.py` records the
  exact HEAD in `results/final_v1/results.json → provenance.git_commit`.
- **Not a public preregistration.** This is an internal freeze inside a git repository. It was not
  registered with OSF, AsPredicted or any other registry.

## What is frozen (SHA-256 in `results/freeze_manifest.json`)

1. Experimental protocol: `research/experimental_protocol.md`
2. Statistical analysis plan: `research/statistical_analysis_plan.md`
3. Partition manifest: `data/manifests/partition_v1.json` (91 test readers × 129 test cases; seed 20261216)
4. Preprocessing: `src/relianceguard/data/*.py`, `scripts/build_dataset.py`
5. Policy implementations: `src/relianceguard/policies/`, `src/relianceguard/models/`
6. Hyperparameters and model-selection rules: `configs/experiment.json` (no tuning on test)
7. Hypotheses and comparisons: `research/hypotheses.md`. Confirmatory {H1, H2, H3}, Holm; b* = 0.25; SESOI = 0.0011702485
8. Seeds: partition 20261216; bootstrap 20261217; random policy 0–199; pilot folds 20261218
9. Metric implementations: `src/relianceguard/metrics/core.py`, `src/relianceguard/statistics/bootstrap.py`
10. Raw data: SHA-256 in `data/manifests/raw_manifest.json`

## Pre-freeze verification

- `pytest`: 31 passed. `ruff`: clean.
- `scripts/build_dataset.py` regenerates an identical partition (verified).
- Final runner rehearsed on the development block (`experiments/dryrun/ATTEMPTS.log`): first
  rehearsal failed (missing config key), fixed; second completed.
- The final-evaluation block has **not** been loaded by any code. `load_final_evaluation()` was
  locked until this file existed; the pilot used `load_development()` only.

## Authorisation and failure handling

- The final evaluation is authorised under the project brief (Milestone 10, autonomous execution),
  to be run exactly once with `scripts/run_final_evaluation.py`.
- A rerun is permitted only if `results/final_v1/ATTEMPTS.log` shows a failure **before** the line
  "evaluation block loaded". Otherwise the incident is documented and no v1 result is reported.
- If an implementation error is discovered after the run, v1 outputs stay unchanged; corrections
  are labelled v2 and are not an independent hold-out.
