# RelianceGuard

**Who should look again? A budget-constrained, individual-reader evaluation of review-routing
policies on real radiologist–AI interaction data.**

> Independent, AI-assisted research prototype. Not affiliated with or endorsed by any university,
> hospital or the dataset's authors. Retrospective analysis of a public dataset: no new
> participants, no ethics approval required or claimed, no clinical or production use.

📄 [Report (PDF)](report/report.pdf) · [One-page summary](report/one_page_summary.pdf) ·
[Results](research/results.md) · [Hypothesis verdicts](research/hypothesis_verdicts.md)

## The question

Human oversight of AI is often rationed: a person re-checks only some decisions, typically those
the AI is least sure about. With a fixed review budget, **which AI-assisted decisions should a
human review?** And is "review what the AI is unsure about" a good rule?

## What was done

- **Data.** [Collab-CXR](https://doi.org/10.1038/s41597-025-05054-0) (CC BY 4.0): 227 radiologists
  and 324 chest X-rays, with randomised AI assistance and clinical-history conditions.
- **Policies.** Each policy sends a fixed share b of every radiologist's AI-assisted reads to that
  radiologist; the AI alone decides the rest.
  - P0: AI only.
  - P2: random.
  - P3/P3c: raw or calibrated AI uncertainty.
  - P4: learned deferral classifier.
  - **P5: estimated value of review** (pre-specified primary).
  - P7: oracle, unattainable.
- **Evaluation.**
  - Crossed hold-out: 91 unseen radiologists × 129 unseen cases (1701 reads).
  - Two-way reader × case bootstrap.
  - Holm correction over three confirmatory hypotheses.
  - Protocol frozen (SHA-256 manifest) before a single, logged final run.

## Main findings (held-out block, Brier loss, lower is better)

![Budget curves](figures/fig1_budget_curves.png)

| Finding | Estimate (95% CI) |
|---|---|
| AI alone vs AI-assisted radiologist reviewing everything | 0.057 vs 0.071; difference +0.014 [0.006, 0.024] |
| Routing 25% by calibrated AI uncertainty vs no review | **+0.009 [0.003, 0.017], worse than no review** |
| **H1** value-of-review vs uncertainty routing | −0.008 [−0.015, −0.002], Holm p = 0.026. **Supported, but not robust** to the alternative reference standard or reader-site shift |
| **H2** value-of-review vs random | −0.002 [−0.005, 0.0004]: inconclusive |
| **H3** value-of-review vs AI alone | +0.001 [−0.0005, 0.004]: inconclusive; no policy beat AI alone |
| Pooled "meta-expert" instead of individual readers | Review appears helpful (0.053 < AI 0.060): **evaluation design flips the conclusion** |
| Radiologists' probabilities recalibrated on development data | Review-all harm disappears (+0.002 [−0.008, 0.014]) |
| Reliance (Design 3, 285 pairs) | Adopted a correct AI 41% of the time; agreed with a wrong AI 52% of the time |

**Negative results, reported deliberately.**
- The primary policy P5 was not distinguishable from the simpler deferral classifier P4
  (post-hoc, labelled).
- P5 never beat AI alone.
- H1 is fragile under sensitivity analyses.

## How to read these results

- **Retrospective, not prospective.** Policy values assume radiologists would read a routed case
  as they did in the experiment. If routing changes vigilance or reliance, the values change.
  [`research/future_behavioural_experiment.md`](research/future_behavioural_experiment.md)
  proposes a test.
- **"Agreement" is behaviour, not trust.**
- **Context-specific.** "AI better than radiologists" holds only for this AI model, these cases,
  this reference standard and Brier on raw probabilities. It is not a general claim.
- **Contribution.** This is an *evaluation benchmark*, not a new method. Value-of-review triage
  and learning-to-defer, including on this dataset, already exist; see
  [`research/research_gap.md`](research/research_gap.md).

## Repository map

| Path | Contents |
|---|---|
| `research/` | Literature review (40 verified sources), gap, estimand, hypotheses, SAP, protocol, pilot, results, verdicts, robustness and limitations, future experiment |
| `src/relianceguard/` | Data, partition, policies, estimators, metrics, bootstrap, evaluation |
| `scripts/` | Acquisition, dataset build, pilot, final runner, post-hoc check, figures, report build, freeze verifier |
| `configs/experiment.json` | Every constant and seed |
| `results/` | `PROTOCOL_FREEZE.md`, `freeze_manifest.json`, `final_v1/` (frozen outputs), `posthoc/` |
| `figures/` | PNG and SVG figures with text alternatives |
| `report/` | Report and one-page summary (Markdown, HTML, PDF) |
| `review/` | **Self-reviews** (labelled; not independent peer review) and the issue register |
| `docs/` | Reproducibility guide, code walkthrough |
| `dashboard/` | Optional read-only results explorer (`pip install -r dashboard/requirements.txt && streamlit run dashboard/app.py`) |
| `data/` | Data card, licence record, manifests (raw data is downloaded, never committed) |

## Reproduce

```bash
uv venv -p 3.13 .venv
uv pip install -p .venv/bin/python -r requirements.lock.txt
uv pip install -p .venv/bin/python --no-deps -e .
ruff check . && pytest -q
python scripts/verify_freeze.py
python scripts/acquire_data.py && python scripts/build_dataset.py
python scripts/make_figures.py
```

See [`docs/reproducibility.md`](docs/reproducibility.md), including why the final runner refuses
to run twice. Commit IDs were rewritten before publication; see [`PROVENANCE.md`](PROVENANCE.md). A known issue: the minimum versions in `pyproject.toml` are too loose (frozen file);
install from the lock file.

## AI assistance and authorship

The project was carried out by the author with substantial assistance from an AI coding assistant
for code, analysis and writing. All reviews are self-reviews. There has been no independent
replication.

## Licences

- Code: MIT ([LICENSE](LICENSE)).
- Data: Collab-CXR, CC BY 4.0, by Moehring et al. (2025); see
  [`data/DATA_LICENSE.md`](data/DATA_LICENSE.md).

The raw data are not redistributed here.

## Citation

If you refer to this work, cite the dataset (Moehring et al., *Scientific Data* 12:739, 2025),
and describe this repository as an independent research prototype.
