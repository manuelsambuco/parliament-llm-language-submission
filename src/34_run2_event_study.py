"""Run 2, stage 3: event study and pre-trend check (plan.md Test).

Poisson, offset log(n_tokens), deputy fixed effects, side; one dummy per half-year and its interaction with
prepared; reference 2022H1. Test half, main sample B. Pre-trend: joint Wald test of the pre interactions, and a
linear trend in the prepared-minus-spontaneous gap over the pre half-years projected to late (run-2 method, listed).
Output: results/34_run2_event_study.md, results/34_run2_event_study.csv, results/34_run2_event_study.png
"""

import importlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
c = importlib.import_module("30_run2_common")
SCRIPT = "src/34_run2_event_study.py"
BINS = [f"{y}H{h}" for y in range(2019, 2027) for h in (1, 2)]
REF = "2022H1"
PRE = ["2019H1", "2019H2", "2020H1", "2020H2", "2021H1", "2021H2", "2022H1", "2022H2"]
LATE = ["2025H1", "2025H2", "2026H1", "2026H2"]


def main():
    out = c.Report(SCRIPT)
    out("# Run 2, stage 3: event study (when does the gap appear?)", "",
        "Marker vocabulary only; not a measure of AI use.", "", "## Sample", "")
    d = c.add_terms(c.model_sample(c.load_analysis(), out, "B"))
    assert set(d.halfyear) <= set(BINS)
    terms = []
    for b in BINS:
        if b == REF:
            continue
        d[f"hy_{b}"] = (d.halfyear == b).astype(float)
        d[f"hyxp_{b}"] = d[f"hy_{b}"] * d.prep
        terms += [f"hy_{b}", f"hyxp_{b}"]
    out("", "Speeches per half-year and type, and deputies with both types in the half-year:", "",
        "| half-year | prepared | spontaneous | deputies with both types |", "|---|---|---|---|")
    for b in BINS:
        x = d[d.halfyear == b]
        both = int((x.groupby("speaker_id").speech_type.nunique() == 2).sum())
        out(f"| {b} | {(x.speech_type == 'prepared').sum()} | {(x.speech_type == 'spontaneous').sum()} | {both} |")
    out("")
    cols = c.usable(d, ["prep"] + terms + ["side_opp", "side_unk"], out)
    fit = c.fit_poisson(d, cols)
    sm = c.poisson_fe_statsmodels(d.markers, d[cols].to_numpy(), np.log(d.n_tokens), d.speaker_id)
    assert np.max(np.abs(fit["beta"] - sm["beta"])) < 1e-6
    out(f"N = {fit['N']}, G = {fit['G']}; converged: {fit['converged']}; equal to statsmodels GLM with dummies "
        f"(difference < 1e-6). Reference half-year: {REF} (plan.md).", "")
    se = np.sqrt(np.diag(fit["V"]))
    rows = []
    for b in BINS:
        r = {"halfyear": b, "period": "pre" if b in PRE else ("late" if b in LATE else "ramp")}
        for kind, name in [("level", f"hy_{b}"), ("interaction", f"hyxp_{b}")]:
            if b == REF:
                r[f"{kind}_coef"], r[f"{kind}_se"] = 0.0, 0.0
            elif name in cols:
                i = cols.index(name)
                r[f"{kind}_coef"], r[f"{kind}_se"] = fit["beta"][i], se[i]
            else:
                r[f"{kind}_coef"], r[f"{kind}_se"] = np.nan, np.nan
        rows.append(r)
    t = pd.DataFrame(rows)
    for kind in ["level", "interaction"]:
        t[f"{kind}_pct"] = 100 * (np.exp(t[f"{kind}_coef"]) - 1)
        t[f"{kind}_lo"] = 100 * (np.exp(t[f"{kind}_coef"] - c.Z95 * t[f"{kind}_se"]) - 1)
        t[f"{kind}_hi"] = 100 * (np.exp(t[f"{kind}_coef"] + c.Z95 * t[f"{kind}_se"]) - 1)
    out("## Coefficients (exp(b) − 1, 95% CI)", "",
        "Level = change of the spontaneous-speech rate relative to 2022H1. Interaction = change of the "
        "prepared-minus-spontaneous gap (log scale) relative to 2022H1.", "",
        "| half-year | period | level | 95% CI | prepared × half-year | 95% CI |", "|---|---|---|---|---|---|")
    for r in t.itertuples():
        if r.halfyear == REF:
            out(f"| {r.halfyear} | {r.period} | reference | | reference | |")
        else:
            out(f"| {r.halfyear} | {r.period} | {r.level_pct:+.1f}% | {r.level_lo:+.1f}% to {r.level_hi:+.1f}% | "
                f"{r.interaction_pct:+.1f}% | {r.interaction_lo:+.1f}% to {r.interaction_hi:+.1f}% |")
    pi = cols.index("prep")
    out("", f"prepared (gap in {REF}): {100 * (np.exp(fit['beta'][pi]) - 1):+.1f}% "
        f"(95% CI {100 * (np.exp(fit['beta'][pi] - c.Z95 * se[pi]) - 1):+.1f}% to "
        f"{100 * (np.exp(fit['beta'][pi] + c.Z95 * se[pi]) - 1):+.1f}%).", "")

    # pre-trend: joint Wald test
    pre_idx = [cols.index(f"hyxp_{b}") for b in PRE if b != REF and f"hyxp_{b}" in cols]
    bp = fit["beta"][pre_idx]
    Vp = fit["V"][np.ix_(pre_idx, pre_idx)]
    W = float(bp @ np.linalg.solve(Vp, bp))
    pW = float(stats.chi2.sf(W, len(pre_idx)))
    out("## Pre-trend check", "",
        f"- Joint Wald test that the {len(pre_idx)} pre-period interactions are all 0 (clustered covariance): "
        f"chi2 = {W:.2f}, df = {len(pre_idx)}, p = {pW:.3f}. Individual pre interactions with a 95% CI excluding 0: "
        f"{int(sum(abs(fit['beta'][i] / se[i]) > c.Z95 for i in pre_idx))} of {len(pre_idx)}.")

    # linear trend of the gap over pre half-years (reference fixed at 0), projected to late
    tindex = {b: i for i, b in enumerate(BINS)}
    T = np.column_stack([np.ones(len(PRE)), [tindex[b] for b in PRE]])
    P = np.linalg.inv(T.T @ T) @ T.T  # theta = P @ delta_pre (delta_REF = 0)
    k = len(cols)
    w_slope = np.zeros(k)
    w_proj = np.zeros(k)
    w_late = np.zeros(k)
    late_t = np.array([tindex[b] for b in LATE], float)
    for j, b in enumerate(PRE):
        if b == REF:
            continue
        i = cols.index(f"hyxp_{b}")
        w_slope[i] = P[1, j]
        w_proj[i] = P[0, j] + P[1, j] * late_t.mean()
    for b in LATE:
        w_late[cols.index(f"hyxp_{b}")] = 1 / len(LATE)
    w_dev = w_late - w_proj

    def lin(w):
        est = float(w @ fit["beta"])
        s = float(np.sqrt(w @ fit["V"] @ w))
        return est, s, est - c.Z95 * s, est + c.Z95 * s

    sl, proj, lt, dev = lin(w_slope), lin(w_proj), lin(w_late), lin(w_dev)
    pct = lambda v: 100 * (np.exp(v) - 1)
    out(f"- Linear trend of the gap over the {len(PRE)} pre half-years (OLS, equal weights, {REF} fixed at 0): "
        f"slope {sl[0]:+.4f} per half-year (log scale; 95% CI {sl[2]:+.4f} to {sl[3]:+.4f}).",
        f"- Projected gap change at the late half-years (mean of {', '.join(LATE)}): {pct(proj[0]):+.1f}% "
        f"(95% CI {pct(proj[2]):+.1f}% to {pct(proj[3]):+.1f}%).",
        f"- Observed mean late interaction: {pct(lt[0]):+.1f}% (95% CI {pct(lt[2]):+.1f}% to {pct(lt[3]):+.1f}%).",
        f"- Late minus projection: {pct(dev[0]):+.1f}% (95% CI {pct(dev[2]):+.1f}% to {pct(dev[3]):+.1f}%). "
        "All CIs from the clustered covariance of the event-study coefficients (delta method, linear).", "")
    w_prem = np.zeros(k)
    for b in PRE:
        if b != REF:
            w_prem[cols.index(f"hyxp_{b}")] = 1 / len(PRE)
    pm, lmp = lin(w_prem), lin(w_late - w_prem)
    out(f"- Added by run 2 (not in plan.md), because the gap in the reference half-year is lower than in 6 of the 7 other pre half-years (all 7 "
        f"pre interactions but one are positive; prepared "
        f"above): mean interaction over all {len(PRE)} pre half-years ({REF} = 0 included) {pct(pm[0]):+.1f}% "
        f"(95% CI {pct(pm[2]):+.1f}% to {pct(pm[3]):+.1f}%); mean late minus mean pre: {pct(lmp[0]):+.1f}% "
        f"(95% CI {pct(lmp[2]):+.1f}% to {pct(lmp[3]):+.1f}%). This compares late with the whole pre period, "
        "as the main test does, with equal weight per half-year.", "")
    out("Reading: the event study is descriptive about timing; with 18 deputies identifying the gap and few "
        "spontaneous speeches in some half-years, single half-year interactions are imprecise.")
    t.to_csv(c.RESULTS / "34_run2_event_study.csv", index=False)
    body = (c.RESULTS / "34_run2_event_study.csv").read_text()
    (c.RESULTS / "34_run2_event_study.csv").write_text(c.header(SCRIPT) + "\n" + body)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(9, 4.5))
    x = np.arange(len(BINS))
    ax.axhline(0, color="#888", lw=0.8)
    ax.axvline(BINS.index("2022H2") + 0.5, color="#bbb", ls="--", lw=0.8)
    ax.axvline(BINS.index("2024H2") + 0.5, color="#bbb", ls="--", lw=0.8)
    ax.errorbar(x, t.interaction_pct, yerr=[t.interaction_pct - t.interaction_lo, t.interaction_hi - t.interaction_pct],
                fmt="o", color="#2a6fbb", capsize=3)
    ax.set_xticks(x, BINS, rotation=45, ha="right")
    ax.set_ylabel("prepared × half-year, exp(b) − 1 (%)")
    ax.set_title("Event study: change of the prepared−spontaneous gap in marker rate vs 2022H1 (95% CI)", fontsize=10)
    fig.text(0.01, 0.005, c.TOOL + "; script: " + SCRIPT, fontsize=5.5, color="#666")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(c.RESULTS / "34_run2_event_study.png", dpi=150)
    out("", "Figure: results/34_run2_event_study.png (tool and model line printed in the figure).")
    out.write(c.RESULTS / "34_run2_event_study.md")


if __name__ == "__main__":
    main()
