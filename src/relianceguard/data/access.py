"""Guarded access to the read table.

Development code must use `load_development()`. The final-evaluation block can only be
loaded through `load_final_evaluation()`, which requires the committed protocol-freeze record.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from relianceguard.config import ROOT

READS_PATH = ROOT / "data/interim/reads.parquet"
FREEZE_PATH = ROOT / "results/PROTOCOL_FREEZE.md"


class ProtectedDataError(PermissionError):
    pass


def _load(path: Path = READS_PATH) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(f"{path} missing; run scripts/acquire_data.py and "
                                "scripts/build_dataset.py")
    return pd.read_parquet(path)


def load_development(path: Path = READS_PATH) -> pd.DataFrame:
    """Development block only (dev readers x dev cases)."""
    d = _load(path)
    return d[d["block"] == "dev"].reset_index(drop=True)


def load_final_evaluation(path: Path = READS_PATH, freeze_path: Path = FREEZE_PATH) -> pd.DataFrame:
    if not freeze_path.exists():
        raise ProtectedDataError("final evaluation block is locked until the protocol is frozen")
    d = _load(path)
    return d[d["block"] == "test"].reset_index(drop=True)
