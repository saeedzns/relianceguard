# Estimand definition

## Units and notation

- Case c ∈ C (chest X-ray). Target pathologies k ∈ K, |K| = 6 (see `feasibility_report.md`).
- Reference label y_{ck} ∈ {0,1} = `gt_binary_simple_us`.
- AI probability a_{ck} = `alg_pred` (deterministic per case).
- **AI-assisted read** j = (reader r, case c, environment e ∈ {IN_AI, NIN_AI}, session s), with
  reader probabilities p_{jk} = `probability`. Hidden child pathologies have p = 0 (recorded).
- Per-read losses (mean Brier score over targets):
  - without review (AI alone): L⁰_j = (1/|K|) Σ_k (a_{ck} − y_{ck})²
  - with review (AI-assisted reader): L¹_j = (1/|K|) Σ_k (p_{jk} − y_{ck})²
  - value of review: V_j = L⁰_j − L¹_j (positive means review helped)

Both L⁰_j and L¹_j are **observed** for every AI-assisted read.

## Policy and budget

Reader r's worklist W_r is the set of r's AI-assisted reads in the evaluation partition. A
policy π with budget b ∈ [0,1] maps decision-time information X_j to a score s_π(X_j). It
reviews the n_r(b) = ⌊b·|W_r| + ½⌋ highest-scoring reads in W_r, with ties broken by a fixed hash
of the read ID. Unreviewed reads take the AI-alone outcome.

Decision-time information X_j: AI probabilities for all 15 AI-covered pathologies, clinical-history
availability (`with_ch`), and reader site. X_j **excludes** reader identity and history (so the
policy works for unseen readers), the reader's assessment, reading time and reference labels.

## Estimand

θ_π(b) = E_{r,c}[ L¹_j·1{j selected by π at b} + L⁰_j·1{j not selected} ],

the expected per-read loss over the population of readers and cases that the evaluation
partition represents. It is estimated by the mean over all reads in the held-out reader × case
block.

**Primary contrast:** Δ = θ_{P5}(b*) − θ_{P3c}(b*) at the pre-specified primary budget b*
(fixed at protocol freeze). Δ < 0 favours the value-of-review policy.

## Interpretation under assumptions A1–A4 (`feasibility_report.md`)

Δ is the difference in expected Brier loss **had the selected reads received the AI-assisted
review that was actually observed**. It is a *retrospective policy value*, not the effect of
deploying the routing system on future radiologist behaviour.

## What is not estimated

- Effects of routing on reviewer behaviour (A1 is assumed).
- Patient outcomes.
- Reader-specific personalised policies (reader identity is excluded by design).
