# Research gap and contribution

## What the original question assumed, and what changed

The provisional question asked whether risk-aware oversight improves decision quality compared
with confidence-based and fixed policies under limited review capacity. The literature review
shows that:

1. **Ranking by expected loss reduction is not new.** Ranking cases for human review by
   V(x) = R_AI(x) − R_review(x) is the established triage/deferral principle
   (Okati2021Triage, De2019Regression, Raghu2019Triage, Dvijotham2023CoDoC). We do **not**
   present "risk-aware oversight" as a novel method.
2. **L2D on our chosen dataset already exists** (Sun2026L2DG), and Agarwal2023NBER already
   studied human/AI/human+AI assignment on the same experiment.

## The remaining, narrower gap

Existing Collab-CXR deferral results, as far as we could verify, rest on:
- a **pooled meta-expert** (averaged readers) instead of individual reviewers;
- **no fixed review budget**, so methods are compared at different deferral rates;
- **no equal-budget comparison** against a calibrated AI-confidence baseline;
- **no evaluation on unseen readers and unseen cases simultaneously**, and no inference that
  accounts for the crossed reader × case dependence.

Each of these can inflate apparent gains. Averaging readers improves accuracy by itself;
unequal deferral rates confound comparisons; and seed-level standard deviations ignore
between-reader and between-case variance.

## Revised research question (adopted)

> **RQ.** In real radiologist–AI interaction data (Collab-CXR), when a fixed fraction of each
> radiologist's AI-assisted worklist can be reviewed and all other reads are decided by the AI
> alone, does prioritising reads by an estimate of the **expected value of review**, which models
> both AI risk and the expected loss of the AI-assisted reader, reduce decision loss compared
> with prioritising by **calibrated AI risk alone**? This is evaluated on radiologists and cases
> not used for development, with crossed-dependence inference.

Secondary questions (descriptive or exploratory, pre-specified in `hypotheses.md`):
- Do AI-alone, unassisted-reader and AI-assisted-reader decisions differ in quality on the
  held-out block (complementarity)?
- How appropriately do radiologists rely on AI when an initial unassisted read exists
  (Design 3; RAIR/RSR)?
- Do policy differences hold across budgets, for positive cases (missed findings), and by
  pathology?
- Under the same evaluation, how much of the gain of a pooled-reader evaluation (as in
  Sun2026L2DG) disappears with individual readers? (exploratory, evaluation-validity check)

## Type of contribution (honest positioning)

**A comparative benchmark and methodological re-evaluation on real expert data, not a new
algorithm.** The contribution is evidence of whether modelling the human reviewer adds value
over calibrated AI risk, under deployment-realistic constraints (single reviewer, fixed budget,
unseen readers and cases, dependence-aware inference). Answering "no" or "inconclusive" is an
acceptable and informative result.

## What this study cannot answer

- Whether radiologists would behave the same if only a selected subset of cases were routed to
  them. Routing changes the base rate of AI errors among reviewed cases, which may change
  reliance. Our estimates assume **no behavioural change under selective routing** (see
  `estimand_definition.md`). A prospective experiment is proposed in
  `future_behavioural_experiment.md`.
- Clinical effectiveness: the reference standard is a five-radiologist diagnostic standard,
  not a definitive diagnosis (label indeterminacy).
- Patient-level fairness: no patient demographics are available.
