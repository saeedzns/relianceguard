# Code walkthrough

Read the files in the order of the data flow. File and line references point to the current
commit.

## 1. Configuration
- `configs/experiment.json` holds every constant: targets, partition seed and fractions, budgets,
  bootstrap settings, model hyperparameters, SESOI and its provenance.
- `src/relianceguard/config.py:45` `load_config` returns a `Config` wrapper. Nothing else hard-codes
  analysis constants.

## 2. From raw data to reads (`src/relianceguard/data/reads.py`)
- `load_raw` (:44) reads `data/raw/collab_cxr/data_public.txt.gz`. Its SHA-256 is checked by
  `scripts/acquire_data.py`.
- `build_reads` (:53) reshapes the long-format data to one row per *read* (reader × case ×
  environment). Columns:
  - `ai__<pathology>`: AI probability, 15 AI-covered pathologies;
  - `p__<pathology>`: the radiologist's final probability; hidden child pathologies → 0;
  - `y__` / `yalt__`: primary and alternative reference labels;
  - context: `with_ai`, `with_ch`, `site_vietnam`, `design`, `active_time`.
- `validate_reads` (:110) checks the counts (20,960 reads, 227 readers, 324 cases) and ≥ 10
  positives per target.
- `DECISION_TIME_COLS` lists the only columns a policy may see.

## 3. Partition (`data/partition.py`)
- `make_partition` (:61) draws 40% of readers (stratified by design) and 40% of cases (stratified
  by any positive).
- `Partition.block` (:25) labels each read as `dev`, `test` or `unused` (off-diagonal).
- The manifest stores a SHA-256 of its body, so a changed partition is detected (`from_manifest`).

## 4. Access control (`data/access.py`)
- `load_development` (:30) returns dev reads only.
- `load_final_evaluation` (:36) raises `ProtectedDataError` unless `results/PROTOCOL_FREEZE.md`
  exists. This is the code-level guarantee that test data were not used during development.

## 5. Losses and metrics (`metrics/core.py`)
- `brier_matrix` (:15) and `read_losses` (:20) compute L0 (AI), L1 (assisted reader) and V = L0 − L1
  per read, averaged over targets.
- `policy_loss` (:31) gives L0 + s·(L1 − L0).
- `oversight_metrics` (:37) reports benefit per reviewed read, unnecessary reviews and missed
  beneficial reviews.
- `reliance_counts` (:54) computes RAIR, RSR and over/under-reliance counts (Schemmer et al. 2023).
  Agreement with the AI is decided at a 0.5 threshold.

## 6. Estimators (`models/estimators.py`)
- `_check_decision_time` (:19) raises if any outcome column reaches a model. This is the leakage
  firewall, and it has a unit test.
- `PlattCalibrator` (:25) fits per-pathology logistic recalibration of the AI on dev data. P3c
  uses its expected Brier: q(1−a)² + (1−q)a².
- `ReviewerLossModel` (:51) fits per-pathology spline (5 knots, cubic) + ridge regression of the
  assisted reader's Brier loss on the AI logit, history flag and site. This gives R̂_review.
- `DeferralClassifier` (:87) is a logistic model of 1{V > 0} (P4).

## 7. Policies (`policies/core.py`)
- `n_reviews` (:27): quota = ⌊b·n + 0.5⌋ per reader worklist.
- `select` (:34): top-k by score within each worklist. Ties go to `tie_break_key` (:21), a SHA-256
  of the read ID, so the result does not depend on row order.
- `fit_policies` (:76) fits all estimators on dev. `FittedPolicies.scores` (:58) returns the
  P3, P3c, P4 and P5 scores.
- `random_scores` (:89) and `oracle_scores_UNATTAINABLE` (:93). The oracle's name is deliberately
  loud.

## 8. Statistics (`statistics/bootstrap.py`)
- `pigeonhole_weights` (:32): readers and cases are each resampled with multinomial counts; a
  read's weight is m_reader·n_case (Owen 2007).
- `two_way_bootstrap` (:52) returns the point estimate, percentile CI and a two-sided bootstrap p.
  `mask` restricts the statistic to a subset.
- `holm` (:73) applies Holm–Bonferroni.

## 9. Experiments (`experiments/evaluate.py`)
- `crossfit_scores` (:37): the dev pilot uses 5 × 5 crossed folds, so every dev read is scored by
  models that never saw its reader or case.
- `evaluate` (:84) produces:
  - budget curves and contrasts;
  - confirmatory H1–H3 with the direction-aware `verdict` (:138);
  - S1 complementarity, S3 harm, calibration, estimator diagnostics and E4.
- `reliance_design3` (:252): S4 on Design-3 pairs.
- `pooled_meta_expert_check` (:298): E6.
- `ReaderRecalibrator` (:329) and `extensions` (:352): secondary error rate, E7, E8, E9.

## 10. The final runner (`scripts/run_final_evaluation.py`)
1. `check_guards` (:57): freeze document and manifest exist, every hash matches, the git tree is
   clean, and no results exist yet.
2. `log_attempt` (:71) writes to `ATTEMPTS.log` **before** test data are loaded.
3. `run` (:77): fit on dev, score test, evaluate, write outputs and hash them into
   `output_manifest.json`.
4. `--dry-run` substitutes the dev block and writes to `experiments/dryrun/`.

## 11. After the run
- `scripts/posthoc_p4.py`: labelled post-hoc analysis that reads only the frozen per-read outputs.
- `scripts/make_figures.py`, `scripts/build_report.py` (citations must exist in the source
  register), `scripts/verify_freeze.py`.

## 12. Tests
- `tests/test_core.py`: 26 unit tests on synthetic inputs (metrics, quotas, ties, leakage
  firewall, partition tamper detection, bootstrap properties, runner guards).
- `tests/test_data_contracts.py`: 5 tests on real data, skipped when the data are not downloaded.

## Exercises to check your understanding
1. Change `primary_budget` to 0.5 in a *copy* of the config and run the pilot. Predict the H1 sign
   first.
2. Explain why `select` must operate per reader worklist rather than globally.
3. Remove `with_ch` from `DECISION_TIME_COLS` in a scratch branch. What breaks, and why does the
   firewall not complain?
4. Show with a two-reader, two-case toy example why a one-way (reader-only) bootstrap understates
   the variance.
