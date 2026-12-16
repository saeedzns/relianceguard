"""Crossed reader x case partition (see research/experimental_protocol.md).

DEV block = dev readers x dev cases; TEST block = test readers x test cases.
Off-diagonal blocks are never used.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass

import numpy as np
import pandas as pd

from relianceguard.data.reads import y_col


@dataclass(frozen=True)
class Partition:
    test_readers: frozenset[str]
    test_cases: frozenset[int]
    seed: int

    def block(self, reads: pd.DataFrame) -> pd.Series:
        """Return 'dev', 'test' or 'unused' for each read."""
        r_test = reads["reader"].isin(self.test_readers)
        c_test = reads["case"].isin(self.test_cases)
        out = np.where(r_test & c_test, "test", np.where(~r_test & ~c_test, "dev", "unused"))
        return pd.Series(out, index=reads.index, name="block")

    def to_manifest(self) -> dict:
        body = {
            "seed": self.seed,
            "test_readers": sorted(self.test_readers),
            "test_cases": sorted(int(c) for c in self.test_cases),
        }
        digest = hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()
        return {**body, "sha256_of_body": digest}

    @classmethod
    def from_manifest(cls, m: dict) -> Partition:
        body = {k: m[k] for k in ("seed", "test_readers", "test_cases")}
        digest = hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()
        if digest != m["sha256_of_body"]:
            raise ValueError("partition manifest hash mismatch")
        return cls(frozenset(m["test_readers"]), frozenset(int(c) for c in m["test_cases"]),
                   int(m["seed"]))


def _stratified_pick(units: pd.Series, strata: pd.Series, frac: float,
                     rng: np.random.Generator) -> set:
    picked: set = set()
    for s in sorted(strata.unique()):
        members = np.array(sorted(units[strata == s].unique()), dtype=object)
        k = int(round(frac * len(members)))
        picked.update(rng.choice(members, size=k, replace=False).tolist())
    return picked


def make_partition(reads: pd.DataFrame, targets: list[str], seed: int, reader_frac: float,
                   case_frac: float) -> Partition:
    rng = np.random.default_rng(seed)
    readers = reads.drop_duplicates("reader")[["reader", "design"]].sort_values("reader")
    test_readers = _stratified_pick(readers["reader"], readers["design"], reader_frac, rng)
    cases = reads.drop_duplicates("case")[["case"] + [y_col(p) for p in targets]]
    cases = cases.sort_values("case")
    any_pos = (cases[[y_col(p) for p in targets]].sum(axis=1) > 0).astype(int)
    test_cases = _stratified_pick(cases["case"], any_pos, case_frac, rng)
    return Partition(frozenset(test_readers), frozenset(int(c) for c in test_cases), seed)
