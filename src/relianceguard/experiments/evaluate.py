"""Evaluation engine shared by the development pilot and the final evaluation.

`evaluate` receives AI-assisted reads with policy scores already computed (fitted on other
data), plus the no-AI reads of the same block for the descriptive human-only reference.
"""

from __future__ import annotations

import time
from typing import Any

import numpy as np
import pandas as pd

from relianceguard.config import Config
from relianceguard.data.reads import DECISION_TIME_COLS, ai_col, p_col, y_col
from relianceguard.metrics.core import (
    brier_matrix,
    ece,
    oversight_metrics,
    ratio,
    read_losses,
    reliance_counts,
)
from relianceguard.policies.core import (
    fit_policies,
    oracle_scores_UNATTAINABLE,
    random_scores,
    select,
)
from relianceguard.statistics.bootstrap import holm, pigeonhole_weights, two_way_bootstrap

DEPLOYABLE = ["P3_confidence", "P3c_calibrated_ai_risk", "P4_learned_deferral",
              "P5_value_of_review"]


def crossfit_scores(dev: pd.DataFrame, cfg: Config) -> pd.DataFrame:
    """Out-of-fold scores on the development block, crossed over reader folds x case folds.

    For reader-fold i and case-fold j, models are fitted on reads whose reader is not in fold i
    AND whose case is not in fold j, then used to score block (i, j). Every scored read is
    therefore unseen in both its reader and its case.
    """
    k = cfg["pilot"]["crossfit_folds"]
    rng = np.random.default_rng(cfg["pilot"]["seed"])
    readers = np.array(sorted(dev["reader"].unique()), dtype=object)
    cases = np.array(sorted(dev["case"].unique()))
    rfold = dict(zip(rng.permutation(readers), np.arange(len(readers)) % k, strict=True))
    cfold = dict(zip(rng.permutation(cases), np.arange(len(cases)) % k, strict=True))
    rf = dev["reader"].map(rfold).to_numpy()
    cf = dev["case"].map(cfold).to_numpy()
    ai_mask = dev["with_ai"].to_numpy() == 1
    out = pd.DataFrame(index=dev.index[ai_mask], columns=DEPLOYABLE + ["_R_AI_hat", "_R_review_hat"],
                       dtype=float)
    for i in range(k):
        for j in range(k):
            train = dev[(rf != i) & (cf != j)]
            tgt = (rf == i) & (cf == j) & ai_mask
            if not tgt.any():
                continue
            fitted = fit_policies(train, cfg)
            sc = fitted.scores(dev.loc[tgt, DECISION_TIME_COLS])
            for name, v in sc.items():
                out.loc[dev.index[tgt], name] = v
    return out


def _sel_all(ai: pd.DataFrame, scores: dict[str, np.ndarray], budgets: list[float],
             n_random: int) -> dict[str, dict[float, np.ndarray]]:
    """Selections (or, for P2, selection frequencies over seeds) per policy and budget."""
    wl, ids = ai["reader"], ai["read_id"]
    sel: dict[str, dict[float, np.ndarray]] = {}
    for name, s in scores.items():
        sel[name] = {b: select(s, wl, ids, b).astype(float) for b in budgets}
    sel["P2_random"] = {}
    for b in budgets:
        acc = np.zeros(len(ai))
        for seed in range(n_random):
            acc += select(random_scores(len(ai), seed), wl, ids, b)
        sel["P2_random"][b] = acc / n_random  # per-read probability of review
    return sel


