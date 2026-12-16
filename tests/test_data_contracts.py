"""Data-contract and leakage tests on the real Collab-CXR data (skipped if not downloaded)."""

from __future__ import annotations

import json

import pytest

from relianceguard.config import ROOT, load_config
from relianceguard.data.access import load_development
from relianceguard.data.partition import Partition
from relianceguard.data.reads import DECISION_TIME_COLS, build_reads, load_raw, validate_reads

RAW = ROOT / "data/raw/collab_cxr/data_public.txt.gz"
pytestmark = pytest.mark.skipif(not RAW.exists(), reason="raw data not downloaded")


@pytest.fixture(scope="module")
def reads():
    cfg = load_config()
    return build_reads(load_raw(cfg), cfg), cfg


def test_validate_reads_passes_and_counts(reads):
    r, cfg = reads
    s = validate_reads(r, cfg)
    assert s["n_reads"] == 20960 and s["n_ai_reads"] == 10480
    assert s["n_readers"] == 227 and s["n_cases"] == 324
    assert all(v >= 10 for v in s["positives_per_target_cases"].values())


def test_build_is_deterministic(reads):
    r, cfg = reads
    r2 = build_reads(load_raw(cfg), cfg)
    assert r.equals(r2)


def test_frozen_partition_has_no_reader_or_case_overlap(reads):
    r, _ = reads
    part = Partition.from_manifest(json.loads((ROOT / "data/manifests/partition_v1.json").read_text()))
    b = part.block(r)
    dev, test = r[b == "dev"], r[b == "test"]
    assert set(dev["reader"]).isdisjoint(test["reader"])
    assert set(dev["case"]).isdisjoint(test["case"])
    assert (b == "test").sum() > 0 and (b == "dev").sum() > 0


def test_decision_time_columns_exclude_outcomes():
    forbidden = ("p__", "y__", "yalt__")
    assert not any(c.startswith(forbidden) for c in DECISION_TIME_COLS)
    assert "active_time" not in DECISION_TIME_COLS and "reader" not in DECISION_TIME_COLS


@pytest.mark.skipif(not (ROOT / "data/interim/reads.parquet").exists(), reason="not built")
def test_development_loader_returns_dev_only():
    d = load_development()
    assert set(d["block"]) == {"dev"}
