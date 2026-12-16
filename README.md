# RelianceGuard

**Risk-aware human oversight and appropriate reliance in AI-assisted decision-making**

> Independent, AI-assisted research prototype. Not affiliated with or endorsed by any university, hospital or the dataset's authors. Not peer-reviewed.

**Status:** early stage (Milestone 0–1). No results exist yet. See `PROJECT_STATUS.md`.

## Question (provisional, under review)

Under limited human review capacity, can review-allocation policies that use decision-time
estimates of *both* AI and human reliability improve AI-assisted decision quality compared with
confidence-based and fixed policies? This question is provisional and will be narrowed after the
literature review and dataset feasibility check (`research/feasibility_report.md`).

## Setup

```bash
uv venv .venv --python 3.13
uv pip install --python .venv/bin/python -r requirements.lock.txt
uv pip install --python .venv/bin/python -e .
.venv/bin/pytest
```

The full README (findings, figures, reproduction) will be written once results exist.
