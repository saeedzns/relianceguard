"""Configuration loading. All experiment constants live in configs/experiment.json."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = ROOT / "configs" / "experiment.json"

# AI-covered pathologies (alg_pred non-missing), verified in scripts/inspect_structure.py.
AI_PATHOLOGIES: tuple[str, ...] = (
    "105_pleural_other",
    "106_abnormal",
    "10_consolidation",
    "11_bacterial_pneumonialobar_pneum",
    "12_atelectasis",
    "13_lesion",
    "24_pneumothorax",
    "28_pleural_effusion",
    "2_airspace_opacity",
    "34_cardiomediastinal_abnormality",
    "3_edema",
    "41_cardiomegaly",
    "58_fracture",
    "68_fracture",
    "78_support_device_hardware",
)


@dataclass(frozen=True)
class Config:
    raw: dict[str, Any]

    def __getitem__(self, key: str) -> Any:
        return self.raw[key]

    @property
    def targets(self) -> list[str]:
        return list(self.raw["target_pathologies"])


def load_config(path: Path = CONFIG_PATH) -> Config:
    return Config(json.loads(path.read_text()))
