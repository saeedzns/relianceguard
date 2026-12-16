# Research design

**Research question.** See `research_gap.md` (revised RQ). In short: under a fixed review
budget, does prioritising reads by estimated value of review beat prioritising by calibrated AI
risk alone, for unseen radiologists and unseen cases?

**Design type.** Retrospective policy benchmark on randomised experimental data. Each AI-assisted
read contributes both potential outcomes relevant to the routing decision: AI alone, and the
AI-assisted reader's assessment. Policies differ only in *which* reads they select. Contrasts
are paired at the read level.

| Element | Specification |
|---|---|
| Primary outcome | Mean per-read Brier loss over 6 target pathologies vs `gt_binary_simple_us` |
| Secondary outcomes | Loss on reads with positive findings; per-pathology loss; error rate at 0.5; reliance metrics (Design 3); review rate; benefit per reviewed read; missed beneficial reviews (V > 0 not selected); unnecessary reviews (V ≤ 0 selected) |
| Unit of analysis | AI-assisted read |
| Estimand | θ_π(b) and Δ = θ_P5(0.25) − θ_P3c(0.25) (`estimand_definition.md`) |
| Comparators | P0, P2, P3, P3c, P4, P7 (oracle), review-all, P1 (descriptive) |
| Partition | Crossed 40% readers × 40% cases held out (`experimental_protocol.md`) |
| Inference | Two-way pigeonhole bootstrap; Holm for {H1, H2} (`statistical_analysis_plan.md`) |
| Practical threshold | 10% of the development-oracle gain at b*, fixed at freeze |
| Seeds | Partition 20261216; bootstrap 20261217; random policy 0–199 |
| Assumptions | A1–A4 (`feasibility_report.md`) |

**Why the Brier score?** Readers report probabilities, and a proper scoring rule rewards both
discrimination and calibration without choosing a clinical threshold. Thresholded error rates
are secondary because no clinically validated threshold exists for these pathologies in this
dataset.

**Why per-reader worklists?** In deployment each radiologist has a queue. Budgeting per
worklist ensures every reader's review share is identical. Otherwise a policy could
concentrate reviews on readers who happen to be good, which is reader selection, not case
routing.
