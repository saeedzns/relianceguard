# Methodological feasibility report — Collab-CXR

*Structural inspection only (schema, counts, design, missingness, and per-case prevalence of the
reference label). No human or AI performance was computed before the partition was fixed.
Inspection script: `scripts/inspect_structure.py`.*

## Facts established

| Check | Finding |
|---|---|
| Rows / columns | 2,717,728 × 43 (radiologist-session × case × pathology × environment) |
| Radiologists | 227 participants (plus 10 diagnostic-standard readers, excluded) |
| Cases | 324 historical chest X-rays |
| Reads (reader-session × case × environment), non-warm-up | 20,960: 10,480 with AI, 10,480 without |
| Duplicate read-pathology rows | 0 |
| AI-assisted reads per reader | median 30, range 30–120 |
| Distinct readers per case (AI reads) | mean 26.2, range 14–43 → **crossed reader × case structure** |
| Design 2 | each reader reads the same 60 cases in all 4 environments across 4 sessions (≥2-week washout) |
| Design 3 | 1,750 reader-case pairs read **unassisted first, then with AI** (order not counterbalanced) |
| AI predictions | `alg_pred` available for 15 pathologies, constant per case × pathology, present for every read (including no-AI reads, where it was not shown) |
| Reading time | `active_time` missing for 5 of 20,960 reads; median 130 s |
| Reference standard | `gt_binary_simple_us`: binarised average of 5 US board-certified radiologists (`gt_us_1..5`), constant per case × pathology, independent of participants; used by the authors' own cleaning code |
| Hierarchical schema | Level-1/2 pathologies are visible only if the parent finding is opened; when not visible the stored probability is 0 (100% of such rows) |

## Mandatory feasibility questions

| Question | Answer |
|---|---|
| Independent human decisions observed? | **Yes**: no-AI environments (all designs), and in Design 3 the same reader–case pair before AI. |
| AI-assisted human decisions observed? | **Yes**: 10,480 reads. |
| Outcomes under alternative oversight interventions observed? | **Partly.** For every AI-assisted read, the outcome *with review* (the reader's AI-assisted assessment) and the outcome *without review* (the AI alone) are both observed, because the AI output is deterministic per case. A policy that decides which reads are reviewed can therefore be evaluated **without imputing behaviour**, under assumption A1 below. Outcomes under *other* interventions (e.g. a different display, or selective routing that changes reader behaviour) are **not** observed. |
| Same cases assessed by multiple people? | **Yes**: about 26 readers per case. |
| Treatment assignment randomised? | **Yes**: information environment sequences were randomised within designs (Moehring2025CollabCXR). Design 3's AI read always comes second, so order is confounded there. |
| Support for counterfactual comparisons? | Within-read comparison (AI alone vs AI-assisted read) is fully supported. Policy contrasts are differences of observed per-read losses; no extrapolation is needed. |
| Review cost observed or hypothetical? | **Observed** reading time per read. Note: time is observed *after* the read, so a deployable policy cannot use it; a time budget needs a *predicted* cost. |
| Predictors available before the oversight decision? | AI probabilities for all pathologies; whether clinical history is available; reader pool (site). Not available: the reader's own assessment, reading time, reference labels. Images exist under a separate agreement and are not used. |
| Fairness-relevant attributes? | **No patient demographics.** Radiologist attributes (site, experience in the debrief survey) are not protected characteristics of decision subjects. Fairness-aware policy P6 is therefore **dropped**. Subgroup analysis is limited to case categories (pathology; reference-positive vs negative findings). |

## Target pathology set (fixed before any performance analysis)

Positive cases under the reference standard (of 324 cases): airspace opacity 52,
cardiomediastinal abnormality 43, atelectasis 36, cardiomegaly 14, pleural effusion 12,
consolidation 11, edema 6, bacterial pneumonia 4, rib fracture 3, pneumothorax 1, pleural-other 0,
lesion 0, shoulder fracture 0. Following the authors' convention we exclude "abnormal" and
"support device".

**Inclusion rule: AI-covered pathologies with ≥ 10 positive cases.** That gives 6 targets:
airspace opacity, cardiomediastinal abnormality, atelectasis, cardiomegaly, pleural effusion,
consolidation. Rationale: pathologies with 0–6 positives cannot support evaluation of missed
findings, and their Brier loss would measure false-positive probability mass only. This rule
uses label prevalence only. It was set before any human or AI performance was inspected.

## Identification assumptions (stated, not tested)

- **A1, no behaviour change under selective routing.** A reader's AI-assisted assessment of a
  case would be the same whether or not the case was selected by a routing policy. *This is the
  key untestable assumption.* Selective routing raises the base rate of AI errors among reviewed
  cases and may change reliance; reviewers might also infer that a routed case is "hard".
- **A2, representativeness.** Because environments were randomised, AI-assisted reads are a
  random sample of each reader's caseload (within design).
- **A3, reference standard.** `gt_binary_simple_us` stands in for truth. This is a diagnostic
  standard, subject to label indeterminacy (Schoeffer2025FAccT). Sensitivity: alternative
  standard `gt_binary_simple_all`.
- **A4, no interference.** One read's outcome does not depend on other reads' routing
  (no workload or fatigue effects from routing volume).

## Conclusion

A **retrospective, within-read policy benchmark** is identifiable under A1–A4, with crossed
reader × case dependence. Claims about prospective behaviour under a deployed routing system
are **not** identifiable; they are deferred to the proposed behavioural experiment.
