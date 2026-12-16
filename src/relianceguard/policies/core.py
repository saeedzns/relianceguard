"""Oversight policies and budget-constrained selection.

Deployable policies score reads from decision-time columns only. The oracle P7 is the only
function that receives outcomes, and it is named accordingly.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass

import numpy as np
import pandas as pd

from relianceguard.config import Config
from relianceguard.data.reads import DECISION_TIME_COLS, ai_col
from relianceguard.metrics.core import read_losses
from relianceguard.models.estimators import DeferralClassifier, PlattCalibrator, ReviewerLossModel


def tie_break_key(read_ids: pd.Series) -> np.ndarray:
    """Deterministic pseudo-random tie-break from SHA-256 of the read id."""
    return np.array([int(hashlib.sha256(str(r).encode()).hexdigest()[:12], 16) for r in read_ids],
                    dtype=np.int64)


def n_reviews(n: int, budget: float) -> int:
    """Per-worklist quota floor(b*n + 1/2), in [0, n]."""
    if not 0.0 <= budget <= 1.0:
        raise ValueError("budget must be in [0, 1]")
    return int(min(n, max(0, np.floor(budget * n + 0.5))))


def select(scores: np.ndarray, worklist: pd.Series, read_ids: pd.Series, budget: float) -> np.ndarray:
    """Within each worklist, select the top-n_reviews reads by score (higher = review first).

    Ties are broken by tie_break_key, so the selection is deterministic and order-independent.
    """
    scores = np.asarray(scores, float)
    if np.isnan(scores).any():
        raise ValueError("NaN policy score")
    df = pd.DataFrame({"s": scores, "w": worklist.to_numpy(), "t": tie_break_key(read_ids)})
    df = df.sort_values(["w", "s", "t"], ascending=[True, False, True], kind="mergesort")
    rank = df.groupby("w").cumcount()
    size = df.groupby("w")["s"].transform("size")
    quota = size.map(lambda n: n_reviews(int(n), budget))
    sel = pd.Series(rank.to_numpy() < quota.to_numpy(), index=df.index)
    return sel.reindex(range(len(scores))).to_numpy(bool)


@dataclass
class FittedPolicies:
    calibrator: PlattCalibrator
    reviewer: ReviewerLossModel
    deferral: DeferralClassifier
    targets: list[str]

    def scores(self, x: pd.DataFrame) -> dict[str, np.ndarray]:
        """Scores for deployable policies from decision-time columns only."""
        x = x[DECISION_TIME_COLS]
        a = x[[ai_col(p) for p in self.targets]].to_numpy(float)
        q = self.calibrator.predict(x)
        r_ai_raw = (a * (1 - a)).mean(axis=1)
        r_ai_cal = (q * (1 - a) ** 2 + (1 - q) * a**2).mean(axis=1)
        r_rev = self.reviewer.predict(x).mean(axis=1)
        return {
            "P3_confidence": r_ai_raw,
            "P3c_calibrated_ai_risk": r_ai_cal,
            "P4_learned_deferral": self.deferral.predict(x),
            "P5_value_of_review": r_ai_cal - r_rev,
            "_R_AI_hat": r_ai_cal,
            "_R_review_hat": r_rev,
        }


def fit_policies(dev_reads: pd.DataFrame, cfg: Config) -> FittedPolicies:
    """Fit all estimators on development data. `dev_reads` must be development-block reads."""
    m = cfg["models"]
    targets = cfg.targets
    dev_ai = dev_reads[dev_reads["with_ai"] == 1]
    cal = PlattCalibrator(targets, m["platt_C"], m["prob_clip"]).fit(dev_reads)
    rev = ReviewerLossModel(targets, m["reviewer_spline_knots"], m["reviewer_spline_degree"],
                            m["reviewer_ridge_alpha"]).fit(dev_ai)
    v = read_losses(dev_ai, targets)["V"].to_numpy()
    dfr = DeferralClassifier(m["deferral_C"], m["prob_clip"]).fit(dev_ai, v)
    return FittedPolicies(cal, rev, dfr, targets)


def random_scores(n: int, seed: int) -> np.ndarray:
    return np.random.default_rng(seed).random(n)


def oracle_scores_UNATTAINABLE(v_observed: np.ndarray) -> np.ndarray:
    """P7: ranks by the observed value of review. Uses outcomes; diagnostic upper bound only."""
    return np.asarray(v_observed, float)
