# Dataset comparison (assessed 2026-12-16)

| Criterion | A. TU Delft Fine-Grained Reliance | **B. Collab-CXR (selected)** | C. CIFAR-10H | D. OpenL2D / FiFAR | E. HAIID |
|---|---|---|---|---|---|
| Scientific relevance | High: multi-step reliance | **High: real experts, real AI, randomised AI access** | Low for oversight: annotations only | Medium: L2D with capacity constraints | Medium-high: two-stage advice taking |
| Accessibility | **Embargoed until 2026-12-31** (paper under TOCHI review); OSF view-only reviewer link exists but is not public | **Public OSF download** | Public (GitHub) | Public | Public (GitHub) |
| Licence | CC BY 4.0 (after embargo) | **CC BY 4.0** (OSF record) | Not checked (dataset rejected on design grounds) | Per repository (not checked in depth) | MIT (repository LICENSE file; covers the CSV in the repo) |
| Real human behaviour | Yes (N = 233, per abstract) | **Yes: 227 professional radiologists** | Yes, but unassisted labelling only | **No: synthetic experts** | Yes: >1,100 crowdworkers + 37 dermatologists |
| Real AI recommendations | Not verified (paper read at abstract level) | **Yes: CheXpert model probabilities** | No | Model scores yes; experts synthetic | **Mostly no**: "AI" advice is relabelled average crowd advice with random perturbation, except dermatology (ResNet-18) |
| Independent human decision observed | Yes (multi-step) | **Yes: no-AI environments; Design 3 same case before AI** | Yes | Synthetic | Yes (response_1) |
| AI-assisted decision observed | Yes | **Yes: 10,480 AI-assisted reads** | No | Synthetic | Yes (response_2) |
| Ground truth | Fact-check labels | Diagnostic standard from 5 board-certified radiologists (label indeterminacy) | Original CIFAR labels | Fraud labels | Task labels |
| Review cost observed | Unknown | **Yes: active reading time per read** | No | Capacity simulated | No |
| Randomisation | Yes (conditions) | **Yes: information environments, within and between readers** | n/a | n/a | Advice source randomised |
| Sample size | 233 participants | 324 cases × 26 readers/case on average; 227 readers | Not verified (rejected on design grounds) | 30k × 50 synthetic | 35,670 interactions |
| Privacy | Unknown until release | De-identified IDs; no patient demographics; radiologist characteristics in debrief survey | Anonymous | Synthetic | De-identified; self-reported demographics |
| Implementation complexity | Unknown | Moderate (hierarchical pathology schema, 3 designs) | Low | Low-moderate | Low |
| Feasible by 18 Dec | **No** (embargo) | **Yes** | Yes, but unsuitable | Yes, but synthetic | Yes |

## Decision

**Primary dataset: Collab-CXR.** It is the only candidate that combines real expert decision
makers, a real AI model, randomised AI availability, AI-alone and AI-assisted outcomes observed
for the same case, and observed review time.

- **A** is rejected for this project's timeline only: its data are under the authors' embargo. The OSF
  view-only link in the 4TU record is a private review link, and using it would circumvent the
  embargo, so it was **not** accessed. It is a strong replication target after 2026-12-31.
- **C** is rejected: it contains no AI-assisted decisions. Using its annotations as
  "oversight" would mean simulating behaviour.
- **D** is rejected as primary because its experts are synthetic. It is acceptable only as
  separately labelled supplementary stress-testing, which we do not run (time).
- **E** is rejected as primary because the "AI" label on crowd-derived advice limits construct
  validity for AI-oversight claims. It is kept as a possible future replication on lay
  participants.

Other searched sources: OpenAlex searches for "Collab-CXR" and "radiologist AI delegation"
returned derivative analyses of Collab-CXR (Sun2026L2DG, Nour2026SciRep, Martin2026ABCs) but no
other open dataset of this kind. The search was not exhaustive.
