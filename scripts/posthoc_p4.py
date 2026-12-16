"""POST-HOC analysis (not pre-registered in the protocol freeze), added after the final run.

Reason: the final budget curves showed the secondary baseline P4 (learned deferral) with a lower
point loss than the candidate P5 at b* = 0.25. This script quantifies P4 - P0 and P4 - P5 at
b* from the frozen per-read outputs, using the same two-way bootstrap settings. It reads only
results/final_v1/per_read_outputs.csv and writes results/posthoc/p4_contrasts.json. It does not
modify the final outputs and its results carry no confirmatory weight.
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from relianceguard.config import load_config
from relianceguard.statistics.bootstrap import pigeonhole_weights, two_way_bootstrap

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    cfg = load_config(ROOT / "configs" / "experiment.json").raw
    bs = cfg["bootstrap"]
    df = pd.read_csv(ROOT / "results" / "final_v1" / "per_read_outputs.csv")
    l0, l1 = df["L0"].to_numpy(), df["L1"].to_numpy()

    def loss(name: str):
        s = df[f"sel_b0.25__{name}"].to_numpy()
        return l0 + s * (l1 - l0)

    r, c = df["reader"].to_numpy(), df["case"].to_numpy()
    w = pigeonhole_weights(r, c, bs["replicates"], bs["seed"])
    p4, p5, p3c = loss("P4_learned_deferral"), loss("P5_value_of_review"), loss("P3c_calibrated_ai_risk")
    out = {"label": "POST-HOC, exploratory; not part of the frozen protocol", "budget": 0.25,
           "n_reads": int(len(df))}
    for k, v in {"P4_minus_P0": p4 - l0, "P4_minus_P5": p4 - p5, "P4_minus_P3c": p4 - p3c,
                 "P5_minus_P3c_check": p5 - p3c}.items():
        out[k] = two_way_bootstrap(v, r, c, bs["replicates"], bs["seed"], bs["alpha"],
                                   weights=w).as_dict()
    dst = ROOT / "results" / "posthoc" / "p4_contrasts.json"
    dst.write_text(json.dumps(out, indent=2))
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
