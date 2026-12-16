"""Unit tests on synthetic, hand-checkable inputs (no real data needed)."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from relianceguard.data.access import ProtectedDataError, load_final_evaluation
from relianceguard.data.partition import Partition
from relianceguard.metrics.core import (
    brier_matrix,
    ece,
    oversight_metrics,
    policy_loss,
    ratio,
    reliance_counts,
)
from relianceguard.models.estimators import PlattCalibrator
from relianceguard.policies.core import n_reviews, select
from relianceguard.statistics.bootstrap import holm, pigeonhole_weights, two_way_bootstrap


# ---------- metrics ----------
def test_brier_hand_example():
    assert np.allclose(brier_matrix([0.9, 0.2], [1, 1]), [0.01, 0.64])


def test_policy_loss_takes_l1_only_when_selected():
    out = policy_loss(np.array([0.3, 0.3]), np.array([0.1, 0.5]), np.array([True, False]))
    assert np.allclose(out, [0.1, 0.3])


def test_reliance_counts_known_example():
    # y=1 everywhere. Cases:
    # 0: init wrong(0.2), AI right(0.9), final right(0.8)  -> CAIR
    # 1: init wrong, AI right, final wrong(0.3)            -> under-reliance, RAIR den only
    # 2: init right(0.7), AI wrong(0.1), final right(0.6)  -> CSR
    # 3: init right, AI wrong, final wrong(0.2)            -> over-reliance
    # 4: init right, AI right, final right                 -> outside RAIR/RSR denominators
    init = [0.2, 0.2, 0.7, 0.7, 0.9]
    ai = [0.9, 0.9, 0.1, 0.1, 0.9]
    fin = [0.8, 0.3, 0.6, 0.2, 0.9]
    c = reliance_counts(np.array(init), np.array(ai), np.array(fin), np.ones(5))
    assert (c["rair_num"], c["rair_den"]) == (1, 2)
    assert (c["rsr_num"], c["rsr_den"]) == (1, 2)
    assert (c["over_num"], c["over_den"]) == (1, 2)   # case 3 follows wrong AI
    assert (c["under_num"], c["under_den"]) == (1, 3)  # case 1 rejects right AI
    assert c["switch_num"] == 2  # cases 0 and 3 change decision
    assert ratio(c["rair_num"], c["rair_den"]) == 0.5
    assert np.isnan(ratio(1, 0))


def test_rejecting_wrong_ai_does_not_imply_correct_final():
    # binary task: if AI is wrong and final != AI, final is correct; check counts are consistent
    c = reliance_counts(np.array([0.9]), np.array([0.1]), np.array([0.9]), np.array([1]))
    assert c["rsr_num"] == 1 and c["over_num"] == 0


def test_ece_perfect_and_bad():
    assert ece(np.array([0.0, 1.0]), np.array([0, 1])) == 0.0
    assert ece(np.array([0.95, 0.95]), np.array([0, 0])) == pytest.approx(0.95)


def test_oversight_metrics():
    m = oversight_metrics(np.array([0.2, -0.1, 0.3, 0.0]), np.array([True, True, False, False]))
    assert m["n_reviewed"] == 2
    assert m["benefit_per_reviewed_read"] == pytest.approx(0.05)
    assert m["unnecessary_review_rate"] == 0.5
    assert m["missed_beneficial_reviews"] == 1


# ---------- budget & selection ----------
@pytest.mark.parametrize("n,b,k", [(30, 0.25, 8), (30, 0.0, 0), (30, 1.0, 30), (10, 0.05, 1),
                                   (4, 0.5, 2), (7, 0.1, 1)])
def test_n_reviews(n, b, k):
    assert n_reviews(n, b) == k


def test_budget_enforced_per_worklist():
    rng = np.random.default_rng(0)
    wl = pd.Series(np.repeat(["a", "b", "c"], [30, 50, 7]))
    ids = pd.Series([f"r{i}" for i in range(len(wl))])
    sel = select(rng.random(len(wl)), wl, ids, 0.25)
    counts = pd.Series(sel).groupby(wl).sum()
    assert counts.to_dict() == {"a": 8, "b": 13, "c": 2}


def test_selection_picks_highest_scores():
    wl = pd.Series(["a"] * 4)
    ids = pd.Series(["w", "x", "y", "z"])
    sel = select(np.array([0.1, 0.9, 0.5, 0.2]), wl, ids, 0.5)
    assert sel.tolist() == [False, True, True, False]


def test_tie_breaking_deterministic_and_order_invariant():
    wl = pd.Series(["a"] * 6)
    ids = pd.Series([f"id{i}" for i in range(6)])
    s = np.zeros(6)
    sel1 = select(s, wl, ids, 0.5)
    perm = np.array([5, 3, 1, 0, 2, 4])
    sel2 = select(s[perm], wl.iloc[perm].reset_index(drop=True),
                  ids.iloc[perm].reset_index(drop=True), 0.5)
    chosen1 = set(ids[sel1])
    chosen2 = set(ids.iloc[perm].reset_index(drop=True)[sel2])
    assert chosen1 == chosen2 and len(chosen1) == 3


def test_select_rejects_nan_and_bad_budget():
    with pytest.raises(ValueError):
        select(np.array([np.nan]), pd.Series(["a"]), pd.Series(["x"]), 0.5)
    with pytest.raises(ValueError):
        n_reviews(5, 1.5)


# ---------- information access ----------
def test_policy_refuses_outcome_columns():
    df = pd.DataFrame({"case": [1, 2, 3, 4], "ai__2_airspace_opacity": [0.1, 0.8, 0.3, 0.9],
                       "y__2_airspace_opacity": [0, 1, 0, 1]})
    cal = PlattCalibrator(["2_airspace_opacity"], 1.0, 1e-4).fit(df)
    with pytest.raises(ValueError, match="non-decision-time"):
        cal.predict(df[["ai__2_airspace_opacity", "y__2_airspace_opacity"]])


# ---------- partition ----------
def test_partition_blocks_are_crossed_and_disjoint():
    reads = pd.DataFrame({"reader": ["r1", "r1", "r2", "r2"], "case": [1, 2, 1, 2]})
    p = Partition(frozenset({"r2"}), frozenset({2}), 0)
    assert p.block(reads).tolist() == ["dev", "unused", "unused", "test"]


def test_partition_manifest_roundtrip_and_tamper():
    p = Partition(frozenset({"r2", "r9"}), frozenset({2, 5}), 7)
    m = p.to_manifest()
    assert Partition.from_manifest(m) == p
    m["test_cases"] = [2]
    with pytest.raises(ValueError):
        Partition.from_manifest(m)


def test_final_block_locked_without_freeze(tmp_path):
    with pytest.raises(ProtectedDataError):
        load_final_evaluation(path=tmp_path / "x.parquet", freeze_path=tmp_path / "nofreeze.md")


# ---------- statistics ----------
def test_bootstrap_constant_values_zero_width():
    r = two_way_bootstrap(np.full(20, 0.3), np.repeat(np.arange(4), 5), np.tile(np.arange(5), 4),
                          200, 1)
    assert r.ci_low == pytest.approx(0.3) and r.ci_high == pytest.approx(0.3)
    assert r.p_two_sided == 0.0


def test_pigeonhole_weights_marginals():
    reader = np.repeat(np.arange(3), 4)
    case = np.tile(np.arange(4), 3)
    w = pigeonhole_weights(reader, case, 50, 3)
    assert w.shape == (50, 12)
    # each replicate's total weight equals (#readers) * (#cases) for a complete crossed design
    assert np.all(w.sum(axis=1) == 12)


def test_bootstrap_wider_than_naive_under_case_effects():
    rng = np.random.default_rng(1)
    nr, nc = 30, 40
    reader = np.repeat(np.arange(nr), nc)
    case = np.tile(np.arange(nc), nr)
    vals = rng.normal(0, 1, nc)[case] + rng.normal(0, 0.1, nr * nc)
    r = two_way_bootstrap(vals, reader, case, 1000, 2)
    naive_se = vals.std(ddof=1) / np.sqrt(len(vals))
    assert (r.ci_high - r.ci_low) > 4 * 1.96 * naive_se


def test_holm():
    adj = holm({"H1": 0.01, "H2": 0.04})
    assert adj["H1"] == pytest.approx(0.02) and adj["H2"] == pytest.approx(0.04)
    adj2 = holm({"H1": 0.03, "H2": 0.02})
    assert adj2["H2"] == pytest.approx(0.04) and adj2["H1"] == pytest.approx(0.04)


def test_bootstrap_mask_restricts_estimate_and_replicates():
    vals = np.array([1.0, 1.0, 5.0, 5.0])
    reader = np.array([0, 1, 0, 1])
    case = np.array([0, 0, 1, 1])
    r = two_way_bootstrap(vals, reader, case, 300, 4, mask=np.array([True, True, False, False]))
    assert r.estimate == 1.0 and r.ci_low == pytest.approx(1.0) and r.ci_high == pytest.approx(1.0)


def test_final_runner_refuses_without_freeze(tmp_path, monkeypatch):
    import importlib.util

    from relianceguard.config import ROOT
    spec = importlib.util.spec_from_file_location("rfe", ROOT / "scripts/run_final_evaluation.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    monkeypatch.setattr(mod, "FREEZE_DOC", tmp_path / "missing.md")
    monkeypatch.setattr(mod, "FREEZE_MANIFEST", tmp_path / "missing.json")
    with pytest.raises(SystemExit, match="protocol not frozen"):
        mod.check_guards(tmp_path)
