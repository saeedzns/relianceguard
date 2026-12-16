# Statistical analysis — final evaluation v1

This document reports *how* the final numbers were produced and how much they can bear. The
verdicts themselves are in `hypothesis_verdicts.md`, and the narrative is in `results.md`.

## 1. Data actually analysed

| Quantity | Value |
|---|---|
| Test readers / test cases | 91 / 129 (crossed hold-out; partition SHA-256 `ee4c1f8c…`) |
| AI-assisted reads (unit of analysis) | 1701 |
| No-AI reads (P1, descriptive only) | 1708 |
| Reads with ≥1 reference-positive target finding | 425 |
| Design-3 paired reads (S4) | 285 |
| Target pathologies | 6 (prevalence rule fixed in M2) |
| Reference label | `gt_binary_simple_us` (5 US board-certified radiologists) |

Model fitting used only the development block (136 readers × 195 cases). The off-diagonal blocks
(test readers × dev cases, dev readers × test cases) were not used for anything.

## 2. Estimand and estimator

The per-read loss under policy π at budget b is L_π = L0 + S_π·(L1 − L0), where S_π ∈ {0, 1}
indicates selection for review.
- For random review (P2), S is replaced by its expectation over 200 seeded draws.
- θ_π is the mean of L_π over the held-out reads. Contrasts are differences of these means
  computed on the same reads, so they are paired.

Interpretation rests on assumptions A1–A4 (`estimand_definition.md`):
- **A1 (no behaviour change under routing).** Readers would have behaved the same if their reads
  had been routed by a policy. This cannot be tested here.
- **A2.** Randomisation of the AI environment.
- **A3.** The reference standard is the truth.
- **A4.** No interference between reads.

The quantities are therefore **retrospective policy values on observed behaviour**, not causal
effects of deploying a policy.

## 3. Uncertainty

- **Two-way pigeonhole bootstrap** (Owen 2007).
  - Readers and cases are resampled independently; each read is weighted m_r·n_c.
  - B = 4000, seed 20261217. Every contrast uses the same weight matrix.
  - Percentile 95% CI.
  - Two-sided p = 2·min(P*(Δ ≤ 0), P*(Δ ≥ 0)).
- **What is held fixed.** Fitted policies, the AI model, the Platt calibrators and the review
  quotas are held fixed across replicates. The intervals therefore cover sampling variability of
  readers and cases **given the fitted policies**, not variability from refitting.
  - Model-fitting variability was assessed only on dev: three fold seeds gave H1 between −0.0065
    and −0.0074.
  - Bootstrap refits were planned but not implemented (the SAP wording was corrected in M9; see `statistical_analysis_plan.md`).
  - The CIs are therefore likely somewhat **too narrow** for the policy-learning question.
- **Multiplicity.**
  - Holm over the confirmatory family {H1, H2, H3}.
  - Secondary and exploratory analyses are uncorrected and labelled.
  - Within E2 and E3, Holm was applied over their own three contrasts for symmetry only.
- **Practical significance.** SESOI = 0.00117, which is 10% of the development-pilot oracle gain.
  It was fixed before the test block was loaded.
- **p = 0 entries.** These mean that no replicate crossed 0 (p < 1/4000). Report them as p < 0.00025.

## 4. Effect sizes in context

| Quantity | Value | Relative to θ_P0 = 0.0572 |
|---|---|---|
| H1 (P5 − P3c) | −0.0079 | −13.8% |
| P3c − P0 at b* | +0.0093 | +16.2% |
| Review-all − P0 | +0.0141 | +24.7% |
| Oracle − P0 at b* | −0.0108 | −18.9% |
| H3 (P5 − P0) | +0.0013 | +2.3% (n.s.) |

For a single binary finding, a Brier difference of 0.008 corresponds to roughly one extra
"confident miss" (loss ≈ 1) per 125 pathology-reads, or to many small probability shifts.
Secondary threshold-based error rates (threshold 0.5):
- Review-all raises the per-finding error rate from 6.6% to 10.5% (+3.8 pp [2.2, 5.5]).
- At b*, P5 has 1.3 pp fewer errors than P3c [0.1, 2.5].
- P5 has 0.4 pp more errors than P0 [0.1, 0.9]. On this secondary metric, targeted review is
  significantly worse than no review, unlike under Brier (H3 inconclusive).

## 5. Estimator diagnostics (test block)

| Diagnostic | Value | Reading |
|---|---|---|
| corr(R̂_AI, L0) | 0.68 | AI risk is fairly predictable |
| corr(R̂_review, L1) | 0.59 | Reader loss is moderately predictable |
| corr(V̂, V) | 0.16 | **Value of review is hard to predict**: a difference of two noisy predictions |
| corr(P3c score, V) | −0.21 | Risk-based targeting points the wrong way |
| Spearman(P5, P3c) | −0.76 | The two policies rank almost oppositely |
| Selection overlap P5/P3c at b* | 3.2% | Nearly disjoint review sets |
| Mean R̂_review − L1 | +0.0068 | Reader loss is slightly overpredicted |

The low corr(V̂, V) explains why P5 avoids harm but captures little of the oracle gain. Its main
effect is to *not* select the high-risk reads where readers tend to over-call.

## 6. Calibration of the AI (test block, raw CheXpert output, 10-bin ECE)

| Pathology | Prevalence | Mean AI prob. | ECE |
|---|---|---|---|
| Airspace opacity | 0.171 | 0.296 | 0.181 |
| Cardiomediastinal abn. | 0.132 | 0.188 | 0.099 |
| Atelectasis | 0.109 | 0.127 | 0.041 |
| Cardiomegaly | 0.031 | 0.151 | 0.126 |
| Pleural effusion | 0.039 | 0.080 | 0.054 |
| Consolidation | 0.047 | 0.073 | 0.059 |

The AI over-predicts several findings, which is why P3c uses dev-fitted Platt scaling. E1: raw
(P3) and calibrated (P3c) targeting do not differ (−0.0006 [−0.0026, 0.0011]). Recalibration does
not rescue risk-based targeting.

## 7. Threats to statistical validity

1. **Small number of independent units.** 91 readers × 129 cases. Positives for rarer pathologies
   number in the single digits per test case set, so per-pathology analyses are underpowered.
2. **Reference-standard dependence.** H1 loses significance under E3 (`hypothesis_verdicts.md`).
3. **Fixed-policy bootstrap.** See §3; the CIs probably understate total uncertainty.
4. **Single partition.** One crossed split. Another split could move H1 by an amount comparable to
   its CI half-width. We did not re-split, because that would mean re-using test data.
5. **Garden of forking paths.** Limited by the freeze. However, H3 and SESOI were set after the dev
   pilot (documented), and one post-hoc analysis (P4) was added after the results and is labelled
   as such.
6. **Brier on probabilities elicited from radiologists.** Reader probabilities are clustered at
   round values. Brier rewards calibration as much as discrimination, which disadvantages humans
   relative to the AI model (E7 addresses this).

## 8. Reproduction

```bash
uv venv .venv && uv pip install -r requirements.lock.txt -e .
python scripts/acquire_data.py && python scripts/build_dataset.py
python scripts/run_final_evaluation.py --dry-run   # writes to experiments/dryrun, never results/
python scripts/posthoc_p4.py                       # reads frozen outputs only
```

Running `run_final_evaluation.py` without `--dry-run` refuses to execute when
`results/final_v1/results.json` already exists. This is intentional.
