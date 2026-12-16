"""Two-way (pigeonhole) bootstrap for crossed reader x case data (Owen, 2007).

Readers and cases are resampled independently with replacement; each read gets weight
m_reader * n_case. The statistic is a weighted mean of a per-read quantity.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class BootResult:
    estimate: float
    ci_low: float
    ci_high: float
    p_two_sided: float
    replicates: int

    def as_dict(self) -> dict[str, float]:
        return {"estimate": self.estimate, "ci_low": self.ci_low, "ci_high": self.ci_high,
                "p_two_sided": self.p_two_sided, "replicates": self.replicates}


def _codes(x: np.ndarray) -> tuple[np.ndarray, int]:
    _, inv = np.unique(np.asarray(x), return_inverse=True)
    return inv, int(inv.max()) + 1


def pigeonhole_weights(reader: np.ndarray, case: np.ndarray, replicates: int,
                       seed: int) -> np.ndarray:
    """(replicates x n_reads) weight matrix."""
    rc, nr = _codes(reader)
    cc, nc = _codes(case)
    rng = np.random.default_rng(seed)
    mr = rng.multinomial(nr, np.full(nr, 1 / nr), size=replicates)  # (B, nr)
    mc = rng.multinomial(nc, np.full(nc, 1 / nc), size=replicates)  # (B, nc)
    return mr[:, rc] * mc[:, cc]


def weighted_means(values: np.ndarray, w: np.ndarray) -> np.ndarray:
    values = np.asarray(values, float)
    tot = w.sum(axis=1)
    out = np.full(w.shape[0], np.nan)
    ok = tot > 0
    out[ok] = (w[ok] @ values) / tot[ok]
    return out


def two_way_bootstrap(values: np.ndarray, reader: np.ndarray, case: np.ndarray,
                      replicates: int, seed: int, alpha: float = 0.05,
                      weights: np.ndarray | None = None,
                      mask: np.ndarray | None = None) -> BootResult:
    """Weighted-mean bootstrap. `mask` restricts the statistic to a subset of reads
    (both the point estimate and every replicate)."""
    values = np.asarray(values, float)
    w = pigeonhole_weights(reader, case, replicates, seed) if weights is None else weights
    if mask is not None:
        m = np.asarray(mask, bool)
        w = w * m[None, :]
        est = float(values[m].mean())
    else:
        est = float(values.mean())
    reps = weighted_means(values, w)
    reps = reps[~np.isnan(reps)]
    lo, hi = np.quantile(reps, [alpha / 2, 1 - alpha / 2])
    p = min(1.0, 2 * min((reps <= 0).mean(), (reps >= 0).mean()))
    return BootResult(est, float(lo), float(hi), float(p), int(len(reps)))


def holm(pvals: dict[str, float]) -> dict[str, float]:
    """Holm-Bonferroni adjusted p-values (monotone)."""
    items = sorted(pvals.items(), key=lambda kv: kv[1])
    m = len(items)
    adj: dict[str, float] = {}
    running = 0.0
    for i, (k, p) in enumerate(items):
        running = max(running, min(1.0, (m - i) * p))
        adj[k] = running
    return adj
