# Hypotheses

Mapping to the brief's candidate hypotheses is shown in brackets. Candidate H4 (miscalibration)
and H5 (disparities) are retained only in forms the data can support.

## Confirmatory family (Holm-corrected over {H1, H2, H3}, α = 0.05, two-sided)

*H3 was added after the development pilot (`pilot_report.md` §3) and before the protocol freeze.*

- **H1 (primary) [brief H1/H2].** At budget b* = 0.25, the value-of-review policy P5 has lower
  expected per-read Brier loss than the calibrated-AI-risk policy P3c: Δ₁ = θ_P5 − θ_P3c < 0.
- **H2 [sanity of targeting].** At b* = 0.25, P5 has lower expected loss than random review P2
  (expectation over 200 seeded draws): Δ₂ = θ_P5 − θ_P2 < 0.

- **H3 [is targeted review better than no review?].** At b* = 0.25, P5 versus AI alone (P0):
  Δ₃ = θ_P5 − θ_P0. Two-sided. Based on the development pilot, we **expect Δ₃ > 0**: targeted
  review is worse than AI alone under Brier loss.

Verdicts (implemented in `evaluate.verdict`):
- *significant, as hypothesised, practically meaningful*: Holm p < 0.05, sign as stated, and
  |Δ| ≥ SESOI = 0.00117;
- *significant, as hypothesised, below practical threshold*;
- *significant, OPPOSITE to hypothesis*;
- *inconclusive*: Holm p ≥ 0.05.

## Secondary (pre-specified, descriptive with 95% CIs, no multiplicity correction)

- **S1 [brief H3, complementarity].** Mean loss of AI alone (P0), the AI-assisted reader
  (review all, b = 1) and the unassisted reader (no-AI reads, P1) on the held-out block. We expect
  that AI-assisted reading need not beat the better of AI alone and unassisted reading. Note that
  P1 is computed on *different* reads (no-AI environments) from the same held-out readers and cases.
- **S2.** Budget curves θ_π(b), b ∈ {0, .05, .10, .20, .25, .50, .75, 1}, for P2, P3, P3c, P4,
  P5 and P7 (oracle, unattainable).
- **S3 [brief H5].** Δ₁ restricted to reads with at least one reference-positive target finding
  (missed-finding harm), and per-pathology Brier differences.
- **S4 [appropriate reliance].** In Design 3 (unassisted then assisted reads of the same case),
  per-pathology and pooled RAIR, RSR, over-reliance and under-reliance rates at a 0.5 decision
  threshold. Denominators are reported.

## Exploratory (labelled as such)

- **E1 [brief H4, miscalibration].** P3 (raw confidence) vs P3c (recalibrated): does
  recalibration change review targeting?
- **E2 [distribution shift].** Train on teleradiology readers, evaluate on VinMac readers
  (reader-population shift) within the held-out case set.
- **E3.** Alternative reference standard (`gt_binary_simple_all`).
- **E4.** Excluding Design 3, whose AI read always comes second.
- **E5.** Time-aware selection under a predicted-time budget. **Not run** (time); observed review seconds are reported per policy instead.
- **E7.** Reader probabilities recalibrated per pathology on development reads (Platt), applied
  to test reads: review-all minus AI, and P5 selection minus P0.
- **E8.** Abstaining P5+: review only reads with V̂ > 0, up to the quota.
- **E9.** Asymmetric costs (FN:FP = 1, 2, 5, 10) with Bayes threshold 1/(1+R) on the
  dev-recalibrated AI probability and on reader probability.
- **E6 [evaluation validity].** Pooled meta-expert versus individual-reader evaluation of the
  same policies, to quantify how pooling changes apparent gains (relates to Sun2026L2DG).

## Dropped

- Fairness-aware policy P6: no legitimate protected attributes of decision subjects.
- Effects of routing on behaviour: not identifiable (assumption A1).
