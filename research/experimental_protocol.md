# Experimental protocol (v1)

*Frozen by `results/PROTOCOL_FREEZE.md`. Pilot-informed refinements (H3, secondary error rate,
E7–E9, SESOI value) are listed in `pilot_report.md` §3.*

## Data and inclusion

- Collab-CXR `data_public.txt.gz`, verified by SHA-256 (`data/manifests/raw_manifest.json`).
- Include: the 227 participant radiologists; non-warm-up reads; the six target pathologies.
- Exclude: the 10 diagnostic-standard readers (`group_ground_truth == 1`); warm-up reads; reads
  with any missing target probability or AI prediction (expected: none; any found are counted
  and reported).

## Partition (crossed hold-out)

- Seed **20261216** (`configs/experiment.json`).
- **Readers**: 40% assigned to TEST, stratified by design (1/2/3).
- **Cases**: 40% assigned to TEST, stratified by whether the case has any reference-positive
  target finding.
- **Development block** = DEV readers × DEV cases. **Final evaluation block** = TEST readers ×
  TEST cases. Off-diagonal blocks (DEV readers × TEST cases and TEST readers × DEV cases) are
  **never used**. Using them would expose either test readers or test cases during development.
- The partition manifest (reader IDs, case IDs, SHA-256) is written to
  `data/manifests/partition_v1.json` and frozen.
- Rationale: the target deployment is unseen radiologists on unseen cases. A row-level split
  would leak case-specific AI errors and reader-specific behaviour.

## Information access

| Information | P0 | P2 | P3 | P3c | P4 | P5 | P7 |
|---|---|---|---|---|---|---|---|
| AI probabilities (decision time) | – | – | ✓ | ✓ | ✓ | ✓ | – |
| Clinical-history flag, site | – | – | – | – | ✓ | ✓ | – |
| Dev labels and dev reads (training only) | – | – | – | ✓ | ✓ | ✓ | – |
| Test reader's assessment or test labels | – | – | – | – | – | – | **✓ (oracle; unattainable)** |

Unit tests enforce that the policy-scoring functions receive only decision-time columns.

## Policies (all with identical worklists, budgets and tie-breaking)

P0 AI only · P2 random · P3 raw AI confidence · P3c calibrated AI risk · P4 learned deferral
(logistic classifier of 1{V > 0}) · P5 value of review (R̂_AI − R̂_review) · P7 oracle.
Plus "review all" (b = 1) and P1 unassisted reader (descriptive, no-AI reads).

## Fixed hyperparameters (set a priori, not tuned on test)

- Platt scaling per pathology: logistic regression on logit(a), C = 1.0 (L2).
- Reviewer-loss model: per pathology, SplineTransformer(n_knots = 5, degree = 3) on a_k, plus
  the with_ch and site indicators; Ridge(alpha = 1.0).
- P4: logistic regression on standardised logit(a) for 15 AI pathologies plus with_ch and
  site; C = 1.0.
- Clipping of probabilities for logits: [1e-4, 1 − 1e-4].
- Pilot (M8) may change these **only** on the development block, and only before the freeze.

## Budgets

Primary b* = **0.25** (fixed a priori: review a quarter of each reader's AI-assisted worklist).
SESOI = **0.0011702485** Brier units (10% of dev-pilot oracle gain; `configs/experiment.json`).
Confirmatory family {H1, H2, H3}, Holm. Bootstrap: 4,000 replicates, seed 20261217.
Secondary: 0, 0.05, 0.10, 0.20, 0.50, 0.75, 1.0.

## Development and pilot

Policy models are fitted on the development block. The pilot (M8) evaluates them on the
development block by 5-fold crossed cross-fitting (folds over dev readers × dev cases) to obtain
out-of-fold scores, which are used to verify the pipeline, calibrate expectations and fix the
SESOI. Pilot outputs live in `experiments/pilot/` and are labelled exploratory.

## Final evaluation

1. All models are refitted on the full development block with the frozen hyperparameters.
2. The test block is scored **once** by `scripts/run_final_evaluation.py`, which refuses to run
   unless `results/PROTOCOL_FREEZE.md` exists, the git tree is clean, and the frozen manifest
   hashes match.
3. The runner is rehearsed beforehand on the development block (dry-run mode), so that a crash
   cannot consume the test block without producing results.
4. The runner writes an attempt log **before** reading test outcomes. Every attempt is recorded.

## Stopping and failure handling

- If the final run fails before writing results, the failure is logged. A rerun is allowed only
  if the failure occurred **before** any test outcome was computed (verified from the attempt
  log). Otherwise the incident is documented and results are reported as unavailable.
- If a material implementation error is found after the final run, the v1 results are kept
  unchanged, the error is documented, and any corrected analysis is labelled v2 (no longer an
  independent hold-out).
- No hypothesis, policy, budget or metric is changed after the test block is scored.
