# Literature review — RelianceGuard

*Prepared 2026-12-16. Independent, AI-assisted. Every citation below has a row in
`source_register.csv`, with bibliographic data retrieved from Crossref / OpenAlex / arXiv
(raw records in `source_metadata/`). The `access` column states whether the full text or only
the abstract was read; claims from abstract-only sources are limited to what the abstract says.*

**Access summary.** 40 sources: 5 read in full text (sections stated), 32 abstract-only,
3 metadata-only. Paywalled publisher full texts (ACM DL PDFs, NBER) were not read. This is a
**focused** review for a two-day study, not a systematic review: no PRISMA protocol, and
search coverage is limited to registry/keyword searches run on 2026-12-16.

---

## 1. The problem: oversight is not the same as good decisions

A human-in-the-loop is often justified by the expectation that humans will override wrong
AI recommendations (Schoeffer2025JAIR; Green2022CLSR). The evidence is mixed:

- **Reliance ≠ decision quality.** Schoeffer2025JAIR formalise that the attainable accuracy
  of an AI-assisted decision is bounded by AI accuracy and the human's degree of adherence
  (Prop. 1), and that when a human *cannot discern* correct from incorrect advice, expected
  accuracy is linear in adherence (Prop. 3). Increasing or decreasing adherence is therefore
  not, by itself, an improvement; what matters is discernment.
- **Explanations change reliance, not necessarily discernment.** Schoeffer2024CHI find that
  feature-based explanations shift fairness perceptions and reliance without enabling people to
  distinguish correct from incorrect recommendations. Bansal2021CHI report that explanations
  increased acceptance of AI recommendations regardless of correctness. Vasconcelos2023CSCW
  show explanations reduce overreliance only when verifying them is cheaper than doing the task.
- **Oversight mandates can fail.** Green2022CLSR argues that policies requiring human oversight
  assume capabilities that people often do not have, and can legitimise flawed systems.
  GreenChen2019 found participants did not outperform the risk assessment they used and
  interacted with it disparately by defendant race.
- **Behavioural mechanisms.** Automation bias and complacency (ParasuramanManzey2010),
  algorithm aversion after seeing errors (Dietvorst2015), and algorithm appreciation (Logg2019,
  cited for its title claim only) describe opposite failure modes: over- and under-reliance.
- **Complementarity is possible but rare.** Steyvers2022PNAS show complementarity when human
  and machine error patterns differ; Hemmer2025Complementarity identify information and
  capability asymmetry as its two sources. Lai2023FAccT survey the fragmented design space of
  empirical studies.

**Implication for RelianceGuard.** Any oversight policy must be evaluated on *decision
quality* (here, a proper scoring rule against a reference standard). Agreement with the AI is
not evidence of appropriate reliance or of trust (Schoeffer2025JAIR; Guo2024DecisionTheoretic).

## 2. Measuring appropriate reliance

Schemmer2023IUI define, for a sequential task (initial human decision → AI advice → final
decision):

- **RAIR** = #(initially wrong, AI correct, final correct) / #(initially wrong, AI correct)
- **RSR**  = #(initially correct, AI wrong, final correct) / #(initially correct, AI wrong)

Both need an *initial independent* human decision on the same instance. Cases where the
initial decision already agrees with the AI are outside both denominators. Guo2024DecisionTheoretic
propose a decision-theoretic definition that separates loss due to reliance from loss due to
poor signal discrimination. Schoeffer2025JAIR stress that reliance is a *behaviour*, distinct
from trust (an attitude). We follow that distinction: no trust claims are made from
behavioural data.

## 3. Deferral, triage and selective prediction

- **Selective prediction.** Geifman & El-Yaniv (GeifmanElYaniv2017) give risk–coverage
  selective classifiers, with abstention driven by confidence. Calibration matters because
  modern networks are often miscalibrated (Guo2017Calibration).
- **Learning to defer (L2D).** Madras2018L2D introduced deferral to a downstream
  decision-maker; MozannarSontag2020 and Mozannar2023WhoShouldPredict study consistent
  surrogates and exact algorithms. Most L2D benchmarks use *simulated* experts. Alves2025OpenL2D
  make this explicit by generating synthetic analysts with capacity constraints (FiFAR).
