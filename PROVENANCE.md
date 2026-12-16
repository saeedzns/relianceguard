# Provenance of this repository's history

The research history was kept in a private repository until 2026-12-16. Before publication it was
rewritten with `git filter-repo` to remove material unrelated to the research: personal notes and
project-management files. As a result:

- **Every commit ID changed.** Commit order, dates, authorship and the file contents of all
  research code, data manifests, the frozen protocol and the final outputs are unchanged.
- **Frozen artifacts still record the original IDs.** `results/final_v1/results.json`,
  `results/final_v1/ATTEMPTS.log`, `results/freeze_manifest.json` and `results/PROTOCOL_FREEZE.md`
  cannot be edited without breaking their SHA-256 manifests, so they keep the pre-rewrite IDs.
  Use the map below to translate them.
- **Integrity does not depend on commit IDs.** `python scripts/verify_freeze.py` checks the
  SHA-256 of the 28 frozen files and the 4 final outputs against their manifests. It passes on
  this history.

| Event | Original ID | ID in this repository |
|---|---|---|
| Development pilot (parent of the freeze) | `3a6a905` | `c41f877` |
| Protocol freeze v1 (final run executed here) | `aebf054` | `0554068` |
| Final evaluation outputs committed | `6b4dcea` | `8776d2c` |

Removed files: personal planning and status notes, and generated report builds (HTML/PDF), which
are regenerated in the latest commit. No research data, results or analysis code were removed.
The report and summary PDFs were rebuilt from unchanged sources, with a generic
non-affiliation statement.
