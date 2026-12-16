---
title: "Who should look again? A budget-constrained, individual-reader evaluation of review-routing policies on real radiologist–AI interaction data"
subtitle: "RelianceGuard — technical report v1"
author: "Saeed (independent researcher; GitHub: saeedzns)"
date: "December 2026"
---

> **Independent, AI-assisted research prototype. Not affiliated with or endorsed by any university, hospital or the dataset's authors.** This is a retrospective analysis of a public dataset. It
> involved no new participants, needed no ethics approval and received none, and it makes no
> clinical claims.

## Abstract

Human oversight of AI is often implemented as *selective review*: a human re-examines the cases
the AI is least sure about. We ask whether this is a good use of a limited review budget. We use
Collab-CXR {{10.1038/s41597-025-05054-0}}, a public randomised experiment with 227 radiologists
reading 324 chest X-rays with and without AI assistance. On this data we compare review-routing
policies that send a fixed share of each radiologist's AI-assisted reads to that radiologist;
every other read is decided by the AI alone. Evaluation follows three rules:
- policies are evaluated on radiologists and cases unseen during development (crossed hold-out);
- policies are compared at equal budgets;
- uncertainty is estimated with a two-way reader × case bootstrap {{10.1214/07-AOAS122}}.

A protocol was frozen before the single final run. Findings on the held-out block (91 readers,
129 cases, 1701 reads):
- **Review hurts on average here.** Under per-read Brier loss, AI alone (0.057) outperformed the
  AI-assisted radiologist (0.071).
- **Routing by calibrated AI uncertainty was the worst strategy.** At a 25% budget it raised loss
  above no review (+0.009, 95% CI 0.003–0.017).
- **Routing by an estimated value of review avoided this harm.** It beat calibrated-risk routing
  (−0.008, CI −0.015 to −0.002; Holm p = 0.026). This primary result did not survive the
  alternative reference standard or reader-site shift.
- **No routing policy demonstrably beat AI alone.**
- **Evaluation choices change the conclusion.** Pooling readers into a "meta-expert" turns review
  from harmful to helpful. Recalibrating readers' probabilities removes the harm.

We argue that review routing should be evaluated against AI alone, on individual decision-makers,
under the deployment loss. A behavioural experiment is needed to test whether routing itself
changes reliance.

## 1. Introduction

Regulation increasingly requires that high-risk AI systems be overseen by people who can remain
aware of automation bias (EU AI Act, Art. 14(4)(b)). Oversight is not free, so in practice it is
rationed. A common design sends the cases the AI is unsure about to a human. This design rests
on an implicit assumption: where the AI is uncertain, a human adds value. Research on
complementarity {{10.1080/0960085x.2025.2475962}} {{10.1145/3411764.3445717}} and on appropriate
reliance {{10.1145/3581641.3584066}} {{10.1613/jair.1.15873}} suggests this need not hold. Humans
may over-rely on the AI {{10.1177/0018720810376055}}, and their errors may be correlated with the
AI's own. Policy scholarship has also questioned whether human-oversight mandates deliver the
protection they promise {{10.1016/j.clsr.2022.105681}}.

The learning-to-defer and triage literatures {{arXiv:2006.01862}} {{arXiv:2103.08902}}
{{arXiv:1903.12220}} {{10.1038/s41591-023-02437-x}} formalise the alternative: route by the
*value of review*, the expected loss reduction from involving the human. Learning-to-defer has
already been applied to Collab-CXR {{arXiv:2609.26384}}, and assignment of cases to humans, AI or
both has been studied on the same experiment {{10.3386/w31422}}. **Our contribution is therefore
not a new method.** It is an evaluation that adds four deployment constraints, each of which can
change the conclusion:
1. a **fixed per-reader review budget**;
2. **individual** reviewers rather than a pooled meta-expert;
3. **unseen readers and unseen cases** at test time;
4. inference that respects the **crossed** reader × case dependence.

**Research question.** When a fixed share of each radiologist's AI-assisted worklist can be
reviewed and the AI decides the rest, does prioritising by estimated value of review reduce loss
compared with prioritising by calibrated AI risk? How does either compare with no review at all?

## 2. Data

Collab-CXR {{10.1038/s41597-025-05054-0}} (CC BY 4.0) contains probability assessments from 227
radiologists on 324 historical chest X-ray cases. Information environments were randomised: with
or without AI predictions from a CheXpert-trained model, and with or without clinical history.
Three designs vary the order of environments. Design 3 records an unassisted read followed by an
assisted read of the same case.
- **Targets.** We use the six AI-covered pathologies with at least 10 reference-positive cases.
- **Reference standard.** Binary labels from five US board-certified radiologists who did not
  participate. An alternative standard is used for sensitivity.
