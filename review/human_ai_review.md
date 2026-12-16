# Human–AI interaction review (self-review, adversarial role)

## Framing checks
| Check | Verdict |
|---|---|
| Is agreement with the AI described as trust? | No. S4 explicitly says "behaviour, not trust". Keep this in the report. |
| Is retrospective simulation presented as observed behaviour under routing? | No. A1 is stated, but the README and summary must repeat it. |
| Are radiologists described as "worse than AI" in general? | Must avoid this. The finding is specific to this AI model, these cases, this reference standard and Brier on raw probabilities. E7 shows recalibrated readers are not worse when reviewing everything. |
| Is "human oversight is harmful" implied? | Risk of misreading. The correct framing is that *how* oversight is targeted and consumed determines its value. Naive uncertainty-based targeting can be counter-productive. |

## Substantive comments
1. **Appropriate reliance metrics (Schemmer et al. 2023)** are computed only in Design 3, where
   the unassisted read precedes the assisted one. The order is fixed, so learning, fatigue and
   anchoring are confounded with AI exposure. These are descriptive only.
2. **Over-reliance ≈ 0.52 on 103 wrong-AI opportunities** is the most HCI-relevant number. It
   should be connected to automation bias and Article 14(4)(b) carefully, without claiming
   regulatory compliance or non-compliance for any real system.
3. **Under-reliance is low (7.7%)** mostly because readers usually agree with the AI. In a setting
   where the AI is better on average, the low rate is not evidence of good calibration of reliance.
4. **Missing human factors.** Collab-CXR has no explanation interface, no time pressure
   manipulation and no feedback. The routing conclusions say nothing about explanation design.
5. **Accountability.** If the routing policy decides who reviews what, responsibility for missed
   findings on unreviewed cases shifts to the system designer. The report should discuss this as a
   governance consideration, not a solved problem.
6. **Fairness.** No patient demographics are available. Reader-site shift (E2) is a robustness
   check, not a fairness analysis. This is stated correctly; keep it that way.

## Recommendation
The human–AI framing is careful in the research documents. The risk lies in the shorter outputs
(README, one-page summary), where nuance gets compressed. Review those
specifically.
