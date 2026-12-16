# Hypothesis verdicts — final evaluation v1

Source: `results/final_v1/results.json`, from a single run on frozen commit `0554068` (originally `aebf054`; see `PROVENANCE.md`), completed on the first
attempt (`results/final_v1/ATTEMPTS.log`). Held-out block: 91 test readers × 129 test cases, giving
1701 AI-assisted reads. Inference uses a two-way pigeonhole bootstrap with B = 4000 and seed 20261217.
Holm correction is applied over {H1, H2, H3}. SESOI = 0.00117 Brier.

Hypotheses, the decision rule and SESOI were fixed in `research/hypotheses.md` and
`results/PROTOCOL_FREEZE.md` **before** the test block was loaded. Nothing below changes them.

## Confirmatory family

| | Contrast (b* = 0.25) | Estimate | 95% CI | p (raw) | p (Holm) | Pre-specified verdict |
|---|---|---|---|---|---|---|
| **H1** | θ_P5 − θ_P3c < 0 | −0.00792 | [−0.01525, −0.00186] | 0.0085 | **0.0255** | **Significant, as hypothesised, practically meaningful** (\|Δ\| ≈ 6.8 × SESOI) |
| **H2** | θ_P5 − θ_P2 < 0 | −0.00230 | [−0.00504, 0.00042] | 0.086 | 0.172 | **Inconclusive** |
| **H3** | θ_P5 − θ_P0 (two-sided; dev predicted > 0) | +0.00134 | [−0.00047, 0.00399] | 0.1915 | 0.1915 | **Inconclusive** |

Reference: θ_P0 (AI alone) = 0.0572. The oracle gain at b*, which cannot be attained, = 0.0108.

### What each verdict means, and what it does not mean

- **H1 supported (primary label).** Selecting reads for review by *estimated value of review*
  produces lower loss than selecting them by *calibrated AI risk*.
  - The mechanism is mostly that P3c actively selects reads where review **hurts**. At b*, its
    benefit per reviewed read is −0.036, while P5's is −0.005.
  - P3c − P0 = +0.0093 [0.0034, 0.0167]: risk-based selection is significantly **worse than no review**.
  - H1 is therefore a statement about *avoiding harmful review*. It does **not** say that P5 adds value.
- **H2 inconclusive.** We cannot claim that P5 targets better than random selection at b*. Exploratory
  budget curves show P5 < P2 with CIs excluding 0 at b = 0.50 and 0.75, but not at b*.
- **H3 inconclusive.**
  - The development pilot predicted that targeted review would be worse than AI alone (+0.0034). The
    test estimate has the same sign (+0.0013), but the CI includes 0.
  - We conclude neither that targeted review helps nor that it harms at b*.
  - The CI's upper bound (0.0040) exceeds SESOI, so practically relevant harm is not excluded. The
    lower bound (−0.0005) is smaller in magnitude than SESOI, so a practically relevant *benefit* is
    not supported by these data.

## Robustness of H1 (exploratory, pre-specified as E2/E3/E4)

| Analysis | H1 estimate | 95% CI | p (Holm within family) | Verdict |
|---|---|---|---|---|
| Primary (`gt_binary_simple_us`) | −0.0079 | [−0.0153, −0.0019] | 0.026 | supported |
| E3 alternative reference (`gt_binary_simple_all`) | −0.0050 | [−0.0117, 0.0007] | 0.276 | inconclusive |
| E2 site shift (fit on tele readers, evaluate on VinMac test reads; n = 668) | −0.0051 | [−0.0135, 0.0016] | 0.44 | inconclusive |
| E4 excluding Design 3 | −0.0075 | [−0.0159, −0.0009] | raw p 0.023 | direction preserved |

**H1 is directionally stable but not statistically robust** to the choice of reference standard or
to reader-site shift. Report it as "supported on the primary label, fragile under sensitivity
analyses". It is not an established finding.

## Secondary hypotheses (descriptive, no multiplicity correction)

| | Finding | Status |
|---|---|---|
| S1 complementarity | AI 0.0572 [0.045, 0.071] < AI-assisted reader 0.0714 [0.056, 0.089] < unassisted reader 0.0806 [0.063, 0.101]. Assisted − AI = +0.0141 [0.0065, 0.0235]. | Expectation met: **no complementarity**. The assisted reader is better than the unassisted reader on average but worse than AI alone. |
| S2 budget curves | No deployable policy has a lower point loss than P0 at any budget, except P4 (0.0569–0.0571 at b ≤ 0.25, a difference smaller than 0.0003). The oracle reaches 0.0447 at b = 0.5. | Large headroom; not captured. |
| S3 missed-finding harm | On 425 reads with ≥1 positive finding, H1 contrast = −0.0223 [−0.047, −0.0026]. Per pathology, only cardiomegaly is individually significant (−0.0208). | Supported on positive reads; heterogeneous by pathology. |
| S4 reliance (Design 3, 285 pairs, pooled over pathologies) | RAIR 0.41 (58/141) [0.24, 0.58]; RSR 0.77 (36/47) [0.51, 0.98]; over-reliance 0.52 (54/103); under-reliance 0.077 (123/1607). | Descriptive. Readers corrected toward a right AI less than half the time, and followed a wrong AI in about half of the opportunities. |

## Post-hoc observation (not pre-specified in the frozen protocol; added after results)

The secondary baseline P4 (learned deferral classifier) had a lower point loss than the candidate P5
at b*. A post-hoc check (`scripts/posthoc_p4.py` → `results/posthoc/p4_contrasts.json`) gives:

| Contrast | Estimate | 95% CI | Interpretation |
|---|---|---|---|
| P4 − P5 | −0.0016 | [−0.0042, 0.0004] | Not distinguishable |
| P4 − P0 | −0.0002 | [−0.0013, 0.0011] | Not distinguishable from AI alone |
| P4 − P3c | −0.0095 | [−0.0169, −0.0035] | Same pattern as H1 |

The candidate value-of-review policy is **not** shown to be better than a simpler deferral classifier.
The H1 result should be read as "learned review targeting avoids the harm of risk-based targeting",
not "P5 is the best method".

## Bottom line

- One of three confirmatory hypotheses is supported (H1). It is practically meaningful but fragile.
- The pre-specified (internally frozen), pilot-motivated question of whether any review beats AI alone (H3) remains open.
- The most robust findings are descriptive:
  - review-all is clearly worse than AI alone in this retrospective setting under Brier loss;
  - risk-based review targeting is worse than no review at moderate budgets.
