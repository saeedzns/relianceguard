# Scientific review (self-review, adversarial role)

**Recommendation if this were a workshop submission:** major revision. It is a sound benchmark
with honest reporting. The claims must stay narrow.

## Summary of the claim
On Collab-CXR, routing cases to radiologists by calibrated AI uncertainty increases loss relative
to AI alone. Routing by estimated value of review avoids that harm (H1). No routing policy
demonstrably improves on AI alone (H3 inconclusive).

## Strengths
- Crossed reader × case hold-out, with a protocol frozen before test access and a single final run
  with an attempt log.
- Negative and null results are reported prominently (H2, H3, P4 ≈ P5, E2/E3 fragility).
- Individual-reader evaluation is contrasted with pooled evaluation (E6). This shows a concrete
  way in which evaluation design inflates the apparent value of human oversight.

## Major concerns
1. **Novelty is modest.** Value-of-review triage (Okati 2021; Dvijotham 2023) and learning to
   defer on Collab-CXR (Sun et al. 2026; Agarwal et al. 2023) exist. The contribution is an
   *evaluation* result, not a method. The README and report must say this plainly. *Status:
   addressed in wording (research_gap.md, results.md §7); must be carried into the README and
   report.*
2. **A1 makes every policy value counterfactual-on-observed-behaviour.** The headline "risk-based
   routing is harmful" could reverse if routing changes vigilance. *Status: stated throughout;
   M17 proposes a test.*
3. **H1 is not robust** under E3 and E2. The abstract must not present H1 as an established
   finding. *Status: stated in verdicts; check the report abstract.*
4. **The loss function drives the story.** Brier penalises human probability-scale
   miscalibration. E7 shows that the review-all harm disappears after recalibration. A reader who
   only sees "review hurts" would be misled. *Status: E7 and E9 reported together with the
   headline.*
5. **The "harm" may partly be a reference-standard artefact.** The five US radiologists may share
   systematic tendencies with the AI's training labels (CheXpert labels were derived from reports
   at a single institution). This is not testable here. *Status: added to limitations (open).*

## Minor concerns
- With only 6 pathologies, per-pathology claims are underpowered.
- Design 3 reliance metrics depend on the 0.5 threshold.
- P4 was a "baseline" but performed at least as well as the candidate. Calling P5 the "candidate
  method" overstates its role; better wording is "the pre-specified primary policy".

## Are conclusions supported by the evidence?
- Review-all worse than AI alone under Brier on raw probabilities: **yes.**
- Risk-based routing worse than no review: **yes** (several budgets and cost ratios).
- P5 better than P3c: **yes, on the primary label only.**
- "Value-of-review routing is safe or beneficial": **not supported.**