def evaluate(ai: pd.DataFrame, scores: dict[str, np.ndarray], nai: pd.DataFrame, cfg: Config,
             replicates: int, seed: int, sesoi: float | None = None,
             label: str = "y") -> tuple[dict[str, Any], pd.DataFrame]:
    """Compute all pre-specified quantities. Returns (results dict, per-read frame)."""
    t0 = time.perf_counter()
    ai = ai.reset_index(drop=True)
    targets = cfg.targets
    budgets = [float(b) for b in cfg["budgets"]]
    bstar = float(cfg["primary_budget"])
    alpha = cfg["bootstrap"]["alpha"]
    L = read_losses(ai, targets, label=label)
    l0, l1, v = L["L0"].to_numpy(), L["L1"].to_numpy(), L["V"].to_numpy()

    pol_scores = {k: np.asarray(scores[k], float) for k in DEPLOYABLE}
    pol_scores["P7_oracle_UNATTAINABLE"] = oracle_scores_UNATTAINABLE(v)
    sel = _sel_all(ai, pol_scores, budgets, cfg["random_policy_seeds"])

    reader, case = ai["reader"].to_numpy(), ai["case"].to_numpy()
    W = pigeonhole_weights(reader, case, replicates, seed)

    def boot(vals: np.ndarray, mask: np.ndarray | None = None) -> dict[str, float]:
        return two_way_bootstrap(vals, reader, case, replicates, seed, alpha, weights=W,
                                 mask=mask).as_dict()

    # per-read realised losses (P2 uses expected loss under random selection)
    loss = {name: {b: l0 + sb * (l1 - l0) for b, sb in d.items()} for name, d in sel.items()}
    loss["P0_ai_only"] = {b: l0 for b in budgets}

    # ---- budget curves (point estimates + oversight diagnostics)
    curves = []
    for name, d in loss.items():
        for b, lv in d.items():
            row = {"policy": name, "budget": b, "mean_loss": float(lv.mean())}
            if name in sel:
                s = sel[name][b]
                if name == "P2_random":
                    row.update({"review_rate": float(s.mean()),
                                "benefit_per_reviewed_read": float((s * v).sum() / s.sum())
                                if s.sum() else float("nan")})
                else:
                    row.update(oversight_metrics(v, s.astype(bool)))
                    t = ai["active_time"].to_numpy()
                    row["review_seconds_total"] = float(np.nansum(t[s.astype(bool)]))
            curves.append(row)
    curves_df = pd.DataFrame(curves)

    # ---- confirmatory: H1 (P5 vs P3c), H2 (P5 vs P2), H3 (P5 vs P0) at b*; Holm over 3
    d1 = loss["P5_value_of_review"][bstar] - loss["P3c_calibrated_ai_risk"][bstar]
    d2 = loss["P5_value_of_review"][bstar] - loss["P2_random"][bstar]
    d3 = loss["P5_value_of_review"][bstar] - l0
    h = {"H1": boot(d1), "H2": boot(d2), "H3": boot(d3)}
    adj = holm({k: r["p_two_sided"] for k, r in h.items()})
    oracle_gain = float(l0.mean() - loss["P7_oracle_UNATTAINABLE"][bstar].mean())

    def verdict(r: dict[str, float], p_adj: float, expect_negative: bool) -> str:
        """Direction-aware verdict; 'practical' requires |estimate| >= SESOI."""
        if p_adj >= alpha:
            return "inconclusive (Holm-adjusted p >= alpha)"
        neg = r["estimate"] < 0
        practical = sesoi is None or abs(r["estimate"]) >= sesoi
        direction = "as hypothesised" if neg == expect_negative else "OPPOSITE to hypothesis"
        size = "practically meaningful" if practical else "below practical threshold"
        return f"significant, {direction}, {size}"

    confirmatory = {
        "H1_P5_minus_P3c": {**h["H1"], "p_holm": adj["H1"],
                            "verdict": verdict(h["H1"], adj["H1"], True)},
        "H2_P5_minus_P2": {**h["H2"], "p_holm": adj["H2"],
                           "verdict": verdict(h["H2"], adj["H2"], True)},
        "H3_P5_minus_P0": {**h["H3"], "p_holm": adj["H3"],
                           "verdict": verdict(h["H3"], adj["H3"], False)},
        "sesoi": sesoi,
        "oracle_gain_at_bstar": oracle_gain,
        "theta_P0": float(l0.mean()),
    }

    # ---- secondary: differences vs P3c and P0 across budgets
    diffs = []
    for b in budgets:
        for a_name, b_name in [("P5_value_of_review", "P3c_calibrated_ai_risk"),
                               ("P5_value_of_review", "P0_ai_only"),
                               ("P4_learned_deferral", "P3c_calibrated_ai_risk"),
                               ("P3c_calibrated_ai_risk", "P0_ai_only"),
                               ("P3_confidence", "P3c_calibrated_ai_risk"),
                               ("P5_value_of_review", "P2_random")]:
            r = boot(loss[a_name][b] - loss[b_name][b])
            diffs.append({"a": a_name, "b": b_name, "budget": b, **r})
    diffs_df = pd.DataFrame(diffs)

    # ---- S1 complementarity: AI alone vs review-all vs unassisted reader (different reads)
    nai = nai.reset_index(drop=True)
    nai_loss = brier_matrix(nai[[p_col(p) for p in targets]].to_numpy(float),
                            nai[[f"{label}__{p}" for p in targets]].to_numpy(float)).mean(axis=1)
    nai_ai_loss = brier_matrix(nai[[ai_col(p) for p in targets]].to_numpy(float),
                               nai[[f"{label}__{p}" for p in targets]].to_numpy(float)).mean(axis=1)
    s1 = {
        "AI_alone_on_AI_reads": boot(l0),
        "AI_assisted_reader_all_reviewed": boot(l1),
        "assisted_minus_AI_alone": boot(l1 - l0),
        "unassisted_reader_on_noAI_reads": two_way_bootstrap(
            nai_loss, nai["reader"].to_numpy(), nai["case"].to_numpy(), replicates, seed,
            alpha).as_dict(),
        "unassisted_minus_AI_alone_on_noAI_reads": two_way_bootstrap(
            nai_loss - nai_ai_loss, nai["reader"].to_numpy(), nai["case"].to_numpy(),
            replicates, seed, alpha).as_dict(),
        "share_reads_review_helps(V>0)": float((v > 0).mean()),
        "share_reads_review_hurts(V<0)": float((v < 0).mean()),
    }

    # ---- S3: positive-finding reads and per-pathology
    ymat = ai[[f"{label}__{p}" for p in targets]].to_numpy(float)
    pos = ymat.sum(axis=1) > 0
    s3: dict[str, Any] = {"n_reads_with_positive": int(pos.sum()),
                          "H1_contrast_on_positive_reads": boot(d1, pos)}
    s5 = sel["P5_value_of_review"][bstar].astype(bool)
    s3c = sel["P3c_calibrated_ai_risk"][bstar].astype(bool)
    a_m = ai[[ai_col(p) for p in targets]].to_numpy(float)
    p_m = ai[[p_col(p) for p in targets]].to_numpy(float)
    per_path = {}
    for k, p in enumerate(targets):
        e0 = (a_m[:, k] - ymat[:, k]) ** 2
        e1 = (p_m[:, k] - ymat[:, k]) ** 2
        lk5 = np.where(s5, e1, e0)
        lk3 = np.where(s3c, e1, e0)
        per_path[p] = {"P5_minus_P3c": boot(lk5 - lk3),
                       "AI_brier": float(e0.mean()), "assisted_reader_brier": float(e1.mean())}
    s3["per_pathology"] = per_path

    # ---- calibration of the AI on this block (case level) and of the fitted risk estimate
    cases = ai.drop_duplicates("case")
    calib = {p: {"ece_10bin_raw_ai": ece(cases[ai_col(p)].to_numpy(), cases[f"{label}__{p}"].to_numpy()),
                 "prevalence": float(cases[f"{label}__{p}"].mean()),
                 "mean_ai_prob": float(cases[ai_col(p)].mean())} for p in targets}
    r_ai_hat = np.asarray(scores["_R_AI_hat"], float)
    r_rev_hat = np.asarray(scores["_R_review_hat"], float)
    est_quality = {
        "corr(R_AI_hat, L0)": float(np.corrcoef(r_ai_hat, l0)[0, 1]),
        "corr(R_review_hat, L1)": float(np.corrcoef(r_rev_hat, l1)[0, 1]),
        "corr(V_hat, V)": float(np.corrcoef(r_ai_hat - r_rev_hat, v)[0, 1]),
        "corr(P3c score, V)": float(np.corrcoef(scores["P3c_calibrated_ai_risk"], v)[0, 1]),
        "mean_R_AI_hat_minus_L0": float((r_ai_hat - l0).mean()),
        "mean_R_review_hat_minus_L1": float((r_rev_hat - l1).mean()),
        "spearman(P5,P3c)": float(pd.Series(scores["P5_value_of_review"]).rank().corr(
            pd.Series(scores["P3c_calibrated_ai_risk"]).rank())),
        "selection_overlap_P5_P3c_at_bstar": float((s5 & s3c).sum() / max(1, s5.sum())),
    }

    # ---- E4: excluding Design 3 readers (selections unchanged: worklists are reader-level)
    nd3 = (ai["design"] != 3).to_numpy()
    e4 = {"H1_excluding_design3": boot(d1, nd3)}

    results = {
        "n_ai_reads": int(len(ai)), "n_readers": int(ai["reader"].nunique()),
        "n_cases": int(ai["case"].nunique()), "n_noai_reads": int(len(nai)),
        "label": label, "primary_budget": bstar, "replicates": replicates, "bootstrap_seed": seed,
        "confirmatory": confirmatory, "complementarity_S1": s1, "harm_S3": s3,
        "ai_calibration": calib, "estimator_quality": est_quality, "exploratory_E4": e4,
        "runtime_seconds_evaluate": time.perf_counter() - t0,
    }
    per_read = ai[["read_id", "reader", "case", "design", "env"]].copy()
    per_read["L0"], per_read["L1"], per_read["V"] = l0, l1, v
    for k_ in DEPLOYABLE + ["_R_AI_hat", "_R_review_hat"]:
        per_read[f"score__{k_}"] = np.asarray(scores[k_], float)
    for name in sel:
        per_read[f"sel_b{bstar}__{name}"] = sel[name][bstar]
    return {"results": results, "curves": curves_df, "diffs": diffs_df}, per_read


