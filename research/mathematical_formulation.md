# Mathematical formulation

Notation follows `estimand_definition.md`. K = six target pathologies; read j = (r, c, e, s).

## 1. Expected value of review

For decision-time information x_j:

  R_AI(x)     = E[ L⁰ | x ] = (1/|K|) Σ_k E[(a_k − Y_k)² | x]
  R_review(x) = E[ L¹ | x ] = (1/|K|) Σ_k E[(P_k − Y_k)² | x]
  V(x)        = R_AI(x) − R_review(x)

Here Y_k is the reference label and P_k the AI-assisted reader's reported probability (random,
because the reader is unknown at routing time).

**AI-risk component.** If q_k(x) = Pr(Y_k = 1 | x) and the AI probability a_k is a known number,

  E[(a_k − Y_k)² | x] = q_k(x)(1 − a_k)² + (1 − q_k(x)) a_k².

If the AI were calibrated (q_k = a_k), this reduces to a_k(1 − a_k), the raw-confidence score
used by P3. P3c replaces q_k by a recalibrated estimate q̂_k(a_k) (Platt scaling per pathology,
fitted on development cases).

**Reviewer component.** R̂_review(x) = (1/|K|) Σ_k m̂_k(x), where m̂_k regresses the observed
per-read squared error (p_{jk} − y_{ck})² on decision-time features (natural-spline basis of
a_k, clinical-history flag, reader site) with ridge penalty, fitted on development reads.

## 2. Budgeted selection

Per reader worklist W_r with budget n_r(b) = ⌊b|W_r| + ½⌋:

  maximise Σ_{j∈W_r} z_j V̂(x_j)  subject to  Σ_j z_j ≤ n_r(b),  z_j ∈ {0,1}.

With unit costs this knapsack is solved exactly by taking the n_r(b) largest scores. That is
O(|W_r| log |W_r|). (Ties are broken by a fixed hash of the read ID.) Note: the optimum takes the top-n by V̂ **even if V̂ < 0**,
because the budget is a review *quota*. Variant "P5+" (exploratory) reviews only reads with
V̂ > 0, so it may use less than the budget.

**Time budget (exploratory).** With cost c_j, the problem is a 0/1 knapsack. Observed time is
not known at routing time, so a deployable variant would use a predicted cost ĉ(x) and a greedy
ratio V̂/ĉ. This is reported as exploratory only.

## 3. Relation to existing methods (not novel)

- **Selective prediction / confidence routing** (Geifman & El-Yaniv): score = AI uncertainty.
  This equals R_AI under calibration and assumes a constant R_review.
- **Learning under triage** (Okati et al.): the optimal triage threshold is on the difference
  of model and human losses, i.e. V(x). P5 is a plug-in estimate of that rule.
- **Learning to defer** (Madras et al.; Mozannar & Sontag): P4 is a two-stage L2D-style
  rejector trained to classify 1{V > 0}. It ignores the magnitude of V.
- **Value of information**: V(x) is the expected loss reduction from acquiring the reviewer's
  assessment. Unlike a classical VOI calculation, the "information" is a human judgement whose
  quality depends on x.

## 4. Why decomposition can help, and when it cannot

P3c targets high AI risk, implicitly assuming review quality is the same everywhere. If the
AI-assisted reader's loss also rises where AI risk is high (both struggle on hard cases), V can
be small exactly where R_AI is large. P5 can then select better reads. If reader loss is roughly
constant in x, P5 and P3c rank nearly identically and Δ ≈ 0. **Δ ≈ 0 is therefore an
informative outcome**: it would mean that modelling the reviewer adds little beyond calibrated
AI risk *given the information available at routing time*.

## 5. Computational complexity

Fitting is a ridge regression and Platt scaling: O(n·d²), well under a second on CPU for
n ≈ 4,000 reads and d ≈ 50. Scoring is O(n·d); selection is O(n log n).
