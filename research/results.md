# Results — RelianceGuard final evaluation v1

> Retrospective, simulation-based policy benchmark on observed radiologist behaviour (Collab-CXR).
> No new participants were recruited. All "policies" are counterfactual selections over reads
> that were actually performed. Whether these values would hold if a policy were actually used
> for routing is **not** identified (assumption A1).

**Research question.** Under a fixed review budget, which reads should a human reviewer see so
that the joint human–AI decision has the lowest expected loss? In particular, is calibrated AI
risk, the common default, a good targeting signal?

## 1. Headline findings

1. **Review on its own did not help here.**
   - On held-out reads, the AI alone (Brier 0.0572) outperformed the AI-assisted radiologist
     (0.0714). The difference is +0.0141 [0.0065, 0.0235].
   - The unassisted radiologist was worse still (0.0806).
   - Reviewing every case increased loss by about 25% relative to AI alone.
2. **Risk-based review targeting was harmful.**
   - Sending the 25% "riskiest" reads (by calibrated AI uncertainty, P3c) to the reader raised loss
     by +0.0093 [0.0034, 0.0167] over not reviewing at all.
   - On 61% of the reads P3c selected, review made the loss worse.
3. **Value-of-review targeting avoided that harm (H1 supported).**
   - P5 − P3c = −0.0079 [−0.0153, −0.0019], Holm p = 0.026, above SESOI.
   - The result is **not robust** to the alternative reference standard (E3) or to reader-site
     shift (E2): same direction, CIs include 0.
4. **No deployable policy demonstrably beat AI alone (H3 inconclusive).**
   - P5 − P0 = +0.0013 [−0.0005, 0.0040].
   - The unattainable oracle shows 0.0108 of headroom at the same budget, so the limitation lies
     in predicting *when* review helps (corr(V̂, V) = 0.16), not in the absence of helpful reviews.
     62.6% of reads would have improved with review.
5. **Evaluation design changes the conclusion.**
   - Pooling readers into a "meta-expert" (E6) turns review from harmful (0.0714 vs AI 0.0602 on
     matched units) to helpful (0.0534).
   - Recalibrating readers' probabilities on development data (E7) removes the review-all harm
     (+0.0018 [−0.0083, 0.0137]).
   - Conclusions about human oversight are therefore sensitive to aggregation and to the loss
     function. That sensitivity is itself a finding.

## 2. Budget curves (S2)

Mean Brier loss on 1701 held-out AI-assisted reads. Lower is better. P7 is the unattainable oracle.

| b | P0 AI | P2 random | P3 conf. | P3c cal. risk | P4 deferral | **P5 value** | P7 oracle |
|---|---|---|---|---|---|---|---|
| 0 | 0.0572 | 0.0572 | 0.0572 | 0.0572 | 0.0572 | 0.0572 | 0.0572 |
| 0.05 | 0.0572 | 0.0581 | 0.0601 | 0.0607 | 0.0571 | 0.0575 | 0.0523 |
| 0.10 | 0.0572 | 0.0586 | 0.0617 | 0.0616 | 0.0571 | 0.0576 | 0.0501 |
| 0.20 | 0.0572 | 0.0602 | 0.0653 | 0.0651 | 0.0569 | 0.0580 | 0.0473 |
| **0.25** | 0.0572 | 0.0609 | 0.0659 | 0.0665 | 0.0570 | **0.0586** | 0.0464 |
| 0.50 | 0.0572 | 0.0645 | 0.0698 | 0.0700 | 0.0593 | 0.0603 | 0.0447 |
| 0.75 | 0.0572 | 0.0680 | 0.0716 | 0.0714 | 0.0632 | 0.0625 | 0.0482 |
| 1.00 | 0.0572 | 0.0714 | 0.0714 | 0.0714 | 0.0714 | 0.0714 | 0.0714 |

Oversight-efficiency metrics at b* = 0.25 (each policy reviews 25.7% of reads, because the
quota is rounded per reader):

| Policy | Benefit per reviewed read | Unnecessary reviews (V ≤ 0) | Missed beneficial reviews | Review seconds |
|---|---|---|---|---|
| P3 | −0.034 | 60% | 889 | 96,695 |
| P3c | −0.036 | 61% | 893 | 97,366 |
| P4 | +0.001 | 13% | 682 | 39,536 |
| P5 | −0.005 | 22% | 724 | 47,469 |
| P7 oracle | +0.042 | 0.5% | 629 | 68,934 |
| P2 random | −0.014 | — | — | — |

Risk-based policies also send the **slowest** reads to review, roughly twice the reader time of
P4/P5. This descriptive observation is consistent with these reads being genuinely ambiguous.

## 3. Confirmatory hypotheses

See `hypothesis_verdicts.md`.
- H1 is supported (fragile).
- H2 is inconclusive (P5 − P2 = −0.0023 [−0.0050, 0.0004]).
- H3 is inconclusive.