- **Unit of analysis.** One AI-assisted read: reader × case × environment. For each read we
  observe the AI's probabilities and the radiologist's final probabilities.
- **Losses.** The AI-alone loss L0 and the AI-assisted reader loss L1 are mean Brier scores over
  the six targets. The value of review is V = L0 − L1.

Details are in `data/DATA_CARD.md`.

## 3. Policies

Every policy scores the reads in a reader's AI-assisted worklist. It sends the top
⌊b·n + 0.5⌋ reads to that reader; ties are broken by a hash of the read ID. Scores use only
decision-time information: the 15 AI outputs, the clinical-history flag and the reader site.

| Policy | Score |
|---|---|
| P0 AI only | no review |
| P2 Random | expected loss over 200 seeded draws |
| P3 Confidence | mean a(1−a) over targets |
| P3c Calibrated AI risk | estimated AI Brier R̂_AI from per-pathology Platt-calibrated probabilities |
| P4 Learned deferral | logistic classifier of 1{V > 0} |
| **P5 Value of review** (pre-specified primary) | R̂_AI − R̂_review, where R̂_review is a spline-ridge model of the assisted reader's loss |
| P7 Oracle | true V (unattainable upper bound) |

## 4. Evaluation protocol

- **Partition.** A crossed hold-out separates 40% of readers (stratified by design) and 40% of
  cases (stratified by any positive finding), seed 20261216. All models are fitted on the
  development block (136 readers × 195 cases). The test block is 91 readers × 129 cases. The
  off-diagonal blocks are unused.
- **Freeze before test access.** A development pilot (`research/pilot_report.md`) informed one
  addition, H3, and the smallest effect size of interest (SESOI = 0.0012 Brier). Both were fixed
  before the protocol freeze.
- **Enforcement in code.** The freeze hashes 28 files. The test loader is locked until a freeze
  exists. The final runner verifies the hashes and a clean git tree, logs the attempt before
  loading test data, and refuses to run twice. It completed on its first attempt.
- **Hypotheses** (b\* = 0.25; Holm over three):
  - H1: θ_P5 − θ_P3c < 0;
  - H2: θ_P5 − θ_P2 < 0;
  - H3: θ_P5 − θ_P0, two-sided (the pilot predicted > 0).
- **Inference.** Two-way pigeonhole bootstrap {{10.1214/07-AOAS122}} over readers and cases,
  B = 4000, with common weights across contrasts.
- **Assumptions.** Policy values assume that radiologists would read a routed case as they did
  under the experiment's assignment (A1: no behaviour change under routing).

## 5. Results

### 5.1 Review is not complementary here

The AI alone (0.0572, CI 0.045–0.071) outperformed the AI-assisted radiologist reviewing every
read (0.0714, CI 0.056–0.089). The paired difference is +0.0141 (CI 0.0065–0.0235). The
unassisted radiologist, on separate no-AI reads, scored 0.0806. Review helped on 62.6% of reads
but hurt by more on the rest. On thresholded decisions, review-all cut the false-negative rate
(57% → 42%) and raised the false-positive rate (2.3% → 7.8%).

![AI alone vs AI-assisted and unassisted radiologists (95% CIs).](../figures/fig3_complementarity.png){width=95%}

### 5.2 Budget curves

![Mean Brier loss vs review budget. Dashed: AI alone.](../figures/fig1_budget_curves.png){width=90%}

- **Risk-based routing (P3, P3c) is worse than random and worse than no review** at every budget
  (P3c − P0 = +0.0093 at b\*, CI 0.0034–0.0167). Of the reads P3c selects, 61% are reads on which
  review hurts.
- **P4 stays within 0.0003 and P5 within 0.0014 of AI alone** up to b = 0.25. Both then rise.
- **The oracle shows 0.011 of headroom at b\*.** The limiting factor is predicting *when* review
  helps: corr(V̂, V) = 0.16.

### 5.3 Confirmatory hypotheses

| | Estimate | 95% CI | Holm p | Verdict |
|---|---|---|---|---|
| H1 P5 − P3c | −0.0079 | [−0.0153, −0.0019] | 0.026 | supported, ≥ SESOI |
| H2 P5 − P2 | −0.0023 | [−0.0050, 0.0004] | 0.172 | inconclusive |
| H3 P5 − P0 | +0.0013 | [−0.0005, 0.0040] | 0.192 | inconclusive |

