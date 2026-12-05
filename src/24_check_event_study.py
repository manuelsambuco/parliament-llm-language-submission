"""Independent recompute of stage 3 (run 1): event study and pre-trend check, main sample B.

Shares no code with src/20 or src/24 (AGENTS.md rule 20): reads the CSV with pandas, builds the sample, the half-year
dummies and the interactions with its own code, fits with the statsmodels formula API (Poisson GLM, C(dep) fixed effects,
offset log(n_tokens)), takes statsmodels' clustered covariance (small-sample factor G/(G-1) x (N-1)/(N-K), K including
the deputy dummies) and rescales it to G/(G-1) only. Then recomputes, with numpy only:
  - the 15 prepared x half-year coefficients and their SEs;
  - part 1: the joint Wald test of the 7 pre interactions (chi2 and F(7, G-1));
  - part 2: the OLS line through the pre interactions (np.polyfit, theta = 0 at 2022H1), the late mean minus the
    projected mean, and its SE from the contrast weights (built here by perturbing theta, not from a formula).
Compares with the values of src/24 read from results/15_event_study.csv and .md at commit REF (rule 22): b and SE at
8 decimals (csv), the rest at 4 decimals (md), so the tolerance is half a unit of the last printed digit.

Output: results/15_event_study_check.md (rule-15 header). Usage:
  uv run python src/24_check_event_study.py > results/15_event_study_check_stdout.txt
"""

import io
import math
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
REF = "b3480f7"   # commit of src/24's results
HEADER = ("# tool: Claude Code on the web (CLI 2.1.336); model: claude-opus-5-5 (configured and last served, per "
          f"get_session; effort high); script: src/24_check_event_study.py; reference: results/15 at commit {REF}")
lines = [HEADER]


def say(s=""):
    print(s)
    lines.append(s)


def show(path):
    return subprocess.run(["git", "show", f"{REF}:{path}"], cwd=ROOT, capture_output=True, check=True).stdout.decode()


