# Technical review (self-review, adversarial role, with executed checks)

## Executed checks on frozen outputs (2026-12-16)
| Check | Result |
|---|---|
| Per-reader review quota = floor(0.25·n + 0.5) for P3, P3c, P4, P5, P7 | pass (all 91 readers) |
| P2 expected selections sum to the quota per reader | pass (max deviation 4e-15) |
| Selections are top-k by score within reader (P3, P3c, P4, P5) | pass (0 violations) |
| Oracle selects top-k by realised V | pass |
| V = L0 − L1; P5 score = R̂_AI − R̂_review; P3c score = R̂_AI | pass |
| Test reads ⊆ manifest test readers × test cases | pass (91/91 readers, 129/129 cases) |
| All estimators fitted on development reads only | pass (code inspection, `fit_policies`, runner line 88) |
| Decision-time feature whitelist enforced | pass (`_check_decision_time` plus a unit test) |
| Frozen-file and output hashes | pass (`scripts/verify_freeze.py`) |
| Clean clone, fresh venv from lock file: ruff + pytest | pass (26 + 5 skipped without data) |
| Figures rebuilt byte-identically | pass |

## Issues found
1. **Loose dependency floors in `pyproject.toml`** (scikit-learn ≥ 1.5, but 1.10 is needed for
   `alpha=`). This was found by the Python 3.11 clean-environment check: one test fails. The file is
   hashed in the freeze, so it is not edited. CI and the docs use the lock file. *Status:
   documented known issue.*
2. **No test covers end-to-end determinism of the final runner** on synthetic data. *Status: open,
   low priority.*
3. **`PlattCalibrator` is fitted on all development reads**, so each case is weighted by its number
   of reads. This is consistent with the evaluation weighting. *Status: acceptable, documented
   here.*
4. **Hidden child pathologies are set to 0** (reader probability). This is a data-model decision
   documented in the data card. **No dedicated unit test covers this mapping** (only the overall
   read-count contract test). *Status: open, low priority.*
5. **Single-run guard depends on a clean git tree.** A reproducer without git metadata cannot run
   the final runner. *Status: acceptable by design; documented in `docs/reproducibility.md`.*
6. **The final run executed on a working tree whose commit (`0554068`, originally `aebf054`; see `PROVENANCE.md`) included the freeze
   manifest.** The guard recomputed all 28 hashes before loading test data. ATTEMPTS.log shows a
   single attempt. *Status: verified.*

## Code quality
- ruff clean.
- 31 tests: unit tests for metrics, bootstrap, partition, policies and guards, plus data
  contracts.
- Public functions are typed.
- Every constant is in `configs/experiment.json`; no magic numbers are found in the analysis
  scripts beyond the documented plotting label positions.