def reliance_design3(block: pd.DataFrame, cfg: Config, replicates: int, seed: int,
                     label: str = "y") -> dict[str, Any]:
    """S4: RAIR/RSR etc. for Design-3 reader-case pairs (unassisted read, then assisted read)."""
    d3 = block[block["design"] == 3]
    first = d3[d3["with_ai"] == 0].set_index(["reader", "case"])
    second = d3[d3["with_ai"] == 1].set_index(["reader", "case"])
    idx = first.index.intersection(second.index)
    first, second = first.loc[idx], second.loc[idx]
    thr = cfg["reliance_threshold"]
    out: dict[str, Any] = {"n_pairs": int(len(idx)), "threshold": thr, "per_pathology": {}}
    pooled_rows = []
    for p in cfg.targets:
        c = reliance_counts(first[p_col(p)].to_numpy(), first[ai_col(p)].to_numpy(),
                            second[p_col(p)].to_numpy(), first[f"{label}__{p}"].to_numpy(), thr)
        out["per_pathology"][p] = {**c, "RAIR": ratio(c["rair_num"], c["rair_den"]),
                                   "RSR": ratio(c["rsr_num"], c["rsr_den"]),
                                   "overreliance": ratio(c["over_num"], c["over_den"]),
                                   "underreliance": ratio(c["under_num"], c["under_den"])}
        hi = first[p_col(p)].to_numpy() >= thr
        ha = first[ai_col(p)].to_numpy() >= thr
        hf = second[p_col(p)].to_numpy() >= thr
        y = first[f"{label}__{p}"].to_numpy().astype(bool)
        pooled_rows.append(pd.DataFrame({
            "reader": idx.get_level_values(0), "case": idx.get_level_values(1),
            "rair_n": (~(hi == y) & (ha == y) & (hf == y)).astype(float),
            "rair_d": (~(hi == y) & (ha == y)).astype(float),
            "rsr_n": ((hi == y) & ~(ha == y) & (hf == y)).astype(float),
            "rsr_d": ((hi == y) & ~(ha == y)).astype(float),
            "over_n": (~(ha == y) & (hf == ha)).astype(float), "over_d": (~(ha == y)).astype(float),
            "under_n": ((ha == y) & (hf != ha)).astype(float), "under_d": (ha == y).astype(float),
        }))
    pr = pd.concat(pooled_rows, ignore_index=True)
    W = pigeonhole_weights(pr["reader"].to_numpy(), pr["case"].to_numpy(), replicates, seed)
    pooled = {}
    for m in ["rair", "rsr", "over", "under"]:
        num, den = pr[f"{m}_n"].to_numpy(), pr[f"{m}_d"].to_numpy()
        reps = (W @ num) / np.where((W @ den) > 0, W @ den, np.nan)
        lo, hi_ = np.nanquantile(reps, [0.025, 0.975])
        pooled[m] = {"estimate": ratio(num.sum(), den.sum()), "num": int(num.sum()),
                     "den": int(den.sum()), "ci_low": float(lo), "ci_high": float(hi_)}
    out["pooled_over_pathologies"] = pooled
    out["note"] = ("Design 3 order is fixed (unassisted first). Decisions thresholded at "
                   f"{thr}. Agreement is behaviour, not trust.")
    return out


