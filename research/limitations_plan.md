# Limitations plan (anticipated; updated after results in `results.md`)

| Threat | Type | Mitigation or reporting |
|---|---|---|
| Readers may behave differently when only routed cases reach them (A1) | Construct / external validity | Not testable here; stated in every result statement; motivates the behavioural experiment (M17). |
| Reference standard is a 5-reader consensus (label indeterminacy) | Measurement | Sensitivity analysis with an alternative standard (E3); no clinical claims. |
| Brier loss over 6 pathologies weights all findings equally | Measurement | Per-pathology and positive-finding secondary analyses; no asymmetric clinical loss claimed. |
| Hidden child pathologies are recorded as 0 | Measurement | Treated as the reader's implied assessment; documented. |
| Design 3's AI read always comes second | Internal validity | Sensitivity excluding Design 3 (E4). |
| Policy-fitting variance not in the CIs | Statistical | Stated; exploratory refit sensitivity. |
| Few positives for some targets (11–14) | Statistical power | Per-pathology results labelled descriptive. |
| Historical cases from one health system; 227 readers from teleradiology and one Vietnamese system | External validity | No generalisation beyond this population. |
| Decision-time features are limited (no images) | Scope | Results concern routing on AI outputs and context only; image-based routing is out of scope. |
| No patient demographics | Fairness | No fairness claims about patients. Reader-site shift is a robustness check, not a fairness analysis. |
| Reading time is observed only after the read | Cost validity | Count budget is primary; time budget is exploratory with predicted cost. |
| Researcher degrees of freedom | Analytic | Protocol frozen before test scoring; pilot on development only; all attempts logged. |
