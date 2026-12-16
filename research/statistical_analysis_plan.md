# Statistical analysis plan

## Unit and dependence

- Unit of analysis: an AI-assisted read j (reader × case × environment × session).
- Reads are **crossed** within readers (about 30–120 reads each) and within cases (about 26
  readers each); Design 2 readers read the same case in both AI environments. Rows are therefore
  not independent, and an ordinary i.i.d. bootstrap would understate uncertainty (Owen2007Pigeonhole).

## Primary inference: two-way (pigeonhole) bootstrap

For a per-read paired difference d_j = loss_j(π₁) − loss_j(π₂), computed once on the held-out
block with policy selections fixed:

1. Resample held-out **readers** with replacement (counts m_r) and, independently, held-out
   **cases** with replacement (counts n_c).
2. Weight each read by w_j = m_{r(j)} · n_{c(j)}; the statistic is Σ w_j d_j / Σ w_j.
3. B = 4,000 replicates; seed 20261217.
4. 95% percentile CI. Two-sided bootstrap p-value = min(1, 2·min(Pr*(Δ ≤ 0), Pr*(Δ ≥ 0))).

This resamples both random factors, so it is conservative for crossed designs. It captures
sampling variability of readers and cases for the **fixed fitted policies**. It does **not**
capture variability from fitting the policies on development data. That is reported as a
limitation. Its size was probed only on development data: H1 and H3 point estimates across three
alternative cross-fitting fold seeds (`pilot_report.md`). Refits on bootstrap resamples were
planned but **not implemented**.

## Multiplicity

Confirmatory family {H1, H2, H3}: Holm–Bonferroni at α = 0.05 (H3 added after the dev pilot and before the freeze). Secondary and exploratory analyses
are unadjusted and are reported with CIs, not verdicts.

## Practical significance (SESOI)

SESOI = 10% of the reduction in expected loss that the **oracle** P7 achieves over AI-alone at
b* on the **development** pilot. In formula: |Δ| ≥ 0.10 · (θ_P0 − θ_P7)_dev. This is a fixed
number recorded at protocol freeze, chosen so that "practical" means capturing a non-trivial share
of the achievable benefit of targeting.

## Missing data

- Missing `active_time` (5 reads): affects only the exploratory time analysis; those reads are
  excluded there and counted.
- Hidden child pathologies (probability 0 by design): treated as the reader's assessment, not as
  missing.
- No other missingness in the analysed variables (verified by the data-validation tests).

## Effect sizes reported

Absolute Δ in Brier units; Δ as a percentage of θ_P0; and Δ as a share of the oracle gain.
Frozen SESOI value: 0.0011702485.

## Reliance metrics (S4)

Binary decisions at threshold 0.5 for readers and AI. For each target pathology, and pooled over
reads × pathologies with pigeonhole-bootstrap CIs:
- RAIR = #(initial wrong ∧ AI right ∧ final right) / #(initial wrong ∧ AI right)
- RSR  = #(initial right ∧ AI wrong ∧ final right) / #(initial right ∧ AI wrong)
- over-reliance = #(AI wrong ∧ final = AI) / #(AI wrong)
- under-reliance = #(AI right ∧ final ≠ AI) / #(AI right)

Denominators are reported. Agreement is not interpreted as trust.