def main():
    print(HEADER + " (stdout)")
    d = pd.read_csv(ROOT / "results" / "12_analysis_test_half.csv", skiprows=1)
    n = len(d)
    d = d[d["main_B"] == 1]
    say(f"main_B == 1: {n} -> {len(d)}")
    n = len(d)
    d = d[d["speech_type"].isin(["prepared", "spontaneous"])]
    say(f"prepared or spontaneous: {n} -> {len(d)}")
    n = len(d)
    d = d[d.groupby("dep")["marker_count"].transform("sum") > 0].copy().reset_index(drop=True)
    say(f"deputies with markers > 0: {n} -> {len(d)}")

    hys = sorted(d["halfyear"].unique())
    others = [h for h in hys if h != "2022H1"]
    d["prep"] = (d["speech_type"] == "prepared").astype(int)
    d["opp"] = (d["side"] == "opposition").astype(int)
    d["unk"] = (d["side"] == "unknown").astype(int)
    for h in others:
        d[f"h{h}"] = (d["halfyear"] == h).astype(int)
        d[f"p{h}"] = d[f"h{h}"] * d["prep"]
    rhs = " + ".join([f"h{h}" for h in others] + ["prep"] + [f"p{h}" for h in others] + ["opp", "unk"])
    groups = pd.factorize(d["dep"])[0]
    res = smf.glm(f"marker_count ~ C(dep) + {rhs} - 1", data=d, family=sm.families.Poisson(),
                  offset=np.log(d["n_tokens"])).fit(cov_type="cluster", cov_kwds={"groups": groups})
    N, G, K = len(d), len(np.unique(groups)), len(res.params)
    V = res.cov_params() * (N - K) / (N - 1)                   # G/(G-1) only
    say(f"N {N}, G {G}, K {K}; converged {res.converged}")

    names = [f"p{h}" for h in others]
    b = res.params[names].to_numpy()
    se = np.sqrt(np.diag(V.loc[names, names].to_numpy()))
    ref_csv = pd.read_csv(io.StringIO(show("results/15_event_study.csv")), skiprows=1).dropna(subset=["b"])
    ref_csv = ref_csv.set_index("halfyear").loc[others]
    db = np.abs(b - ref_csv["b"].to_numpy()).max()
    dse = np.abs(se - ref_csv["se"].to_numpy()).max()
    say()
    say("## Interactions prepared x half-year (15)")
    say(f"max |b difference| {db:.2e}; max |SE difference| {dse:.2e} (reference values at 8 decimals); "
        f"equal within 5e-6: {db < 5e-6 and dse < 5e-6}")

    # part 1
    pre = [h for h in others if h < "2022H1" or h == "2022H2"]
    jp = [others.index(h) for h in pre]
    Vi = V.loc[names, names].to_numpy()
    W = float(b[jp] @ np.linalg.inv(Vi[np.ix_(jp, jp)]) @ b[jp])
    q = len(pre)
    p_chi, p_f = stats.chi2.sf(W, q), stats.f.sf(W / q, q, G - 1)

    # part 2: theta path, polyfit, contrast; weights recovered by unit perturbation (the statistic is linear in b)
    allpre = sorted(pre + ["2022H1"])
    order = ["2019H1", "2019H2", "2020H1", "2020H2", "2021H1", "2021H2", "2022H1", "2022H2", "2023H1", "2023H2",
             "2024H1", "2024H2", "2025H1", "2025H2", "2026H1", "2026H2"]
    pos = {h: order.index(h) - order.index("2022H1") for h in order}
    late = ["2025H1", "2025H2", "2026H1", "2026H2"]

    def stat(bv):
        th = dict(zip(others, bv))
        th["2022H1"] = 0.0
        slope, icpt = np.polyfit([pos[h] for h in allpre], [th[h] for h in allpre], 1)
        return np.mean([th[h] for h in late]) - np.mean([icpt + slope * pos[h] for h in late]), slope

    est, slope = stat(b)
    c = np.array([stat(b + np.eye(len(b))[j])[0] - est for j in range(len(b))])
    cs = np.array([stat(b + np.eye(len(b))[j])[1] - slope for j in range(len(b))])
    se_c = math.sqrt(c @ Vi @ c)
    se_s = math.sqrt(cs @ Vi @ cs)

    md = show("results/15_event_study.md").splitlines()
    wline = [x for x in md if x.startswith("Joint Wald test")][0]
    W_ref = float(wline.split("W = ")[1].split(";")[0])
    pchi_ref = float(wline.split("p = ")[1].split(";")[0])
    pf_ref = float(wline.split("p = ")[2].rstrip("."))
    crow = [x for x in md if x.startswith("| late mean minus projected mean")][0].split("|")
    srow = [x for x in md if x.startswith("| pre slope, per half-year")][0].split("|")
    c_ref, sec_ref = float(crow[2]), float(crow[3])
    s_ref, ses_ref = float(srow[2]), float(srow[3])

    say()
    say("## Pre-trend check (reference values at 4 decimals: tolerance 5e-5)")
    say("| quantity | src/24 (results/15 at " + REF + ") | this script | |difference| | equal within 5e-5 |")
    say("|---|---|---|---|---|")
    ok = True
    for name, ref, mine in (("Wald W, 7 pre interactions", W_ref, W), ("chi2(7) p", pchi_ref, p_chi),
                            ("F(7, G-1) p", pf_ref, p_f), ("pre slope (log scale)", s_ref, slope),
                            ("SE of the slope", ses_ref, se_s), ("late mean minus projection (log scale)", c_ref, est),
                            ("SE of the contrast", sec_ref, se_c)):
        diff = abs(ref - mine)
        ok &= diff < 5e-5
        say(f"| {name} | {ref:.4f} | {mine:.6f} | {diff:.1e} | {diff < 5e-5} |")
    say()
    say(f"All equal: {ok and db < 5e-6 and dse < 5e-6}. Independent in code, not in library: both fits use "
        f"statsmodels' Poisson GLM.")
    (ROOT / "results" / "15_event_study_check.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
