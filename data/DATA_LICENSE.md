# Data licence

| Item | Licence | Redistributed here? |
|---|---|---|
| Collab-CXR `data_public.txt.gz`, `debrief_responses_osf.xlsx` (Moehring et al., 2025; OSF z7apq) | **CC BY 4.0** (OSF node licence record, checked 2026-12-16) | **No.** Raw files are downloaded by `scripts/acquire_data.py` and git-ignored. |
| Derived aggregate results (`results/`) | CC BY 4.0 (derived from CC BY 4.0 data), with attribution below | Yes, aggregate and per-read outputs without additional personal data |
| Chest X-ray images (Stanford AIMI) | Separate usage agreement | Not used, not downloaded |

Attribution required by CC BY 4.0:
> Moehring, A. et al. A Dataset for Understanding Radiologist-Artificial Intelligence
> Collaboration. *Scientific Data* 12, 739 (2025). https://doi.org/10.1038/s41597-025-05054-0.
> Data: https://osf.io/z7apq/.

Changes made: we filter, aggregate and transform the data (see `src/relianceguard/data/`).
The original authors do not endorse this project.

Repository source code is MIT-licensed (`LICENSE`); that licence does not extend to the data.
