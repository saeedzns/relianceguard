"""Build the read-level table from the long Collab-CXR file, and validate it.

One row per read = (reader-session `uid_clean`, case `patient_id`, environment `treatment`).
Columns:
  ids:        read_id, reader (experiment_id), session_uid, case, env, design, session
  context:    with_ai, with_ch, site_vietnam, active_time
  AI:         ai__<pathology> for the 15 AI-covered pathologies (decision-time)
  reader:     p__<target> reader probability (OUTCOME side, never a policy input)
  reference:  y__<target>, yalt__<target> (OUTCOME side)
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from relianceguard.config import AI_PATHOLOGIES, ROOT, Config

ID_COLS = ["read_id", "reader", "session_uid", "case", "env", "design", "session"]
CONTEXT_COLS = ["with_ai", "with_ch", "site_vietnam", "active_time"]


def ai_col(p: str) -> str:
    return f"ai__{p}"


def p_col(p: str) -> str:
    return f"p__{p}"


def y_col(p: str) -> str:
    return f"y__{p}"


def yalt_col(p: str) -> str:
    return f"yalt__{p}"


DECISION_TIME_COLS = [ai_col(p) for p in AI_PATHOLOGIES] + ["with_ch", "site_vietnam"]


def load_raw(cfg: Config, root: Path = ROOT) -> pd.DataFrame:
    usecols = [
        "uid_clean", "experiment_id", "experiment_session", "design", "patient_id", "pathology",
        "treatment", "probability", "alg_pred", "with_ai", "with_ch", "group_vietnam",
        "group_ground_truth", "active_time", cfg["reference_label"], cfg["alt_reference_label"],
    ]
    return pd.read_csv(root / cfg["raw_file"], sep="\t", usecols=usecols, low_memory=False)


def build_reads(raw: pd.DataFrame, cfg: Config) -> pd.DataFrame:
    """Deterministically pivot the long file into one row per read (participants only)."""
    d = raw[(raw["group_ground_truth"] == 0) & (raw["treatment"] != "warmup")].copy()
    key = ["uid_clean", "patient_id", "treatment"]

    base = (
        d.drop_duplicates(key)[
            key + ["experiment_id", "experiment_session", "design", "with_ai", "with_ch",
                   "group_vietnam", "active_time"]
        ]
        .rename(columns={"uid_clean": "session_uid", "patient_id": "case", "treatment": "env",
                         "experiment_id": "reader", "experiment_session": "session",
                         "group_vietnam": "site_vietnam"})
    )
    base["read_id"] = (base["session_uid"].astype(str) + "|" + base["case"].astype(str) + "|"
                       + base["env"].astype(str))

    # AI predictions: deterministic per case x pathology.
    ai = (d[d["pathology"].isin(AI_PATHOLOGIES)]
          .drop_duplicates(["patient_id", "pathology"])
          .pivot(index="patient_id", columns="pathology", values="alg_pred"))
    ai = ai.reindex(columns=list(AI_PATHOLOGIES))
    ai.columns = [ai_col(c) for c in ai.columns]

    t = d[d["pathology"].isin(cfg.targets)]
    probs = t.pivot_table(index=key, columns="pathology", values="probability", aggfunc="first")
    probs = probs.reindex(columns=cfg.targets)
    probs.columns = [p_col(c) for c in probs.columns]
    probs = probs.reset_index().rename(
        columns={"uid_clean": "session_uid", "patient_id": "case", "treatment": "env"})

    labels = t.drop_duplicates(["patient_id", "pathology"])
    y = labels.pivot(index="patient_id", columns="pathology", values=cfg["reference_label"])
    y = y.reindex(columns=cfg.targets)
    y.columns = [y_col(c) for c in y.columns]
    ya = labels.pivot(index="patient_id", columns="pathology", values=cfg["alt_reference_label"])
    ya = ya.reindex(columns=cfg.targets)
    ya.columns = [yalt_col(c) for c in ya.columns]

    out = (base.merge(probs, on=["session_uid", "case", "env"], how="left", validate="1:1")
           .merge(ai, left_on="case", right_index=True, how="left", validate="m:1")
           .merge(y, left_on="case", right_index=True, how="left", validate="m:1")
           .merge(ya, left_on="case", right_index=True, how="left", validate="m:1"))
    out["with_ai"] = out["with_ai"].astype(int)
    out["with_ch"] = out["with_ch"].astype(int)
    out["site_vietnam"] = out["site_vietnam"].astype(int)
    out["design"] = out["design"].astype(int)
    cols = ID_COLS + CONTEXT_COLS + [ai_col(p) for p in AI_PATHOLOGIES]
    cols += [p_col(p) for p in cfg.targets] + [y_col(p) for p in cfg.targets]
    cols += [yalt_col(p) for p in cfg.targets]
    return out[cols].sort_values("read_id", kind="mergesort").reset_index(drop=True)


class DataValidationError(ValueError):
    pass


def validate_reads(reads: pd.DataFrame, cfg: Config) -> dict[str, object]:
    """Raise DataValidationError on contract violations; return a data-quality summary."""
    errs: list[str] = []
    if reads["read_id"].duplicated().any():
        errs.append("duplicate read_id")
    if not set(reads["env"]).issubset({"IN_AI", "NIN_AI", "IN_NAI", "NIN_NAI"}):
        errs.append(f"unexpected env values {set(reads['env'])}")
    env_ai = reads["env"].str.endswith("_AI") & ~reads["env"].str.endswith("NAI")
    if not (env_ai.astype(int) == reads["with_ai"]).all():
        errs.append("with_ai inconsistent with env")
    env_ch = reads["env"].str.startswith("IN_")
    if not (env_ch.astype(int) == reads["with_ch"]).all():
        errs.append("with_ch inconsistent with env")
    if not set(reads["design"]).issubset({1, 2, 3}):
        errs.append("unexpected design")
    for p in cfg.targets:
        for c in (p_col(p), ai_col(p)):
            s = reads[c]
            if s.isna().any():
                errs.append(f"missing values in {c}: {int(s.isna().sum())}")
            if ((s < 0) | (s > 1)).any():
                errs.append(f"out-of-range values in {c}")
        for c in (y_col(p), yalt_col(p)):
            if not set(reads[c].dropna().unique()).issubset({0, 1}):
                errs.append(f"non-binary label in {c}")
            if reads[c].isna().any():
                errs.append(f"missing label in {c}")
    # AI prediction must be constant per case (deterministic AI).
    ai_cols = [ai_col(p) for p in AI_PATHOLOGIES]
    if (reads.groupby("case")[ai_cols].nunique() > 1).any().any():
        errs.append("AI prediction varies within case")
    # A reader belongs to exactly one design.
    if (reads.groupby("reader")["design"].nunique() > 1).any():
        errs.append("reader spans several designs")
    if errs:
        raise DataValidationError("; ".join(errs))
    return {
        "n_reads": int(len(reads)),
        "n_ai_reads": int(reads["with_ai"].sum()),
        "n_readers": int(reads["reader"].nunique()),
        "n_cases": int(reads["case"].nunique()),
        "reads_by_design_env": {f"{k[0]}|{k[1]}": int(v) for k, v in
                                reads.groupby(["design", "env"]).size().items()},
        "missing_active_time": int(reads["active_time"].isna().sum()),
        "positives_per_target_cases": {
            p: int(reads.drop_duplicates("case")[y_col(p)].sum()) for p in cfg.targets},
        "ai_any_missing_nontarget": int(reads[ai_cols].isna().any(axis=1).sum()),
    }


def logit(x: np.ndarray | pd.Series, eps: float) -> np.ndarray:
    x = np.clip(np.asarray(x, dtype=float), eps, 1 - eps)
    return np.log(x / (1 - x))
