"""Development-fitted estimators used by the deployable policies.

Every `fit` takes development data only; every `predict` takes decision-time features only
(columns in relianceguard.data.reads.DECISION_TIME_COLS). Hyperparameters come from config.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import SplineTransformer, StandardScaler

from relianceguard.config import AI_PATHOLOGIES
from relianceguard.data.reads import DECISION_TIME_COLS, ai_col, logit, p_col, y_col


def _check_decision_time(x: pd.DataFrame) -> None:
    extra = set(x.columns) - set(DECISION_TIME_COLS)
    if extra:
        raise ValueError(f"non-decision-time columns passed to a policy: {sorted(extra)}")


class PlattCalibrator:
    """Per-pathology Platt scaling q_k = sigmoid(alpha_k + beta_k * logit(a_k)).

    Fitted on one row per development *case* (the AI output and label are case-level).
    """

    def __init__(self, targets: list[str], C: float, eps: float) -> None:
        self.targets, self.C, self.eps = targets, C, eps
        self.models: dict[str, LogisticRegression] = {}

    def fit(self, dev_reads: pd.DataFrame) -> PlattCalibrator:
        cases = dev_reads.drop_duplicates("case")
        for p in self.targets:
            x = logit(cases[ai_col(p)], self.eps).reshape(-1, 1)
            m = LogisticRegression(alpha=1.0 / self.C)  # == C in sklearn<1.10
            m.fit(x, cases[y_col(p)].astype(int))
            self.models[p] = m
        return self

    def predict(self, x: pd.DataFrame) -> np.ndarray:
        _check_decision_time(x)
        cols = [self.models[p].predict_proba(logit(x[ai_col(p)], self.eps).reshape(-1, 1))[:, 1]
                for p in self.targets]
        return np.column_stack(cols)


class ReviewerLossModel:
    """Per-pathology regression of the AI-assisted reader's squared error on decision-time info."""

    def __init__(self, targets: list[str], n_knots: int, degree: int, alpha: float) -> None:
        self.targets = targets
        self.n_knots, self.degree, self.alpha = n_knots, degree, alpha
        self.models: dict[str, tuple[SplineTransformer, Ridge]] = {}

    def _design(self, x: pd.DataFrame, p: str, fit: bool) -> np.ndarray:
        a = x[[ai_col(p)]].to_numpy(float)
        if fit:
            st = SplineTransformer(n_knots=self.n_knots, degree=self.degree,
                                   extrapolation="constant")
            st.fit(a)
            self._st[p] = st
        basis = self._st[p].transform(a)
        return np.column_stack([basis, x["with_ch"].to_numpy(float),
                                x["site_vietnam"].to_numpy(float)])

    def fit(self, dev_ai_reads: pd.DataFrame) -> ReviewerLossModel:
        self._st: dict[str, SplineTransformer] = {}
        xdt = dev_ai_reads[DECISION_TIME_COLS]
        for p in self.targets:
            target = (dev_ai_reads[p_col(p)] - dev_ai_reads[y_col(p)]) ** 2
            r = Ridge(alpha=self.alpha)
            r.fit(self._design(xdt, p, fit=True), target.to_numpy(float))
            self.models[p] = (self._st[p], r)
        return self

    def predict(self, x: pd.DataFrame) -> np.ndarray:
        _check_decision_time(x)
        cols = [np.clip(self.models[p][1].predict(self._design(x, p, fit=False)), 0.0, 1.0)
                for p in self.targets]
        return np.column_stack(cols)


class DeferralClassifier:
    """Two-stage L2D-style rejector: logistic model of Pr(V > 0 | x)."""

    def __init__(self, C: float, eps: float) -> None:
        self.C, self.eps = C, eps

    def _features(self, x: pd.DataFrame) -> np.ndarray:
        lg = np.column_stack([logit(x[ai_col(p)], self.eps) for p in AI_PATHOLOGIES])
        return np.column_stack([lg, x["with_ch"].to_numpy(float), x["site_vietnam"].to_numpy(float)])

    def fit(self, dev_ai_reads: pd.DataFrame, v: np.ndarray) -> DeferralClassifier:
        self.model = make_pipeline(StandardScaler(), LogisticRegression(alpha=1.0 / self.C, max_iter=2000))
        self.model.fit(self._features(dev_ai_reads[DECISION_TIME_COLS]), (np.asarray(v) > 0).astype(int))
        return self

    def predict(self, x: pd.DataFrame) -> np.ndarray:
        _check_decision_time(x)
        return self.model.predict_proba(self._features(x))[:, 1]
