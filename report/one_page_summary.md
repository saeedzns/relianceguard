---
title: "RelianceGuard — one-page summary"
---

> Independent, AI-assisted research prototype. Not affiliated with or endorsed by any university, hospital or the dataset's authors. Retrospective analysis of public data; no clinical claims.

**Question.** If only some AI-assisted decisions can be reviewed by a human, which ones should be?
Is "review what the AI is unsure about" a good rule?

**Data.** Collab-CXR {{10.1038/s41597-025-05054-0}}: 227 radiologists and 324 chest X-rays, with
randomised AI assistance (CC BY 4.0).

**Design.**
- Policies send a fixed 25% of each radiologist's AI-assisted reads to that radiologist; the AI
  decides the rest.
- Evaluation is on 91 unseen radiologists × 129 unseen cases (1701 reads).
- Uncertainty comes from a two-way bootstrap over readers and cases {{10.1214/07-AOAS122}}.
- The protocol was frozen before a single final run; the attempt is logged and the files are
  hash-verified.

**Findings (Brier loss, lower is better).**

| | Result |
|---|---|
| AI alone vs AI-assisted radiologist (review all) | 0.057 vs 0.071: review hurt on average |
| Route by calibrated AI uncertainty vs no review | +0.009 [0.003, 0.017]: **worse than no review** |
| H1 value-of-review routing vs uncertainty routing | −0.008 [−0.015, −0.002], Holm p = 0.026: **supported, but not robust** to the alternative reference or site shift |
| H2 vs random review | inconclusive |
| H3 vs AI alone | +0.001 [−0.0005, 0.004]: inconclusive; no policy beat AI alone |
| Pooled "meta-expert" evaluation | turns review from harmful to helpful: **evaluation design drives the conclusion** |
| Readers' probabilities recalibrated | review-all harm disappears |
| Reliance (Design 3) | adopted a correct AI 41% of the time; agreed with a wrong AI 52% of the time |

**Take-aways for human oversight.**
1. Uncertainty-based routing can be worse than no oversight, because the human's errors cluster
   where the AI is uncertain.
2. Evaluate oversight against AI alone, on individual decision-makers, under the deployment loss.
3. Retrospective results assume routing does not change behaviour. A preregistered behavioural
   experiment is proposed to test this.

**Honest scope.**
- This is an evaluation benchmark, not a new method; the simpler deferral baseline performed as
  well as the primary policy.
- One dataset and one AI model.
- The reviews are self-reviews.

**References.** {{BIBLIOGRAPHY}}