def pooled_meta_expert_check(ai: pd.DataFrame, cfg: Config, label: str = "y") -> dict[str, float]:
    """E6: how pooling readers (as in Sun et al. 2026) changes the apparent value of review.

    Averages AI-assisted reader probabilities per case x environment ('meta-expert') and
    compares the review-all loss and the share of reads where review helps with the individual
    reader evaluation on the same block.
    """
    targets = cfg.targets
    pcols = [p_col(p) for p in targets]
    g = ai.groupby(["case", "env"])
    pooled = g[pcols].mean().join(g[[ai_col(p) for p in targets] + [f"{label}__{p}" for p in targets]]
                                  .first())
    y = pooled[[f"{label}__{p}" for p in targets]].to_numpy(float)
    l0 = brier_matrix(pooled[[ai_col(p) for p in targets]].to_numpy(float), y).mean(axis=1)
    l1 = brier_matrix(pooled[pcols].to_numpy(float), y).mean(axis=1)
    ind = read_losses(ai, targets, label=label)
    return {
        "individual_review_all_loss": float(ind["L1"].mean()),
        "pooled_review_all_loss": float(l1.mean()),
        "ai_alone_loss_case_env_level": float(l0.mean()),
        "individual_share_V_positive": float((ind["V"] > 0).mean()),
        "pooled_share_V_positive": float(((l0 - l1) > 0).mean()),
        "n_case_env_units": int(len(pooled)),
        "mean_readers_per_unit": float(g.size().mean()),
    }


