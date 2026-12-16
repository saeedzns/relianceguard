# Future behavioural experiment (M17): does risk-aware routing change human reliance?

> **Status: proposal only.** No participants have been recruited, no data collected, and no ethics
> approval sought or obtained. All numbers below are planning assumptions. They are not results.

## 1. Why this experiment is needed

The retrospective benchmark rests on assumption **A1**: a reader behaves the same way on a read
whether every case is sent for review or only a routed subset. A1 cannot be tested with Collab-CXR.
It is also the assumption most likely to fail.
- **Selection signalling.** Being shown only "flagged" cases may raise vigilance, or may make the
  reader defer more.
- **Base-rate shift.** Routed cases are enriched for AI uncertainty, which changes how often the
  reader disagrees with the AI.
- **Workload.** Fewer cases may mean more time and attention per case.

The key retrospective finding is that risk-routed review hurts, while value-of-review routing
roughly breaks even. Whether that holds depends on how people respond to being routed.

## 2. Research questions

- **RQ-B1 (primary).** For the same cases, does a reader's loss differ when the case arrives via a
  routing policy rather than within a review-all worklist? (Direct test of A1.)
- **RQ-B2.** Does disclosing *why* a case was routed change appropriate reliance (RAIR, RSR)? The
  disclosure conditions are "AI uncertain" vs "predicted that your review adds value" vs no reason.
- **RQ-B3.** Does the prospective policy value θ_π (actual routing) match the retrospective
  estimate computed from review-all behaviour?

## 3. Two candidate studies

| | Study A: clinical readers | Study B: online analogue task (preferred first step) |
|---|---|---|
| Participants | Radiologists or residents | Adult lay participants via a research panel |
| Task | Chest X-ray findings with CheXpert-style AI output, on de-identified images whose licence permits this use (image availability and licence for the Collab-CXR cases **not yet verified**) | Structured prediction task with a calibrated AI advisor and known ground truth |
| Strength | Ecological validity; directly tests this project's A1 | Affordable, fast, adequately powered; isolates the routing mechanism |
| Weakness | Cost and recruitment; few readers available | Generalisation to experts not guaranteed |
| Suggested order | Second, after Study B, with clinical collaborators | First |

## 4. Design (both studies)

- **Within-participant crossover.** Two sessions, *Routed* and *Review-all*, in counterbalanced
  order, with a washout or different case sets per session (Latin square over case sets).
- **Routing arms (between participants).** P3c-style "AI uncertain" routing vs P5-style
  value-of-review routing. Routing uses models trained **before** the study on an independent
  sample.
- **Disclosure factor (between participants, RQ-B2).** Reason shown vs not shown.
- **Primary outcome.** Per-read Brier loss of the final human probability on the *routed* cases,
  compared with the same cases in the Review-all session (read by other participants, in
  counterbalanced order).
- **Secondary outcomes.**
  - RAIR, RSR and over- and under-reliance (initial-then-final protocol, as in Design 3).
  - Time per case.
  - Self-reported trust (measured separately and never equated with agreement).
- **Incentives (Study B).** Proper-scoring-rule bonus, so probabilities are incentive-compatible.

## 5. Sample size (planning)

Variance components were estimated from the retrospective held-out per-read outputs with a crossed
random-effects model (`results/final_v1/per_read_outputs.csv`; planning use only):

| Component (reader Brier L1) | Variance |
|---|---|
| Case | 0.0069 |
| Reader | 0.00028 |
| Residual | 0.0039 |

Assumptions:
- **Contrast.** For reader r, D_r = mean L1(routed) − mean L1(review-all) over k routed cases per
  session. With counterbalanced case sets, case effects cancel in expectation.
  Var(D̄) ≈ (2σ²_rc + 2σ²_e / k) / R.
- **Reader × condition variance σ²_rc.** Unknown; assumed equal to the reader variance (0.00028).
  This term dominates the calculation and must be estimated in a pilot.
- **SESOI δ.** 0.01 Brier, about the size of the retrospective H1 effect and about 14% of the
  mean assisted-reader loss.
- **Test.** Two-sided α = 0.05, power 0.80, so SE(D̄) ≤ δ / 2.80.

| Routed cases per session (k) | Readers needed per routing arm (R) |
|---|---|
| 20 | ≈ 75 |
| 40 | ≈ 60 |
| 80 | ≈ 52 |

Consequences:
- **Study A.** About 60 radiologists per arm is unrealistic. A clinical study should target a
  larger effect, or be framed as estimation with a precision target rather than a powered test.
- **Study B.** With two routing arms × two disclosure conditions × about 75 participants, it needs
  roughly 300 participants. This is feasible.
- **Before confirming.** Brier losses are skewed and bounded, so run a simulation-based power
  analysis (resampling the pilot) before any preregistration.

## 6. Analysis plan (to preregister before data collection)

- **Model.** Mixed-effects model of per-read loss with crossed random intercepts for participant
  and case; fixed effects for condition, order and routing arm; a random slope for condition by
  participant.
- **Uncertainty.** Two-way bootstrap as a robustness check.
- **Confirmatory family and SESOI.** Fixed in advance, with Holm correction over RQ-B1 (primary)
  and the RQ-B2 disclosure contrast.
- **RQ-B3.** Compare the prospective policy value with the retrospective estimate computed from
  the Review-all session. The difference directly quantifies the bias from violating A1.

## 7. Ethics and responsible conduct

- Ethics review board approval is required before any recruitment. None has been sought.
- **Informed consent.** Participants are told that some AI advice may be wrong. Debrief after the
  study.
- **Study B.** Pay at least the platform's fair-pay guidance; collect no clinical or sensitive
  personal data.
- **Study A.** Use only de-identified public images under their licence. No patient-facing use.
- **Data management.** Preregistration, open materials, and anonymised participant-level data only
  where consent allows.

## 8. Relation to the broader research agenda

This proposal moves the project from *retrospective policy evaluation* to *causal evidence on how
oversight design shapes reliance*. That is the gap the retrospective analysis cannot close, and it
is central to human-oversight requirements such as EU AI Act Art. 14(4)(b) (awareness of
automation bias).
