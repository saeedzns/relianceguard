# Robustness and limitations (M11)

This document follows up `limitations_plan.md` against the final results. It uses only analyses
that were pre-specified before the freeze. The one post-hoc analysis is marked as such. No new test
analyses were run for M11.

## 1. Robustness scorecard

| Conclusion | Primary | E3 alt. reference | E2 site shift | E4 excl. Design 3 | E7 reader recalibration | E9 asymmetric costs | Robust? |
|---|---|---|---|---|---|---|---|
| Review-all worse than AI alone | +0.0141* | θ_P0 0.0551 (review-all not reported separately) | — | — | +0.0018 (n.s.) | costlier at FN:FP 1, 2, 10; n.s. at 5 | **Conditional.** Holds for raw reader probabilities across cost ratios; disappears after recalibration |
| Risk-targeted review (P3c) worse than no review at b* | +0.0093* | — | — | — | — | P3c selection costlier at FN:FP 1, 2, 10* | **Fairly robust** across losses |
| H1: P5 better than P3c | −0.0079* | −0.0050 (n.s.) | −0.0051 (n.s.) | −0.0075* (raw p) | — | P5 selection cheaper than P3c at all four cost ratios (point estimates) | **Direction robust; significance fragile** |
| H3: P5 vs AI alone | +0.0013 (n.s.) | +0.0011 (n.s.) | +0.0002 (n.s.) | — | +0.0003 (n.s.) | +0.0026 to +0.0105, significant only at FN:FP 2 | **Consistently null-to-harmful; no evidence of benefit** |
| Pooling inflates the value of review | 0.0534 pooled vs 0.0714 individual | — | — | — | — | — | Single analysis; mechanism is clear (averaging reduces variance) |

\* 95% CI excludes 0.

## 2. Interpretation of the sensitivity pattern

- **Reference standard (E3).** Under `gt_binary_simple_all`, which also includes non-US labellers,
  AI loss drops (0.0551) and H1 shrinks by about 37%. Part of the apparent harm of risk-targeted
  review therefore depends on where the reference standard draws the line on borderline findings.
  This is the label-indeterminacy problem. With only 129 test cases we cannot say which reference
  standard is "right".
- **Reader-population shift (E2).** Models fitted on teleradiology readers transfer to VinMac
  readers with the same direction and a smaller effect. With 668 reads, power is low. The analysis
  cannot separate a genuine transfer loss from noise.
- **Calibration of humans (E7).**
  - The review-all harm largely disappears once reader probabilities are Platt-recalibrated on
    development reads. Much of the "harm" is therefore a probability-scale mismatch: readers
    over-state some findings. It is not necessarily a decision-level failure.
  - Threshold-based error rates (FN 57% → 42%, FP 2.3% → 7.8%) show a real trade-off at the
    decision level as well.
  - Practical implication: oversight value depends on *how* the human's output is consumed.
- **Asymmetric costs (E9).** Review-all reduces false negatives. However, the false-positive
  increase is large enough that review-all stays costlier than AI alone even at FN:FP = 10. This
  rests on a Bayes threshold computed from the AI's dev-calibrated probability; other operating
  points could change it.

## 3. Limitations, updated against outcomes

| Threat (from plan) | What happened | Residual risk |
|---|---|---|
| A1: routing changes behaviour | Untestable here. | **High.** All policy values are retrospective. Behavioural study needed (M17). |
| Reference standard | H1 not robust (E3). | **High** for H1, lower for the review-all finding. |
| Equal-weight Brier | Positive-read and per-pathology analyses (S3) and E9 run. | Medium. No clinically validated loss used. |
| Hidden child pathologies = 0 | Kept as specified. | Low–medium. May inflate reader loss when parents are positive. |
| Design-3 order | E4 shows H1 unchanged. | Low. |
| Policy-fitting variance missing from CIs | Not implemented (bootstrap refits). Dev fold-seed range −0.0065 to −0.0074. | Medium. CIs are probably too narrow. |
| Few positives | Per-pathology CIs wide; only cardiomegaly significant. | High for per-pathology claims. These are descriptive only. |
| External validity | One AI model (CheXpert-trained), one case source, 2 reader populations. | High. No generalisation claimed. |
| Decision-time features without images | P4/P5 use 15 AI outputs, history flag and site only. | Medium. Richer features might predict V better (corr(V̂, V) = 0.16). |
| No patient demographics | No fairness claims. | — |
| Reading time | Observed seconds reported descriptively; E5 not run. | Medium. Cost-aware claims are not possible. |
| Researcher degrees of freedom | Freeze honoured; single run; one labelled post-hoc analysis. H3 and SESOI were added post-pilot but pre-freeze. | Low–medium. |

## 4. Additional limitations identified during the final evaluation

1. **The candidate method is not superior to a simpler baseline.** P4 ≈ P5 (post-hoc). The
   contribution is the *evaluation* (risk-based targeting is harmful; pooling inflates value), not
   a new algorithm.
2. **Low predictability of V.** corr(V̂, V) = 0.16. Read-level value of review is mostly noise
   given decision-time features. This bounds what any routing policy can achieve with these inputs.
3. **Reliance metrics come from a 0.5 threshold on continuous probabilities.** The reliance
   measures (S4) are sensitive to that threshold, and the paired Design-3 sample is small (285 pairs).
4. **No independent replication.** All analyses were run by the same (AI-assisted) analyst. The
   reviews in `review/` are self-reviews and are labelled as such.
5. **Brier difference scale.** Effect sizes of about 0.01 Brier are hard to translate into
   clinical consequences without a validated utility model. None is claimed.
6. **Possible shared bias between the reference standard and the AI.** The reference readers and
   the AI's training labels (CheXpert labels were derived from radiology reports) may share
   systematic tendencies. That would favour the AI. This cannot be tested with these data.

## 5. What would change the conclusions

- **A different reference standard or more adjudicated cases.** This could strengthen or remove H1.
- **A prospective study where routing is actually applied.** This could reveal behaviour change
  (vigilance, complacency) that the retrospective design ignores entirely.
- **Reader-specific recalibration in deployment.** E7 suggests this could turn review from
  harmful to neutral. It would then need its own prospective validation.