## 4. Where the harm sits (S3)

- **Reads with at least one true finding (n = 425).** H1 contrast = −0.0223 [−0.047, −0.0026].
  The benefit of avoiding risk-targeted review is about three times larger here than on average.
- **Per pathology.** The assisted reader is worse than the AI for every target pathology:
  - cardiomediastinal 0.109 vs 0.082;
  - cardiomegaly 0.076 vs 0.041;
  - effusion 0.023 vs 0.013;
  - atelectasis 0.081 vs 0.071;
  - consolidation 0.033 vs 0.030;
  - airspace opacity is essentially tied (0.106 vs 0.107).
- **H1 by pathology.** Significant only for cardiomegaly (−0.021 [−0.036, −0.008]). The other five
  pathologies have negative point estimates with CIs spanning 0.
- **Threshold error rates.** Review-all lowers the false-negative rate from 57% to 42% but raises
  the false-positive rate from 2.3% to 7.8%.
  - Under symmetric costs, the extra false positives dominate.
  - Under asymmetric costs (E9, Bayes threshold), review-all remains costlier than AI at FN:FP = 1,
    2 and 10, and is inconclusive at 5.
  - P3c-selected review was always costlier than P5-selected review.

## 5. Appropriate reliance (S4, Design 3; behaviour, not trust)

Pooled over six pathologies on 285 sequential unassisted → assisted read pairs (threshold 0.5):

| Measure | Estimate | n/N | 95% CI |
|---|---|---|---|
| RAIR (initially wrong, AI right → switched to right) | 0.41 | 58/141 | [0.24, 0.58] |
| RSR (initially right, AI wrong → stayed right) | 0.77 | 36/47 | [0.51, 0.98] |
| Over-reliance (final answer agreed with a wrong AI) | 0.52 | 54/103 | — |
| Under-reliance (final answer disagreed with a correct AI) | 0.077 | 123/1607 | — |

Readers adopted correct AI advice less than half the time when they needed it, and ended up agreeing
with incorrect AI advice about half the time it was wrong. Under-reliance is low (7.7%), mostly because
readers usually agreed with the AI in the first place.
These rates describe agreement behaviour at a fixed threshold. They are not a measure of trust, and
denominators for rarer pathologies are small (for example, cardiomegaly RSR is 2/2).

## 6. Robustness and sensitivity

| Analysis | Key result | Effect on conclusions |
|---|---|---|
| E1 raw vs calibrated risk | P3 − P3c = −0.0006 [−0.0026, 0.0011] | Calibration does not rescue risk targeting |
| E2 site shift (668 VinMac reads) | H1 −0.0051 [−0.0135, 0.0016] | H1 not robust to reader population |
| E3 alternative reference | H1 −0.0050 [−0.0117, 0.0007]; θ_P0 0.0551 | H1 not robust to reference standard |
| E4 exclude Design 3 | H1 −0.0075 [−0.0159, −0.0009] | Order effects do not drive H1 |
| E6 pooled meta-expert | Pooled review-all 0.0534 < AI 0.0602 | Pooling inflates the apparent value of review |
| E7 dev-recalibrated reader | Review-all − AI = +0.0018 [−0.0083, 0.0137] | Harm is largely a calibration effect |
| E8 abstaining P5+ | Reviews 2.1% of reads; vs P0 +0.0004 [−0.0002, 0.0018] | Learned model rarely predicts benefit |
| E9 asymmetric costs | Review-all costlier at FN:FP 1, 2, 10 | Harm is not only an artefact of Brier |
| Post-hoc P4 | P4 − P5 = −0.0016 [−0.0042, 0.0004]; P4 − P0 = −0.0002 | Candidate P5 is not better than a simple deferral classifier |
| E5 time budget | **Not run** | — |

## 7. Negative and null results (reported deliberately)

- H2 and H3 are not supported.
- The candidate method (P5) did not beat AI alone at any budget. At b = 0.50 and 0.75 it was
  significantly **worse** (+0.0030 and +0.0053).
- P5 was not distinguishable from the simpler learned-deferral baseline P4.
- H1 does not survive two pre-specified sensitivity analyses.
- The development-pilot prediction for H3 (harm) was directionally consistent but not confirmed.

## 8. Interpretation for human oversight

In this dataset, the intuitive rule "send the cases the AI is unsure about to the human" was the
worst targeting rule tested. It was worse than random review and worse than no review. Where the AI
is uncertain, radiologists also tend to be miscalibrated or over-call. Any review-routing rule
should therefore be evaluated against **AI alone**, on **individual** (not pooled) decision-makers,
and under the deployment loss. It should not be evaluated only against other routing rules.

These are retrospective estimates on one dataset, one AI model and one reference standard. They do
not establish that any routing policy is safe or beneficial in clinical practice, and they say
nothing about how routing itself would change reader behaviour (`future_behavioural_experiment.md`).
