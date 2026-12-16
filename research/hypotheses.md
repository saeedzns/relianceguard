# Hypotheses

Mapping to the brief's candidate hypotheses is shown in brackets. Candidate H4 (miscalibration)
and H5 (disparities) are retained only in forms the data can support.

## Confirmatory family (Holm-corrected, α = 0.05, two-sided)

- **H1 (primary) [brief H1/H2].** At budget b* = 0.25, the value-of-review policy P5 has lower
  expected per-read Brier loss than the calibrated-AI-risk policy P3c: Δ₁ = θ_P5 − θ_P3c < 0.
- **H2 [sanity of targeting].** At b* = 0.25, P5 has lower expected loss than random review P2
  (expectation over 200 seeded draws): Δ₂ = θ_P5 − θ_P2 < 0.

A hypothesis is **supported** if the Holm-adjusted p < 0.05, the direction is as stated, **and**
the point estimate reaches the practical threshold (SESOI) fixed at protocol freeze. It is
**statistically supported but practically negligible** if only the first two conditions hold. It is
**not supported** if the CI excludes 0 in the opposite direction, and **inconclusive** otherwise.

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
- **E5.** Time-aware selection under a predicted-time budget.
- **E6 [evaluation validity].** Pooled meta-expert versus individual-reader evaluation of the
  same policies, to quantify how pooling changes apparent gains (relates to Sun2026L2DG).

## Dropped

- Fairness-aware policy P6: no legitimate protected attributes of decision subjects.
- Effects of routing on behaviour: not identifiable (assumption A1).
