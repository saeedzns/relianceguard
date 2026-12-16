"""Build all report figures from frozen outputs (results/final_v1, results/posthoc).

Reads only committed result files; never touches data or the test block.
Writes PNG (200 dpi) and SVG to figures/. Run: python scripts/make_figures.py
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib
import matplotlib.ticker

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results" / "final_v1"
OUT = ROOT / "figures"

TEXT, TEXT2, GRID = "#191919", "#666666", "#e6e6e6"
S1, S2, S3, S4 = "#257de0", "#f47230", "#00b894", "#6a4ce2"  # validated categorical slots
NEUTRAL = "#9c9c9c"

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10, "text.color": TEXT, "axes.labelcolor": TEXT,
    "xtick.color": TEXT2, "ytick.color": TEXT2, "axes.edgecolor": GRID, "axes.linewidth": 1,
    "axes.spines.top": False, "axes.spines.right": False, "svg.fonttype": "none",
    "svg.hashsalt": "relianceguard",
})


def _save(fig, name: str) -> None:
    OUT.mkdir(exist_ok=True)
    for ext in ("png", "svg"):
        fig.savefig(OUT / f"{name}.{ext}", dpi=200, bbox_inches="tight", facecolor="white",
                    metadata={"Date": None} if ext == "svg" else None)
    plt.close(fig)


def _grid(ax, axis="y"):
    ax.grid(axis=axis, color=GRID, linewidth=1)
    ax.set_axisbelow(True)


def fig_budget_curves(curves: pd.DataFrame) -> None:
    piv = curves.pivot(index="budget", columns="policy", values="mean_loss")
    b = piv.index.to_numpy()
    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    _grid(ax)
    p0 = float(piv["P0_ai_only"].iloc[0])
    ax.axhline(p0, color=TEXT2, lw=1.5, ls=(0, (6, 4)), zorder=1)
    ax.text(0.30, p0 - 0.0004, f"AI alone (P0) {p0:.4f}", color=TEXT2, fontsize=9, va="top")
    series = [("P2_random", NEUTRAL, "Random (P2)"),
              ("P3c_calibrated_ai_risk", S2, "Calibrated AI risk (P3c)"),
              ("P5_value_of_review", S1, "Value of review (P5)"),
              ("P4_learned_deferral", S3, "Learned deferral (P4)"),
              ("P7_oracle_UNATTAINABLE", S4, "Oracle (P7, unattainable)")]
    for col, c, lab in series:
        y = piv[col].to_numpy()
        ax.plot(b, y, color=c, lw=2, marker="o", ms=4, zorder=3, label=lab,
                ls=(0, (2, 2)) if col.startswith("P7") else "-")
    ends = {"P2_random": 0.0687, "P3c_calibrated_ai_risk": 0.0722, "P5_value_of_review": 0.0618,
            "P4_learned_deferral": 0.0598, "P7_oracle_UNATTAINABLE": 0.0478}
    for col, c, lab in series:
        ax.text(0.765, ends[col], lab, color=TEXT, fontsize=8.5, va="center")
        ax.plot([0.75, 0.76], [piv[col].loc[0.75], ends[col]], color=c, lw=0.8)
    ax.axvline(0.25, color=GRID, lw=1, zorder=0)
    ax.text(0.255, 0.0435, "b* = 0.25", color=TEXT2, fontsize=8.5)
    ax.set_xlim(-0.02, 1.02)
    ax.set_xlabel("Review budget b (share of each reader's reads sent to the reader)")
    ax.set_ylabel("Mean Brier loss (lower is better)")
    ax.set_title("No deployable routing policy clearly beats AI alone; risk-based routing is worst",
                 loc="left", fontsize=11, color=TEXT)
    ax.legend(frameon=False, fontsize=8.5, loc="upper left", bbox_to_anchor=(0, -0.14), ncol=3)
    _save(fig, "fig1_budget_curves")


def _forest(ax, rows, sesoi=None):
    _grid(ax, "x")
    ax.axvline(0, color=TEXT2, lw=1)
    if sesoi is not None:
        ax.axvspan(-sesoi, sesoi, color="#f2f2f2", zorder=0)
    for i, (_lab, d, c) in enumerate(rows):
        y = len(rows) - 1 - i
        ax.plot([d["ci_low"], d["ci_high"]], [y, y], color=c, lw=2, solid_capstyle="round")
        ax.plot(d["estimate"], y, "o", color=c, ms=8, mec="white", mew=1.5, zorder=3)
        ax.text(1.02, y, f"{d['estimate']:+.4f} [{d['ci_low']:+.4f}, {d['ci_high']:+.4f}]",
                transform=ax.get_yaxis_transform(), va="center", fontsize=8.5, color=TEXT)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r[0] for r in reversed(rows)], color=TEXT)


def fig_confirmatory(res: dict, post: dict) -> None:
    c, e3, e2 = res["confirmatory"], res["E3_alternative_reference"], \
        res["E2_site_shift_tele_to_vinmac"]["confirmatory_contrasts"]
    rows = [("H1  P5 − P3c (primary)", c["H1_P5_minus_P3c"], S1),
            ("H1  alt. reference (E3)", e3["H1_P5_minus_P3c"], NEUTRAL),
            ("H1  site shift (E2)", e2["H1_P5_minus_P3c"], NEUTRAL),
            ("H1  excl. Design 3 (E4)", res["exploratory_E4"]["H1_excluding_design3"], NEUTRAL),
            ("H2  P5 − P2 random", c["H2_P5_minus_P2"], S1),
            ("H3  P5 − P0 AI alone", c["H3_P5_minus_P0"], S1),
            ("Post-hoc  P4 − P5", post["P4_minus_P5"], NEUTRAL),
            ("Post-hoc  P4 − P0", post["P4_minus_P0"], NEUTRAL)]
    fig, ax = plt.subplots(figsize=(7.2, 4.0))
    _forest(ax, rows, sesoi=c["sesoi"])
    ax.set_xlabel("Difference in mean Brier loss at b* = 0.25 (negative = first policy better)")
    ax.set_title("Confirmatory contrasts (blue) and sensitivity / post-hoc checks (grey)",
                 loc="left", fontsize=11)
    ax.xaxis.set_major_locator(matplotlib.ticker.MultipleLocator(0.005))
    fig.text(0.0, -0.04, "Shaded band: ±SESOI (0.0012). Lines: 95% two-way bootstrap CI. "
            "Holm p: H1 0.026, H2 0.172, H3 0.192.", fontsize=8, color=TEXT2)
    _save(fig, "fig2_confirmatory_forest")


def fig_complementarity(res: dict) -> None:
    s1, e7, e6 = res["complementarity_S1"], res["extensions"]["E7_recalibrated_reader"], \
        res["pooled_meta_expert_E6"]
    rows = [("AI alone (P0)", s1["AI_alone_on_AI_reads"]),
            ("AI-assisted reader (review all)", s1["AI_assisted_reader_all_reviewed"]),
            ("Unassisted reader (no-AI reads)", s1["unassisted_reader_on_noAI_reads"])]
    fig, ax = plt.subplots(figsize=(7.2, 2.8))
    _grid(ax, "x")
    for i, (_lab, d) in enumerate(rows):
        y = len(rows) - 1 - i
        ax.plot([d["ci_low"], d["ci_high"]], [y, y], color=S1, lw=2, solid_capstyle="round")
        ax.plot(d["estimate"], y, "o", color=S1, ms=8, mec="white", mew=1.5, zorder=3)
        ax.text(d["ci_high"] + 0.001, y, f"{d['estimate']:.4f}", va="center", fontsize=8.5)
    ax.set_yticks(range(3))
    ax.set_yticklabels([r[0] for r in reversed(rows)], color=TEXT)
    ax.set_xlabel("Mean Brier loss on held-out reads (lower is better; 95% CI)")
    ax.set_title("AI alone outperforms the AI-assisted radiologist (no complementarity)",
                 loc="left", fontsize=11)
    d = s1["assisted_minus_AI_alone"]
    note = (f"Paired difference assisted − AI = {d['estimate']:+.4f} [{d['ci_low']:.4f}, {d['ci_high']:.4f}]."
            " Sensitivity: "
            f"dev-recalibrated reader {e7['review_all_minus_AI']['estimate']:+.4f} (n.s.); "
            f"pooled meta-expert {e6['pooled_review_all_loss']:.4f} vs AI "
            f"{e6['ai_alone_loss_case_env_level']:.4f}.")
    fig.text(0.0, -0.12, note, fontsize=8, color=TEXT2)
    _save(fig, "fig3_complementarity")


def fig_reliance(res: dict) -> None:
    pooled = res["reliance_design3_S4"]["pooled_over_pathologies"]
    names = [("rair", "RAIR: switched to a correct AI"), ("rsr", "RSR: kept own correct answer"),
             ("over", "Over-reliance: final answer agreed with a wrong AI"),
             ("under", "Under-reliance: final answer disagreed with a correct AI")]
    fig, ax = plt.subplots(figsize=(7.2, 2.9))
    _grid(ax, "x")
    for i, (k, _lab) in enumerate(names):
        d, y = pooled[k], 3 - i
        ax.plot([d["ci_low"], d["ci_high"]], [y, y], color=S1, lw=2, solid_capstyle="round")
        ax.plot(d["estimate"], y, "o", color=S1, ms=8, mec="white", mew=1.5, zorder=3)
        ax.text(1.02, y, f"{d['estimate']:.2f}  ({d['num']}/{d['den']})", va="center", fontsize=8.5,
                transform=ax.get_yaxis_transform())
    ax.set_yticks(range(4))
    ax.set_yticklabels([n[1] for n in reversed(names)], color=TEXT)
    ax.set_xlim(0, 1)
    ax.set_xlabel("Rate (Design 3, 285 paired reads, 6 pathologies pooled, threshold 0.5; 95% CI)")
    ax.set_title("Reliance behaviour: correct AI advice adopted < half the time",
                 loc="left", fontsize=11)
    _save(fig, "fig4_reliance")


def main() -> None:
    res = json.loads((RES / "results.json").read_text())
    post = json.loads((ROOT / "results" / "posthoc" / "p4_contrasts.json").read_text())
    fig_budget_curves(pd.read_csv(RES / "budget_curves.csv"))
    fig_confirmatory(res, post)
    fig_complementarity(res)
    fig_reliance(res)
    print("wrote", sorted(p.name for p in OUT.iterdir()))


if __name__ == "__main__":
    main()
