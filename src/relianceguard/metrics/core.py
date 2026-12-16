"""Loss and reliance metrics.

Losses are mean Brier scores over the target pathologies. All functions are pure and are
unit-tested against hand-computed examples in tests/test_metrics.py.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from relianceguard.data.reads import ai_col, p_col, y_col


def brier_matrix(prob: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Element-wise squared error (n x K)."""
    return (np.asarray(prob, float) - np.asarray(y, float)) ** 2


def read_losses(reads: pd.DataFrame, targets: list[str], label: str = "y") -> pd.DataFrame:
    """Per-read AI-alone loss L0, AI-assisted-reader loss L1 and value of review V = L0 - L1."""
    ycols = [f"{label}__{p}" for p in targets]
    y = reads[ycols].to_numpy(float)
    a = reads[[ai_col(p) for p in targets]].to_numpy(float)
    p = reads[[p_col(p) for p in targets]].to_numpy(float)
    l0 = brier_matrix(a, y).mean(axis=1)
    l1 = brier_matrix(p, y).mean(axis=1)
    return pd.DataFrame({"L0": l0, "L1": l1, "V": l0 - l1}, index=reads.index)


def policy_loss(l0: np.ndarray, l1: np.ndarray, selected: np.ndarray) -> np.ndarray:
    """Per-read realised loss: reviewed reads take L1, others L0."""
    selected = np.asarray(selected, bool)
    return np.where(selected, l1, l0)


def oversight_metrics(v: np.ndarray, selected: np.ndarray) -> dict[str, float]:
    """Review-allocation diagnostics (observed V, so evaluation-only)."""
    v = np.asarray(v, float)
    s = np.asarray(selected, bool)
    n_sel = int(s.sum())
    beneficial = v > 0
    return {
        "review_rate": float(s.mean()) if len(s) else float("nan"),
        "n_reviewed": n_sel,
        "benefit_per_reviewed_read": float(v[s].mean()) if n_sel else float("nan"),
        "unnecessary_review_rate": float((~beneficial[s]).mean()) if n_sel else float("nan"),
        "missed_beneficial_reviews": int((beneficial & ~s).sum()),
        "share_of_beneficial_reviewed": float(s[beneficial].mean()) if beneficial.any()
        else float("nan"),
    }


def reliance_counts(initial: np.ndarray, ai: np.ndarray, final: np.ndarray, y: np.ndarray,
                    threshold: float = 0.5) -> dict[str, int]:
    """Counts for Schemmer et al. (2023) RAIR/RSR and over/under-reliance.

    Inputs are probabilities (initial unassisted, AI, final assisted) and binary labels.
    Decisions are prob >= threshold.
    """
    hi = np.asarray(initial) >= threshold
    ha = np.asarray(ai) >= threshold
    hf = np.asarray(final) >= threshold
    y = np.asarray(y).astype(bool)
    init_ok, ai_ok, fin_ok = hi == y, ha == y, hf == y
    follows_ai = hf == ha
    return {
        "n": int(len(y)),
        "rair_num": int((~init_ok & ai_ok & fin_ok).sum()),
        "rair_den": int((~init_ok & ai_ok).sum()),
        "rsr_num": int((init_ok & ~ai_ok & fin_ok).sum()),
        "rsr_den": int((init_ok & ~ai_ok).sum()),
        "over_num": int((~ai_ok & follows_ai).sum()),
        "over_den": int((~ai_ok).sum()),
        "under_num": int((ai_ok & ~follows_ai).sum()),
        "under_den": int(ai_ok.sum()),
        "switch_num": int((hi != hf).sum()),
    }


def ratio(num: float, den: float) -> float:
    return float(num) / float(den) if den else float("nan")


def ece(prob: np.ndarray, y: np.ndarray, n_bins: int = 10) -> float:
    """Expected calibration error, equal-width bins on [0, 1], weighted by bin size."""
    prob = np.asarray(prob, float)
    y = np.asarray(y, float)
    bins = np.minimum((prob * n_bins).astype(int), n_bins - 1)
    total = 0.0
    for b in range(n_bins):
        m = bins == b
        if m.any():
            total += m.mean() * abs(prob[m].mean() - y[m].mean())
    return float(total)


def y_matrix(reads: pd.DataFrame, targets: list[str]) -> np.ndarray:
    return reads[[y_col(p) for p in targets]].to_numpy(float)