![Confirmatory contrasts and checks. Shaded: ±SESOI.](../figures/fig2_confirmatory_forest.png){width=95%}

H1 is **directionally stable but statistically fragile**. Under the alternative reference
standard the estimate is −0.0050 (CI −0.0117 to 0.0007). Under reader-site shift (fit on
teleradiologists, test on the Vietnamese site) it is −0.0051 (CI −0.0135 to 0.0016). Excluding
Design 3 leaves it unchanged (−0.0075). The effect is about three times larger on reads with a
true finding (−0.022, CI −0.047 to −0.003).

A post-hoc check, labelled as such, found the simpler deferral classifier P4 indistinguishable
from P5 (−0.0016, CI −0.0042 to 0.0004). It was also indistinguishable from AI alone (−0.0002).

### 5.4 Evaluation design changes the answer

- **Pooling.** Averaging the readers of each case and environment into a meta-expert, as in prior
  work on this dataset {{arXiv:2609.26384}}, lowers review-all loss from 0.0714 to 0.0534. That is
  *below* AI alone on the same units (0.0602). The share of units where review helps rises from
  63% to 74%.
- **Reader recalibration.** Recalibrating radiologists' probabilities on development reads
  removes the review-all harm (+0.0018, CI −0.008 to 0.014).
- **Asymmetric costs.** With false negatives up to 10× as costly as false positives, review-all
  remained costlier than AI alone at three of four cost ratios. Risk-routed review was always
  costlier than value-routed review.

### 5.5 Reliance behaviour (Design 3)

On 285 sequential unassisted → assisted read pairs, thresholded at 0.5:
- when initially wrong and the AI was right, radiologists switched to the right answer 41% of
  the time (RAIR, 58/141);
- when initially right and the AI was wrong, they kept their correct answer 77% of the time
  (RSR, 36/47);
- in 52% of wrong-AI opportunities their final answer agreed with the AI.

These are agreement behaviours, not trust {{10.1145/3581641.3584066}}. The fixed order confounds
them with learning effects.

![Reliance rates on Design-3 pairs (95% CIs).](../figures/fig4_reliance.png){width=90%}

## 6. Discussion

**Implications for oversight design.** In this setting, the intuitive rule "send the human what
the AI is unsure about" was the worst rule tested. It was worse than random review and worse
than no review. Reads on which the AI is uncertain are also reads on which radiologists tend to
move probability in the wrong direction. Oversight value depends on the *joint* error structure
of human and AI {{10.1073/pnas.2111547119}} {{10.1613/jair.1.15873}}, not on AI uncertainty
alone. Three lessons follow for evaluating oversight mechanisms:
1. **Compare with AI alone, not only with other routing rules.** H1 is "significant", yet no
   policy beat AI alone.
2. **Evaluate individual decision-makers.** Pooling inflates the apparent value of review.
3. **Fix the deployment loss first.** Under Brier on raw probabilities review hurts; after
   recalibration it is neutral. Whether review "helps" depends on how the human's judgement is
   consumed.

**Limitations.**
- **Retrospective design.** A1 is untestable here, and routing may change vigilance.
- **One dataset.** One AI model, one case source and two reader populations.
- **The primary result depends on the reference standard.** That standard might share tendencies
  with the AI's training labels.
- **Narrow CIs.** They exclude model-refitting variability.
- **Underpowered subgroups.** Per-pathology analyses lack power.
- **Unvalidated loss.** The loss function is not a validated clinical utility.
- **No independent review.** All reviews of this work are self-reviews.

A full register is in `research/robustness_and_limitations.md`.

**Future work.** A preregistered behavioural experiment (`research/future_behavioural_experiment.md`)
would randomise participants to routed vs review-all sessions, crossed with disclosure of why a
case was routed. It would directly test A1 and measure how routing changes appropriate reliance.
Planning with variance components estimated here suggests about 60–75 participants per routing
arm.

## 7. Transparency statements

- **AI assistance.** This project was produced with substantial help from an AI coding assistant
  (code, analysis and drafting) under the author's direction. The author is responsible for all
  content.
- **Reproducibility.** Code, configuration, frozen protocol, attempt logs and all outputs are in
  the repository. The data are public and checksum-verified. See `docs/reproducibility.md`.
- **Pre-specification.** The protocol was frozen internally, with hashes in git. This was not a
  public preregistration.
- **Conflicts.** None.

## References

{{BIBLIOGRAPHY}}
