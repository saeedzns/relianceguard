# Known failure modes

## Of the policies

| Failure mode | Evidence | Consequence |
|---|---|---|
| **Confidence-targeted review sends reviewers to the cases they handle worst** | Pilot: corr(P3c score, V) = −0.17; P3c is the worst policy at every budget | "Review where the AI is uncertain" can increase harm |
| **Quota-driven review harms when average V < 0** | Pilot: every deployable policy is worse than P0 at b > 0 | A fixed review quota is not automatically safe; review should be allowed to abstain (E8) |
| Weak value-of-review estimation | Pilot: corr(V̂, V) = 0.13 with AI outputs and context only | Most oracle potential is not recoverable without richer decision-time information (e.g. reader history, images) |
| Reviewer-loss model extrapolation | Splines with constant extrapolation; few high-probability AI cases | Unstable V̂ at the extremes of AI output |
| Reader-agnostic policy | Reader identity excluded by design | Cannot exploit reader-specific skill (Martin2026ABCs suggests heterogeneity) |

## Of the evaluation

| Failure mode | Mitigation |
|---|---|
| Pooled-reader evaluation inflates the benefit of review | Individual reads are primary; pooling is quantified as E6 |
| Treating the diagnostic standard as truth | E3 alternative reference; label-indeterminacy caveat |
| Treating agreement as trust | Reliance metrics are behavioural only |
| Assuming routing does not change behaviour (A1) | Stated with every result; behavioural experiment proposed |
| Crash during the one-time final run | Dry-run rehearsal; attempt log written before test data are read; rerun rule in protocol |
| Brier loss penalises the probability scale, not only decisions | Secondary error-rate outcome; E7 recalibration |

## Of the software

| Failure mode | Guard |
|---|---|
| Test block read during development | `load_development()`; `load_final_evaluation()` locked without the freeze file |
| Policy given outcome columns | `_check_decision_time` raises (unit-tested) |
| Non-deterministic selection | SHA-256 tie-break (unit-tested for order invariance) |
| Silent partition change | Partition manifest body hash; `build_dataset.py` refuses a different partition |
| Frozen code edited after freeze | Runner checks SHA-256 of frozen files and a clean git tree |
