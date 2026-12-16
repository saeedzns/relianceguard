"""Optional read-only explorer for the frozen final results (M13, priority P2).

Reads only committed files in results/final_v1 and results/posthoc. It computes no new test
statistics apart from re-displaying the stored ones; the budget slider indexes stored curves.
Run: streamlit run dashboard/app.py
"""

from __future__ import annotations

import json
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results" / "final_v1"
LABELS = {"P0_ai_only": "P0 AI only", "P2_random": "P2 random", "P3_confidence": "P3 confidence",
          "P3c_calibrated_ai_risk": "P3c calibrated AI risk", "P4_learned_deferral": "P4 learned deferral",
          "P5_value_of_review": "P5 value of review", "P7_oracle_UNATTAINABLE": "P7 oracle (unattainable)"}

st.set_page_config(page_title="RelianceGuard results explorer", layout="wide")
st.title("RelianceGuard: frozen results explorer")
st.caption("Independent, AI-assisted research prototype. Not affiliated with or endorsed by any "
           "university, hospital or the dataset's authors. Retrospective analysis of public data; "
           "policy values assume no behaviour change under routing (A1). No clinical use.")

res = json.loads((RES / "results.json").read_text())
curves = pd.read_csv(RES / "budget_curves.csv")
diffs = pd.read_csv(RES / "policy_differences.csv")

c1, c2, c3 = st.columns(3)
c1.metric("AI alone (Brier)", f"{res['confirmatory']['theta_P0']:.4f}")
c2.metric("AI-assisted reader, review all",
          f"{res['complementarity_S1']['AI_assisted_reader_all_reviewed']['estimate']:.4f}")
c3.metric("Held-out reads / readers / cases", f"{res['n_ai_reads']} / {res['n_readers']} / {res['n_cases']}")

st.subheader("Budget curves (S2)")
piv = curves.pivot(index="budget", columns="policy", values="mean_loss").rename(columns=LABELS)
chosen = st.multiselect("Policies", list(piv.columns), default=list(piv.columns))
COLORS = {"P0 AI only": "#666666", "P2 random": "#9c9c9c", "P3 confidence": "#ee7fac",
          "P3c calibrated AI risk": "#f47230", "P4 learned deferral": "#00b894",
          "P5 value of review": "#257de0", "P7 oracle (unattainable)": "#6a4ce2"}
long = piv[chosen].reset_index().melt("budget", var_name="policy", value_name="mean Brier loss")
chart = alt.Chart(long).mark_line(point=True, strokeWidth=2).encode(
    x=alt.X("budget:Q", title="Review budget b"),
    y=alt.Y("mean Brier loss:Q", scale=alt.Scale(zero=False)),
    color=alt.Color("policy:N", scale=alt.Scale(domain=list(COLORS), range=list(COLORS.values()))),
    tooltip=["policy", "budget", alt.Tooltip("mean Brier loss:Q", format=".4f")],
).properties(height=380)
st.altair_chart(chart, use_container_width=True)
st.dataframe(piv[chosen].round(4))

st.subheader("Policy contrasts at a stored budget")
b = st.select_slider("Budget", options=sorted(diffs["budget"].unique()), value=0.25)
show = diffs[diffs["budget"] == b][["a", "b", "estimate", "ci_low", "ci_high", "p_two_sided"]]
st.dataframe(show.round(4), hide_index=True)
st.caption("Only b = 0.25 contrasts H1–H3 are confirmatory (Holm-corrected in results.json); "
           "all other rows are secondary or exploratory, uncorrected.")

st.subheader("Confirmatory verdicts (b = 0.25)")
conf = res["confirmatory"]
rows = [{"hypothesis": k, "estimate": v["estimate"], "ci_low": v["ci_low"], "ci_high": v["ci_high"],
         "p_holm": v["p_holm"], "verdict": v["verdict"]}
        for k, v in conf.items() if isinstance(v, dict)]
st.dataframe(pd.DataFrame(rows).round(4), hide_index=True)
st.info("H1 is not robust to the alternative reference standard (E3) or reader-site shift (E2). "
        "See research/hypothesis_verdicts.md.")

st.subheader("Reliance on Design-3 pairs (S4): agreement behaviour, not trust")
pooled = res["reliance_design3_S4"]["pooled_over_pathologies"]
st.dataframe(pd.DataFrame(pooled).T[["estimate", "num", "den", "ci_low", "ci_high"]].round(3))
