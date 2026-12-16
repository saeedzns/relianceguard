# Pilot report (M8) — EXPLORATORY, development block only

> All numbers here come from the **development block** (136 readers × 195 cases; 3,783
> AI-assisted reads, 3,823 unassisted reads). Policy scores are **out-of-fold**, from a 5 × 5
> crossed cross-fit in which each scored read's reader *and* case were unseen during fitting.
> The final-evaluation block was not accessed. These results informed protocol refinements and
> are **not** confirmatory evidence. Source: `experiments/pilot/` (1,000 bootstrap replicates).

## 1. Pipeline verification

| Check | Result |
|---|---|
| Budget enforcement per worklist | unit-tested; observed review rates equal the quota |
| Oracle P7 at b = 1 equals review-all | 0.0856 = 0.0856 ✓ |
| Random policy P2 is linear in b between P0 and review-all | 0.0625 → 0.0856, approximately linear ✓ |
| All policies equal P0 at b = 0 | ✓ |
| Leakage | out-of-fold scoring over readers and cases; policy inputs restricted to decision-time columns (test-enforced) |
| Runtime (4 CPU, no GPU) | 25 cross-fits: 1.2 s; full evaluation with bootstrap: 15 s |
| Final-runner rehearsal (dry run) | first attempt **failed** on a missing config key (`sesoi`), was logged, fixed, and rerun successfully in 58 s. This is why the rehearsal exists. |

## 2. Main exploratory findings (development)

Mean per-read Brier loss over 6 target pathologies:

| | Loss | 95% CI (two-way bootstrap) |
|---|---|---|
| AI alone (P0) | 0.0625 | 0.0535–0.0731 |
| AI-assisted reader, all reads reviewed | 0.0856 | 0.0726–0.1001 |
| Unassisted reader (no-AI reads) | 0.0955 | 0.0803–0.1119 |

- **Review is harmful on average.** Review-all minus AI alone = +0.023 (CI 0.015–0.032), even
  though review helps on 56% of reads. Where it hurts, it hurts more.
- **No deployable policy beat AI alone at any budget.** The oracle shows targeting has potential
  (0.0508 at b = 0.25), but decision-time information recovers little of it:
  corr(V̂, V) = 0.13.
- **Confidence-targeted review is the worst targeting.** corr(P3c score, V) = −0.17: the
  AI-uncertain cases are those where AI-assisted readers lose most. P5 ranks almost opposite to
  P3c (Spearman −0.67; 10% selection overlap at b*).
- At b* = 0.25: H1 (P5 − P3c) = −0.0074 [−0.0133, −0.0023]; H2 (P5 − P2) = −0.0025
  [−0.0047, −0.0002]; P5 − P0 = +0.0034 [+0.0014, +0.0060].
- **Stability.** Across three alternative fold seeds, H1 ranged −0.0065 to −0.0074 and P5 − P0
  ranged +0.0034 to +0.0044.
- **Error rate at 0.5 (secondary).** AI 7.7% vs review-all 12.7%. Review **lowers the
  false-negative rate** (0.60 → 0.41) but **raises the false-positive rate** (0.027 → 0.10).
- **E9 asymmetric costs.** With the AI thresholded at the Bayes threshold of its dev-recalibrated
  probability, review-all remains costlier than AI alone at FN:FP = 1, 2, 5 and 10.
- **E7 recalibrated reader** (in-sample on dev, so optimistic). After per-pathology Platt
  recalibration of reader probabilities, review-all minus AI = +0.0017 [−0.007, 0.010]. Much of
  the Brier harm may be a probability-*scale* effect. This must be confirmed out-of-sample.
- **E6 pooling.** Averaging about 9.7 readers per case × environment cuts review-all loss from
  0.0856 (individual) to 0.0568, **below** the AI's 0.0620. The share of units where review helps
  rises from 56% to 67%. Pooled "meta-expert" evaluation can therefore make human review look
  beneficial when individual review is not. This directly concerns how Sun2026L2DG-style results
  should be read.
- **Design-3 reliance** (635 pairs; pooled over pathologies): RAIR 0.59, RSR 0.64,
  over-reliance 0.51 (of AI-wrong instances), under-reliance 0.09 (of AI-right instances).

## 3. Refinements adopted for the frozen protocol (decided on development data only)

1. **Added confirmatory H3: P5 vs AI alone (two-sided).** Without it, a significant H1 could be
   misread as "targeted review helps". Holm correction is now over {H1, H2, H3}.
2. **Implemented the pre-specified secondary thresholded-error outcome**, with FN/FP rates.
3. **Added exploratory E7** (dev-fitted reader recalibration, applied out-of-sample to test),
   **E8** (abstaining P5+), and **E9** (asymmetric costs with a cost-optimised AI).
4. **SESOI fixed** = 0.10 × dev oracle gain = **0.00117** Brier units.
5. **E5 (time-budget knapsack) is not run**, for lack of time. Observed review seconds per policy
   are reported instead.
6. **No change** to the primary hypothesis, budget, outcome, partition or model hyperparameters.

## 4. Is the primary comparison still meaningful?

Yes, but only alongside H3. The scientifically important question has shifted from "which
targeting is best?" to "does targeted human review add value over the AI at all, and if not, why?"
Both are pre-specified before the test block is read.
