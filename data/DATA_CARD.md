# Data card — Collab-CXR as used in RelianceGuard

**Source.** Moehring et al. (2025), *Scientific Data* 12:739; OSF z7apq; CC BY 4.0. Files and
SHA-256 hashes: `data/manifests/raw_manifest.json` (verified against OSF-published hashes).

**What it is.** An experiment in which 227 professional radiologists (teleradiology firms; the
VinMac health system, Vietnam) assessed subsets of 324 historical Stanford chest X-rays under four
randomised information environments (AI predictions yes/no × clinical history yes/no), across
three designs. Readers reported probabilities on a hierarchical schema of 104 pathologies. The AI
is the CheXpert model. The diagnostic standard comes from five board-certified radiologists who
are not experiment participants. The study was approved as exempt by the MIT COUHES (protocol
E-2953), per the data descriptor.

**Used here.**
- Reads by the 227 participants in AI-assisted environments (policy benchmark) and in no-AI
  environments (human-only reference and reliance analysis). Warm-up reads and the 10
  diagnostic-standard readers are excluded.
- Six target pathologies: AI-covered, ≥10 positive cases.
- Variables: identifiers (`experiment_id`, `uid_clean`, `patient_id`), design, session,
  environment, `probability`, `alg_pred`, `with_ai`, `with_ch`, `active_time`, site indicators,
  reference labels.

**Not used.** Images, click-stream, radiologist personal characteristics (debrief survey;
downloaded for provenance only), and treatment recommendations.

**Personal data.** Radiologist identifiers are pseudonymous study IDs. No patient demographics.
We publish no radiologist-level attributes beyond pseudonymous IDs in per-read outputs.

**Known issues.**
- The reference standard is a reader consensus, not definitive diagnosis (label indeterminacy).
- Hidden child pathologies are recorded as 0.
- Design 3's AI read always follows the unassisted read (order effect).
- Low prevalence for several pathologies.
- 5 reads lack `active_time`.
- Historical cases from one US health system: external validity is limited.