def y_cols(cfg: Config) -> list[str]:
    return [y_col(p) for p in cfg.targets]


class ReaderRecalibrator:
    """E7 (exploratory): per-pathology Platt map from AI-assisted reader probability to label,
    fitted on development AI reads. Reader-agnostic; tests whether review harm is a scale effect."""

    def __init__(self, targets: list[str], C: float, eps: float) -> None:
        from relianceguard.models.estimators import LogisticRegression  # sklearn re-export
        self._LR, self.targets, self.C, self.eps = LogisticRegression, targets, C, eps
        self.models: dict[str, Any] = {}

    def fit(self, dev_ai: pd.DataFrame) -> ReaderRecalibrator:
        from relianceguard.data.reads import logit
        for p in self.targets:
            m = self._LR(alpha=1.0 / self.C)
            m.fit(logit(dev_ai[p_col(p)], self.eps).reshape(-1, 1), dev_ai[y_col(p)].astype(int))
            self.models[p] = m
        return self

    def transform(self, reads: pd.DataFrame) -> np.ndarray:
        from relianceguard.data.reads import logit
        return np.column_stack([self.models[p].predict_proba(
            logit(reads[p_col(p)], self.eps).reshape(-1, 1))[:, 1] for p in self.targets])


def extensions(ai: pd.DataFrame, scores: dict[str, np.ndarray], cfg: Config, replicates: int,
               seed: int, reader_cal: ReaderRecalibrator | None, label: str = "y",
               ai_cal: Any = None) -> dict[str, Any]:
    """Secondary thresholded-error outcome; E7 recalibrated reader; E8 abstaining P5+."""
    ai = ai.reset_index(drop=True)
    targets = cfg.targets
    bstar = float(cfg["primary_budget"])
    thr = cfg["reliance_threshold"]
    reader, case = ai["reader"].to_numpy(), ai["case"].to_numpy()
    W = pigeonhole_weights(reader, case, replicates, seed)
    alpha = cfg["bootstrap"]["alpha"]

    def boot(vals: np.ndarray) -> dict[str, float]:
        return two_way_bootstrap(vals, reader, case, replicates, seed, alpha, weights=W).as_dict()

    y = ai[[f"{label}__{p}" for p in targets]].to_numpy(float)
    a = ai[[ai_col(p) for p in targets]].to_numpy(float)
    pr = ai[[p_col(p) for p in targets]].to_numpy(float)
    wl, ids = ai["reader"], ai["read_id"]
    sel = {k: select(np.asarray(scores[k], float), wl, ids, bstar) for k in DEPLOYABLE}
    out: dict[str, Any] = {}

    # Secondary: thresholded error rate (mean over targets of 1{decision != label})
    e0 = ((a >= thr) != y).mean(axis=1)
    e1 = ((pr >= thr) != y).mean(axis=1)
    err = {k: np.where(s, e1, e0) for k, s in sel.items()}
    out["secondary_error_rate"] = {
        "threshold": thr,
        "AI_alone": boot(e0), "review_all": boot(e1), "review_all_minus_AI": boot(e1 - e0),
        "P5_minus_P3c_at_bstar": boot(err["P5_value_of_review"] - err["P3c_calibrated_ai_risk"]),
        "P5_minus_P0_at_bstar": boot(err["P5_value_of_review"] - e0),
        "false_negative_rate_AI": float(((a < thr) & (y == 1)).sum() / max(1, (y == 1).sum())),
        "false_negative_rate_review_all": float(((pr < thr) & (y == 1)).sum() / max(1, (y == 1).sum())),
        "false_positive_rate_AI": float(((a >= thr) & (y == 0)).sum() / max(1, (y == 0).sum())),
        "false_positive_rate_review_all": float(((pr >= thr) & (y == 0)).sum() / max(1, (y == 0).sum())),
    }

    # E8: abstaining value-of-review policy (review only if V_hat > 0, up to the quota)
    vhat = np.asarray(scores["P5_value_of_review"], float)
    l0 = ((a - y) ** 2).mean(axis=1)
    l1 = ((pr - y) ** 2).mean(axis=1)
    s_plus = sel["P5_value_of_review"] & (vhat > 0)
    out["E8_P5plus_abstaining"] = {
        "review_rate": float(s_plus.mean()),
        "P5plus_minus_P0": boot(np.where(s_plus, l1, l0) - l0),
    }

    # E7: dev-recalibrated reader probabilities
    if reader_cal is not None:
        pc = reader_cal.transform(ai)
        l1c = ((pc - y) ** 2).mean(axis=1)
        out["E7_recalibrated_reader"] = {
            "review_all_minus_AI": boot(l1c - l0),
            "P5_selection_minus_P0": boot(np.where(sel["P5_value_of_review"], l1c, l0) - l0),
            "oracle_like_share_V_positive": float((l0 - l1c > 0).mean()),
        }

    # E9: asymmetric decision costs. Cost = R per missed finding, 1 per false positive,
    # averaged over targets. Bayes threshold t = 1/(1+R) applied to the dev-recalibrated AI
    # probability (a fair, cost-optimised AI) and to the reader's stated probability.
    if ai_cal is not None:
        q = ai_cal.predict(ai[DECISION_TIME_COLS])
        e9 = {}
        for R in (1.0, 2.0, 5.0, 10.0):
            t = 1.0 / (1.0 + R)

            def cost(prob: np.ndarray, t: float = t, R: float = R) -> np.ndarray:
                dec = prob >= t
                return (R * ((~dec) & (y == 1)) + 1.0 * (dec & (y == 0))).mean(axis=1)

            c0, c1 = cost(q), cost(pr)
            e9[f"FN:FP={R:g}"] = {
                "threshold": t, "AI_cost": float(c0.mean()), "review_all_cost": float(c1.mean()),
                "review_all_minus_AI": boot(c1 - c0),
                "P5_selection_minus_P0": boot(np.where(sel["P5_value_of_review"], c1, c0) - c0),
                "P3c_selection_minus_P0": boot(np.where(sel["P3c_calibrated_ai_risk"], c1, c0) - c0),
            }
        out["E9_asymmetric_costs"] = e9
    return out
