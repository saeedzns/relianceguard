"""Build research/source_register.csv.

Bibliographic fields (title, authors, year, venue) come ONLY from the archived registry metadata
(research/source_metadata/*.jsonl, retrieved from Crossref / OpenAlex / arXiv). The annotation
columns below were written by reading the material listed in `access`; where access is
"abstract", the annotations restate the abstract and nothing more.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
META = ROOT / "research/source_metadata/registry_metadata_2026-12-16.jsonl"
OUT = ROOT / "research/source_register.csv"

# id -> (key, status, topic, research_question, methodology, main_findings, limitations,
#        relevance, access)
A: dict[str, tuple[str, ...]] = {
    "10.1613/jair.1.15873": (
        "Schoeffer2025JAIR", "peer-reviewed journal", "appropriate reliance; decision quality",
        "How do reliance behaviour and decision quality relate, and when is complementarity attainable?",
        "Formal analysis (definitions, propositions) plus a visual framework applied to published empirical findings.",
        "Reliance and decision quality are often conflated. Attainable accuracy is bounded by AI accuracy and adherence level (Prop. 1); "
        "if humans cannot discern correct from wrong advice, expected accuracy is linear in adherence (Prop. 3). Interventions must be judged by their effect on discernment, not on adherence.",
        "Binary-decision, accuracy-based analysis; does not treat probabilistic judgements or review budgets.",
        "Core conceptual basis: our reliance metrics separate behaviour from quality, and our policies are judged on decision quality, not agreement.",
        "full text (Sections 1-3 and Propositions 1-3 read)"),
    "10.1145/3613904.3642621": (
        "Schoeffer2024CHI", "peer-reviewed conference (CHI, best paper honourable mention per author site)",
        "explanations; fairness; appropriate reliance",
        "How do feature-based explanations affect distributive fairness of AI-assisted decisions, mediated by fairness perceptions and reliance?",
        "Online experiment, occupation prediction from textual bios (per abstract).",
        "Explanations shift fairness perceptions and reliance but do not help people discern correct from incorrect AI recommendations; effect on fairness depends on which features are highlighted.",
        "Lay task; per abstract only.",
        "Motivates H: oversight can change reliance without improving discernment; fairness effects can hide in aggregates.",
        "abstract"),
    "arXiv:2501.10909": (
        "He2025FineGrained", "preprint (under journal review per dataset embargo note)", "appropriate reliance; multi-step workflows",
        "Does a multi-step transparent decision workflow change reliance in composite fact-checking?",
        "Empirical user study, N = 233 (per abstract).",
        "MST workflow can outperform one-step collaboration in some settings (abstract).",
        "Not peer-reviewed yet; associated data embargoed until 2026-12-31.",
        "Candidate Dataset A. Not usable within this project's timeline (embargo).",
        "abstract + dataset record"),
    "10.1145/3715275.3732155": (
        "LeeTok2025FAccT", "peer-reviewed conference (FAccT)", "uncertainty-aware delegation",
        "Do distance-based uncertainty scores support task delegation and appropriate reliance in stroke rehabilitation assessment?",
        "System + user study with 19 health professionals and 10 students (per abstract).",
        "Distance-based uncertainty identified uncertain cases better than probability-based scores; participants made more correct decisions after exploring uncertainty (abstract).",
        "Small N; single domain.",
        "Related to confidence-based routing baseline (P3) and uncertainty quality.",
        "abstract"),
    "10.1038/s41597-025-04664-y": (
        "Alves2025OpenL2D", "peer-reviewed journal (data descriptor)", "learning to defer; synthetic experts; capacity constraints",
        "How to benchmark L2D without costly real expert predictions?",
        "OpenL2D generates synthetic experts with adjustable behaviour and capacity constraints; FiFAR = 50 synthetic analysts x 30K fraud alerts.",
        "L2D rankings vary with the expert pool (abstract).",
        "Experts are synthetic; cannot support claims about real human behaviour.",
        "Candidate Dataset D (rejected as primary: synthetic behaviour). Supports our capacity-constrained framing.",
        "abstract"),
    "10.1038/s41597-025-05054-0": (
        "Moehring2025CollabCXR", "peer-reviewed journal (data descriptor)", "radiologist-AI collaboration data",
        "Provide experimental data on radiologist-AI collaboration under randomised information environments.",
        "227 radiologists, 324 historical cases; 4 environments (AI yes/no x clinical history yes/no) in 3 designs; CheXpert AI; diagnostic standard from 5 board-certified radiologists.",
        "Dataset descriptor; includes probabilities for 104 pathologies, time and click data, debrief survey.",
        "Ground truth is a reader-panel diagnostic standard (label indeterminacy); historical cases; AI covers a subset of pathologies.",
        "PRIMARY DATASET.",
        "full text (Methods, Data Records, Table 1 read)"),
    "10.3386/w31422": (
        "Agarwal2023NBER", "working paper (NBER), not peer-reviewed in this form", "human-AI collaboration; Bayesian updating; delegation",
        "Does AI assistance improve radiologist diagnoses, and how should cases be assigned between humans, AI, and AI-assisted humans?",
        "Randomised experiment with professional radiologists (the experiment behind Collab-CXR); structural model of belief updating.",
        "AI assistance does not uniformly improve quality; radiologists under-weight AI and neglect correlation with their own signal; optimal design assigns cases to humans or AI and rarely to AI-assisted humans (abstract).",
        "Full text not accessed (nber.org not reachable); published version not verified.",
        "Closest prior analysis of our data; defines the novelty boundary for delegation claims.",
        "abstract"),
    "arXiv:2609.26384": (
        "Sun2026L2DG", "preprint", "learning to defer on Collab-CXR",
        "How does two-stage L2D (and L2D with AI guidance) perform on real human-annotated medical data?",
        "Rejectors (RF, XGBoost, MLP, formal L2D surrogate) on Collab-CXR with radiologist reads POOLED into a meta-expert; 14 AI-covered pathologies; 20 random seeds; accuracy at pathology level.",
        "L2D-G reaches 0.975 accuracy deferring 38.2% vs best baseline 0.923 (reported).",
        "Pooling averages several readers (no single-reader workflow); rejector inputs can include expert output (not available at routing time); no fixed review budget or equal-budget confidence baseline; no reader-held-out split or crossed-cluster inference reported.",
        "Most direct overlap. Our contribution is defined as a stricter re-evaluation addressing these limitations.",
        "full text (Sections 3-4 read)"),
    "arXiv:2606.12585": (
        "Martin2026ABCs", "preprint", "heterogeneous benefit from AI",
        "How do ability and calibration relate to radiologists' benefit from AI?",
        "Re-analysis of all 227 Collab-CXR radiologists (abstract).",
        "Lower unassisted accuracy and smaller miscalibration associated with larger gains from AI (abstract).",
        "Observational association across readers.",
        "Supports heterogeneous review effectiveness; we do not use reader identity in the primary policy.",
        "abstract"),
    "10.1038/s41598-026-67997-7": (
        "Nour2026SciRep", "peer-reviewed journal", "adaptive AI display policy on Collab-CXR",
        "Can a context-aware policy decide when to show AI to radiologists?",
        "Offline policy learning on Collab-CXR, held-out evaluation, cluster bootstrap (abstract).",
        "Average effect of showing AI near null; adaptive policy reduces MAE by 0.0026 (2.48%) vs always-AI (abstract).",
        "Different decision (when to show AI), not review allocation.",
        "Shows effect sizes on this data are small; informs our practical-significance threshold discussion.",
        "abstract"),
    "10.1145/3514094.3534150": (
        "Vodrahalli2022AIES", "peer-reviewed conference (AIES)", "advice taking; AI vs human advice",
        "Do people use advice differently when labelled as AI vs human?",
        "Two-stage (initial response, advice, final response) online experiments, >1100 crowdworkers + dermatologists; advice derived from average responses of ~50 prior labellers with random perturbations, except dermatology (ResNet-18).",
        "Advice utilisation depends on prior beliefs about the source; two-stage activation-integration model.",
        "'AI advice' in non-dermatology tasks is relabelled crowd advice, not model output.",
        "Candidate dataset (HAIID). Not primary: AI advice construct validity; retained as possible replication target.",
        "full text (Section 2 read)"),
    "10.1145/3411764.3445717": (
        "Bansal2021CHI", "peer-reviewed conference (CHI)", "complementarity; explanations",
        "Do AI explanations produce complementary team performance?",
        "Mixed-method user studies across tasks (abstract).",
        "Explanations increased acceptance of AI recommendations regardless of correctness; no improvement over the better of human or AI alone (abstract).",
        "Lay tasks.",
        "Supports H3 (collaboration need not beat either alone).",
        "abstract"),
    "10.1145/3593013.3594087": (
        "Lai2023FAccT", "peer-reviewed conference (FAccT)", "survey of human-AI decision studies",
        "What design choices do empirical human-AI decision-making studies make?",
        "Survey of 100+ empirical studies (abstract).",
        "Design space of tasks, AI models/assistance and evaluation is fragmented; calls for common practices (abstract).",
        "Survey.",
        "Frames our evaluation-validity contribution.",
        "abstract"),
    "10.1145/3351095.3372852": (
        "Zhang2020FAT", "peer-reviewed conference (FAT*)", "confidence display; trust calibration",
        "Do confidence scores and explanations improve accuracy and trust calibration?",
        "Online experiments (abstract).",
        "Confidence information helped calibrate trust but did not necessarily improve decision accuracy (abstract).",
        "Lay task.",
        "Motivates comparing confidence-based policies with risk-aware ones.",
        "abstract"),
    "10.1145/3449287": (
        "Bucinca2021CSCW", "peer-reviewed journal (PACM HCI / CSCW)", "overreliance; cognitive forcing",
        "Can cognitive forcing functions reduce overreliance on AI?",
        "Experiment (abstract).",
        "Cognitive forcing reduced overreliance but was rated less favourably (abstract).",
        "Lay task.",
        "Informs future behavioural experiment design (M17).",
        "abstract"),
    "arXiv:1711.06664": (
        "Madras2018L2D", "preprint (published at NeurIPS 2018 per common citation; not verified here)", "learning to defer; fairness",
        "Can a model learn when to defer to a downstream decision-maker to improve accuracy and fairness?",
        "Learning-to-defer framework with fairness regularisation (abstract).",
        "Deferral that accounts for the decision-maker can improve both accuracy and fairness (abstract).",
        "Simulated decision-makers.",
        "Foundational L2D reference.",
        "abstract"),
    "arXiv:2006.01862": (
        "MozannarSontag2020", "preprint (ICML 2020 per common citation; not verified here)", "learning to defer",
        "Consistent surrogate losses for learning to defer to an expert.",
        "Theory + experiments (abstract).",
        "Proposes a consistent surrogate loss for joint classifier-rejector learning (abstract).",
        "Expert labels often synthetic in experiments.",
        "Background for P4 learned-deferral baseline.",
        "abstract"),
    "arXiv:1903.12220": (
        "Raghu2019Triage", "preprint", "algorithmic triage; human effort",
        "How should prediction be combined with human effort allocation (triage)?",
        "Formal framing + medical experiments (abstract).",
        "Optimising for triage (deciding which instances go to humans) differs from optimising raw prediction accuracy (abstract).",
        "",
        "Directly motivates value-of-review targeting rather than AI-uncertainty targeting.",
        "abstract"),
    "arXiv:1705.08500": (
        "GeifmanElYaniv2017", "preprint (NeurIPS 2017 per common citation; not verified here)", "selective classification",
        "How to build selective classifiers with guaranteed risk for DNNs?",
        "Risk-coverage method with confidence thresholds (abstract).",
        "Achieves target risk with guaranteed coverage (abstract).",
        "No human in the loop.",
        "Risk-coverage curves; confidence-based baseline P3.",
        "abstract"),
    "arXiv:1706.04599": (
        "Guo2017Calibration", "preprint (ICML 2017 per common citation; not verified here)", "calibration",
        "Are modern neural networks calibrated?",
        "Empirical study; temperature scaling (abstract).",
        "Modern networks are often miscalibrated; temperature scaling is an effective fix (abstract).",
        "",
        "Motivates recalibrating AI confidence on development data before using it for routing.",
        "abstract"),
    "10.1177/0018720810376055": (
        "ParasuramanManzey2010", "peer-reviewed journal", "automation bias; complacency",
        "How are automation complacency and automation bias related?",
        "Integrative review (abstract).",
        "Both arise from attentional processes; occur in experts and novices; not overcome by training alone (abstract).",
        "",
        "Behavioural background for overreliance and the AI Act's automation-bias clause.",
        "abstract"),
    "10.1037/xge0000033": (
        "Dietvorst2015", "peer-reviewed journal", "algorithm aversion",
        "Do people avoid algorithms after seeing them err?",
        "Experiments (abstract).",
        "People lose confidence in algorithms faster than in humans after seeing the same mistakes (abstract).",
        "",
        "Behavioural background (under-reliance).",
        "abstract"),
    "10.1016/j.obhdp.2018.12.005": (
        "Logg2019", "peer-reviewed journal", "algorithm appreciation",
        "Do people prefer algorithmic or human judgement?",
        "Experiments (per title and venue; abstract not returned by registry).",
        "Title states people prefer algorithmic to human judgement; no further claims made here.",
        "Abstract not accessed.",
        "Behavioural background (over-reliance), cited only for its titled claim.",
        "metadata only"),
    "10.1145/3287560.3287563": (
        "GreenChen2019", "peer-reviewed conference (FAT*)", "fairness in AI-assisted decisions",
        "How do people interact with risk assessments, and are interactions disparate?",
        "Online experiment on pretrial/loan-style risk assessment (abstract).",
        "Participants did not outperform the risk assessment alone and exhibited disparate interactions by defendant race (abstract).",
        "",
        "Supports H5 (aggregate gains can hide disparities).",
        "abstract"),
    "10.1073/pnas.2111547119": (
        "Steyvers2022PNAS", "peer-reviewed journal", "complementarity; Bayesian combination",
        "When can combining human and machine classifiers be complementary?",
        "Bayesian combination model with image-classification data (abstract).",
        "Human-machine combinations can outperform either alone when error patterns differ (abstract).",
        "",
        "Complementarity as a function of differing error profiles.",
        "abstract"),
    "10.1145/3581641.3584066": (
        "Schemmer2023IUI", "peer-reviewed conference (IUI)", "appropriate reliance metrics",
        "How to conceptualise and measure appropriate reliance; do explanations change it?",
        "Defines RAIR and RSR on sequential (initial decision -> advice -> final) tasks; experiment with 200 participants.",
        "RAIR = (initially wrong, AI correct, final correct)/(initially wrong, AI correct); RSR = (initially correct, AI wrong, final correct)/(initially correct, AI wrong).",
        "Requires an initial independent decision; binary correctness.",
        "Exact metric definitions for our Design-3 reliance analysis.",
        "full text (Section 3 definitions read, arXiv:2302.02187)"),
    "10.1016/j.clsr.2022.105681": (
        "Green2022CLSR", "peer-reviewed journal", "human oversight policy",
        "Do policies requiring human oversight of government algorithms work?",
        "Policy analysis and review of empirical evidence (abstract).",
        "People are often unable to perform the oversight functions such policies assume; oversight can legitimise flawed algorithms (abstract).",
        "",
        "Central motivation: human oversight does not guarantee better decisions.",
        "abstract"),
    "10.1038/s41591-023-02437-x": (
        "Dvijotham2023CoDoC", "peer-reviewed journal", "complementarity-driven deferral; medical imaging",
        "Can a system learn when to defer from AI to clinicians in medical imaging?",
        "CoDoC learns deferral from AI confidence and clinician performance on retrospective data (abstract).",
        "Deferral improved accuracy/workload trade-offs in breast cancer and TB screening (abstract).",
        "Uses unassisted clinician reads; retrospective.",
        "Prior art for confidence-plus-clinician-performance deferral; our P5 is in this family, not new.",
        "abstract"),
    "arXiv:2103.08902": (
        "Okati2021Triage", "preprint (NeurIPS 2021 per common citation; not verified here)", "learning under triage",
        "How to learn predictive models jointly with a triage policy under a human-workload level?",
        "Theory and algorithm; experiments (abstract).",
        "Optimal triage policy can be deterministic and threshold-based in the difference between model and human losses (abstract).",
        "Simulated/limited real human predictions.",
        "Theoretical basis: rank by difference of expected losses (= our V(x)).",
        "abstract"),
    "arXiv:1909.02963": (
        "De2019Regression", "preprint (AAAI 2020 per common citation; not verified here)", "regression under human assistance",
        "Which samples should be outsourced to humans given a budget?",
        "Submodular optimisation formulation (abstract).",
        "Budgeted outsourcing as constrained optimisation (abstract).",
        "",
        "Budget constraint formulation.",
        "abstract"),
    "arXiv:2105.10614": (
        "Gao2021Bandit", "peer-reviewed conference (IJCAI 2021, per arXiv journal_ref)", "deferral from observational data",
        "How to learn human-AI routing from bandit (partial) feedback?",
        "Learning from logged decisions with partial feedback (abstract).",
        "Shows routing can be learned from observational human decisions (abstract).",
        "",
        "Contrast: our data observe both outcomes per read, so no bandit correction needed.",
        "abstract"),
    "arXiv:2301.06197": (
        "Mozannar2023WhoShouldPredict", "preprint (AISTATS 2023 per common citation; not verified here)", "learning to defer",
        "Exact algorithms for L2D with linear models.",
        "MILP formulation (abstract).",
        "Surrogates can fail; exact solutions improve (abstract).",
        "",
        "L2D background.",
        "abstract"),
    "10.1145/3579605": (
        "Vasconcelos2023CSCW", "peer-reviewed journal (PACM HCI / CSCW)", "explanations; overreliance",
        "Can explanations reduce overreliance?",
        "Experiments varying task difficulty and explanation cost (abstract).",
        "Explanations reduce overreliance when verifying them is cheaper than doing the task (abstract).",
        "",
        "Review cost matters for oversight design.",
        "abstract"),
    "arXiv:2401.15356": (
        "Guo2024DecisionTheoretic", "preprint", "measuring reliance",
        "How should reliance be defined and measured decision-theoretically?",
        "Statistical decision theory framework (abstract).",
        "Separates losses from reliance from losses due to signal discrimination (abstract).",
        "",
        "Supports treating reliance and decision quality separately.",
        "abstract"),
    "10.1080/0960085x.2025.2475962": (
        "Hemmer2025Complementarity", "peer-reviewed journal", "complementarity theory",
        "What is complementarity and what are its sources?",
        "Conceptual formalisation + two empirical studies (abstract).",
        "Information and capability asymmetry are the two key sources of complementarity (abstract).",
        "",
        "Clinical history in Collab-CXR is an information asymmetry lever.",
        "abstract"),
    "10.1145/3715275.3732070": (
        "Schoeffer2025FAccT", "peer-reviewed conference (FAccT)", "label indeterminacy",
        "How does label indeterminacy affect prediction and evaluation in high-stakes settings?",
        "Case study on neurological recovery after cardiac arrest (title/registry).",
        "Not summarised: abstract not retrieved in this session.",
        "",
        "Our ground truth is a reader-panel diagnostic standard: label indeterminacy applies.",
        "metadata only"),
    "10.1145/3630106.3658990": (
        "Deck2024FAccT", "peer-reviewed conference (FAccT)", "XAI and fairness",
        "What fairness benefits of XAI are claimed and are they substantiated?",
        "Critical survey (title/registry).",
        "Not summarised: abstract not retrieved in this session.",
        "",
        "Caution on explanation claims.",
        "metadata only"),
    "10.1198/jbes.2010.07136": (
        "Cameron2011Multiway", "peer-reviewed journal", "statistics: multiway clustering",
        "Inference with non-nested two-way clustering.",
        "Variance estimator for multiway clustering (abstract).",
        "Cluster-robust inference for two-way clustered data (abstract).",
        "",
        "Justifies crossed reader x case dependence handling.",
        "abstract"),
    "10.1214/07-AOAS122": (
        "Owen2007Pigeonhole", "peer-reviewed journal", "statistics: crossed bootstrap",
        "How to bootstrap crossed random-effects data?",
        "Pigeonhole bootstrap: resample rows and columns independently (abstract).",
        "Naive bootstrap can be seriously misleading for crossed data (abstract).",
        "",
        "Our primary CI method (two-way reader x case bootstrap).",
        "abstract"),
    "10.6028/NIST.AI.100-1": (
        "NIST2023AIRMF", "institutional framework", "AI risk management",
        "Voluntary framework for managing AI risks.",
        "Framework document.", "Govern / Map / Measure / Manage functions (registry abstract).", "",
        "Responsible AI context.", "abstract"),
}

FIELDS = ["key", "id", "title", "authors", "year", "venue", "status", "topic", "research_question",
          "methodology", "main_findings", "limitations", "relevance", "access", "metadata_source"]


def main() -> None:
    meta: dict[str, dict] = {}
    for line in META.read_text().splitlines():
        r = json.loads(line)
        meta.setdefault(r["id"], r)
    rows = []
    for ident, ann in A.items():
        m = meta.get(ident)
        if m is None:
            raise SystemExit(f"no registry metadata for {ident}; refusing to write from memory")
        rows.append(dict(zip(FIELDS, [ann[0], ident, m.get("title"), "; ".join(m.get("authors") or []),
                                      m.get("year"), m.get("venue"), *ann[1:], m.get("source", "")], strict=True)))
    with OUT.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(sorted(rows, key=lambda r: r["key"]))
    print(f"wrote {len(rows)} sources to {OUT}")


if __name__ == "__main__":
    main()
