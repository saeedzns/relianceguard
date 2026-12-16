"""M8 pilot: development block only, out-of-fold (crossed) policy scores.

EXPLORATORY. Uses load_development(); never touches the final-evaluation block.
Outputs: experiments/pilot/{pilot_results.json, curves.csv, diffs.csv, reliance_dev.json}.
"""

from __future__ import annotations

import json
import platform
import sys
import time

import numpy as np
import sklearn

from relianceguard.config import ROOT, load_config
from relianceguard.data.access import load_development
from relianceguard.experiments.evaluate import (
    DEPLOYABLE,
    ReaderRecalibrator,
    crossfit_scores,
    evaluate,
    extensions,
    pooled_meta_expert_check,
    reliance_design3,
)


def main(replicates: int = 1000) -> int:
    cfg = load_config()
    out = ROOT / "experiments/pilot"
    out.mkdir(parents=True, exist_ok=True)
    dev = load_development()
    assert set(dev["block"]) == {"dev"}
    t0 = time.perf_counter()
    oof = crossfit_scores(dev, cfg)
    t_fit = time.perf_counter() - t0
    ai = dev.loc[oof.index].reset_index(drop=True)
    scores = {k: oof[k].to_numpy(float) for k in DEPLOYABLE + ["_R_AI_hat", "_R_review_hat"]}
    nai = dev[dev["with_ai"] == 0]
    res, per_read = evaluate(ai, scores, nai, cfg, replicates, cfg["bootstrap"]["seed"])
    r = res["results"]
    oracle_gain = r["confirmatory"]["oracle_gain_at_bstar"]
    r["proposed_sesoi"] = cfg["sesoi_fraction_of_oracle_gain"] * oracle_gain
    r["runtime_seconds_crossfit_25_fits"] = t_fit
    r["pooled_meta_expert_E6"] = pooled_meta_expert_check(ai, cfg)
    r["environment"] = {"python": platform.python_version(), "numpy": np.__version__,
                        "sklearn": sklearn.__version__, "machine": platform.machine(),
                        "cpus": __import__("os").cpu_count()}
    r["label"] = "EXPLORATORY PILOT - development block only, out-of-fold scores"
    rc = ReaderRecalibrator(cfg.targets, cfg["models"]["platt_C"], cfg["models"]["prob_clip"])
    rc.fit(dev[dev["with_ai"] == 1])  # in-sample on dev: pilot only, labelled as such
    from relianceguard.models.estimators import PlattCalibrator
    acal = PlattCalibrator(cfg.targets, cfg["models"]["platt_C"], cfg["models"]["prob_clip"]).fit(dev)
    r["extensions"] = extensions(ai, scores, cfg, replicates, cfg["bootstrap"]["seed"], rc,
                                 ai_cal=acal)
    r["extensions"]["note"] = "E7 reader and E9 AI recalibration fitted in-sample on dev (pilot only)"
    # model stability: H1/H3 under different cross-fitting fold seeds
    stab = []
    for fs in (1, 2, 3):
        cfg2 = type(cfg)({**cfg.raw, "pilot": {**cfg["pilot"], "seed": fs}})
        o2 = crossfit_scores(dev, cfg2)
        a2 = dev.loc[o2.index].reset_index(drop=True)
        s2 = {k: o2[k].to_numpy(float) for k in DEPLOYABLE + ["_R_AI_hat", "_R_review_hat"]}
        r2, _ = evaluate(a2, s2, nai, cfg, 500, cfg["bootstrap"]["seed"])
        c2 = r2["results"]["confirmatory"]
        stab.append({"fold_seed": fs, "H1": c2["H1_P5_minus_P3c"]["estimate"],
                     "H2": c2["H2_P5_minus_P2"]["estimate"], "H3": c2["H3_P5_minus_P0"]["estimate"]})
    r["stability_across_fold_seeds"] = stab
    (out / "pilot_results.json").write_text(json.dumps(r, indent=1))
    res["curves"].to_csv(out / "curves.csv", index=False)
    res["diffs"].to_csv(out / "diffs.csv", index=False)
    rel = reliance_design3(dev, cfg, replicates, cfg["bootstrap"]["seed"])
    (out / "reliance_dev.json").write_text(json.dumps(rel, indent=1))
    print(json.dumps({k: r[k] for k in ["n_ai_reads", "n_readers", "n_cases", "confirmatory",
                                        "complementarity_S1", "estimator_quality",
                                        "proposed_sesoi", "pooled_meta_expert_E6", "extensions",
                                        "stability_across_fold_seeds"]}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
