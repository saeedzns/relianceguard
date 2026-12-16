# Reproducibility

## Environment
- Python 3.13, with exact pins in `requirements.lock.txt` (numpy 2.5.5, pandas 3.1.2,
  scikit-learn 1.10.0, …).
- CPU only. The full final run took 32 s on 4 cores.
- **Known issue (documented, not fixed):** the minimum versions in `pyproject.toml` are too loose.
  The code needs scikit-learn ≥ 1.10 (`LogisticRegression(alpha=…)`); with 1.9.1 one unit test
  fails. `pyproject.toml` is hashed in the protocol freeze, so it was not edited. Install from the
  lock file.

## Commands

```bash
uv venv -p 3.13 .venv
uv pip install -p .venv/bin/python -r requirements.lock.txt
uv pip install -p .venv/bin/python --no-deps -e .

ruff check . && pytest -q                     # 31 tests; the 5 data tests skip without the dataset
python scripts/verify_freeze.py               # frozen protocol and final outputs unchanged
python scripts/make_figures.py                # figures/ rebuilt byte-identically from frozen outputs

# Data (public, CC BY 4.0; ~35 MB from OSF), SHA-256 verified
python scripts/acquire_data.py
python scripts/build_dataset.py               # refuses to write a different partition
python scripts/run_pilot.py                   # development block only
python scripts/run_final_evaluation.py --dry-run   # development block; writes experiments/dryrun/
python scripts/posthoc_p4.py                  # post-hoc, reads frozen per-read outputs only
```

## Why the final test numbers are not "re-runnable"
`run_final_evaluation.py` (without `--dry-run`) refuses to run when `results/final_v1/results.json`
exists, the git tree is dirty, or any frozen file's hash differs. This enforces the single-run
protocol. An external reproducer can clone at commit `0554068` (the freeze commit; originally `aebf054`, see `PROVENANCE.md`), acquire the data and run it once.
Every random element is seeded (partition 20261216, bootstrap 20261217, pilot folds 20261218,
random policy seeds 0–199), so the outputs should match `results/final_v1/output_manifest.json`.
This has **not** been independently verified by a third party.

## Checks performed (2026-12-16)
| Check | Result |
|---|---|
| Clean clone, fresh Python 3.13 venv from lock file: ruff, pytest | pass (26 pass, 5 skip without data) |
| Clean clone: figures regenerated | byte-identical to committed figures |
| `verify_freeze.py` | 28 frozen files and 4 final outputs unchanged |
| Clean clone, Python 3.11 with loose `pyproject` floors | **1 test fails** (scikit-learn 1.9.1); see known issue |
| Dry run of the final runner (development block) | completed; logged in `experiments/dryrun/ATTEMPTS.log` |