- **Triage under budgets.** Raghu2019Triage argue that optimising for triage differs from
  optimising prediction. Okati2021Triage show the optimal triage policy can be a threshold on the
  *difference* between model and human losses, which is exactly the expected value of review,
  V(x) = R_AI(x) − R_review(x). De2019Regression formulate budgeted outsourcing as constrained
  optimisation.
- **Medical deferral.** Dvijotham2023CoDoC learn when to defer from AI to clinicians in imaging
  using AI confidence and retrospective clinician performance. LeeTok2025FAccT compare
  distance-based and probability-based uncertainty for delegation in a small clinical user study.
- **Learning routing from logged decisions.** Gao2021Bandit learn routing from partial
  (bandit) feedback. In our data both AI and AI-assisted-reader outcomes are observed per read,
  so no bandit correction is needed (see `estimand_definition.md`).

**Implication.** Ranking cases by estimated V(x) under a budget is **established**
(Okati2021Triage; De2019Regression; Dvijotham2023CoDoC). RelianceGuard does not claim it as
a new method.

## 4. Real human–AI interaction data, and the Collab-CXR literature

- **Collab-CXR** (Moehring2025CollabCXR): 227 radiologists, 324 historical chest X-rays,
  randomised information environments (AI × clinical history) across three designs, CheXpert
  AI predictions, a diagnostic standard from five board-certified radiologists, and reading
  time. CC BY 4.0.
- **Agarwal2023NBER** (the experiment behind Collab-CXR): AI assistance did not uniformly
  improve quality; radiologists under-weighted AI and neglected the correlation between their own
  signal and the AI's. Their designed collaboration assigns cases to humans *or* AI and rarely
  to AI-assisted humans. Abstract-only; full text not accessible here.
- **Sun2026L2DG**: two-stage L2D, plus "L2D with guidance", on Collab-CXR. Reported 0.975
  accuracy, deferring 38.2%, versus 0.923 for the best baseline. Methodological features we
  verified in the full text:
  1. radiologist reads are **pooled into a meta-expert** (averaged across readers);
  2. some rejector inputs include **expert output**, not available at routing time;
  3. there is **no fixed review budget** and no equal-budget confidence baseline;
  4. results are summarised over **20 random seeds**, with no reader-held-out evaluation and no
     crossed reader × case inference reported;
  5. routing is per pathology, whereas a radiologist reads the whole image.
- **Nour2026SciRep**: offline learning of *when to show* AI on Collab-CXR. The average effect
  is near null; the adaptive policy reduces MAE by 0.0026 (2.5%). This shows effect sizes on
  these data can be small.
- **Martin2026ABCs**: benefit from AI is associated with lower unassisted accuracy and smaller
  miscalibration (observational).
- **HAIID** (Vodrahalli2022AIES): a large, public two-stage advice-taking dataset. Except in the
  dermatology task, the "AI advice" is relabelled average crowd advice with random
  perturbation, which limits construct validity for AI-oversight claims.
- **He2025FineGrained** (Dataset A): data embargoed until 2026-12-31 while the paper is under
  review.

## 5. Statistical methodology for dependent human-subject data

Reads are crossed: radiologists × cases. Cameron2011Multiway give cluster-robust inference
for non-nested two-way clustering. Owen2007Pigeonhole shows that a naive bootstrap can be
"seriously misleading" for crossed data, and proposes resampling rows and columns
independently. This is our primary interval method (see `statistical_analysis_plan.md`).

## 6. Synthesis: what is known, what is open

| Question | State of evidence |
|---|---|
| Does oversight guarantee better decisions? | No (Green2022CLSR; Schoeffer2025JAIR; GreenChen2019; Bansal2021CHI). |
| Should review be targeted by expected loss reduction rather than AI confidence? | Theory says yes (Okati2021Triage; Raghu2019Triage). Real-expert evidence is sparse (Dvijotham2023CoDoC; Sun2026L2DG). |
| Does it hold for **individual** expert reviewers, at a **fixed budget**, for **unseen readers and cases**, with dependence-aware inference? | **Not established in the sources reviewed.** Sun2026L2DG pool readers, use no budget, and report seed-level variability. |
| Does modelling the reviewer add value beyond a calibrated AI risk score? | Not isolated in the sources reviewed. |

The gap and the contribution are stated in `research_gap.md`.
