"""Independent recompute of the headline (run 1, stage 2): late x prepared on main sample B.

Shares no code with src/20 or src/23 (checking-results skill, step 3; AGENTS.md rule 20): reads the CSV with pandas,
builds the sample with its own filters, fits with the statsmodels formula API (Poisson GLM, C(dep) fixed effects,
offset log(n_tokens)), clustered covariance from statsmodels (its default small-sample correction
G/(G-1) x (N-1)/(N-K), K including the deputy dummies), and rescales it to G/(G-1) only, to compare with src/23.

Input:  results/12_analysis_test_half.csv. Output: results/14_main_test_check.md (rule-15 header).
Usage:  uv run python src/23_check_main_test.py > results/14_main_test_check_stdout.txt
"""

import math
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
import statsmodels.api as sm

ROOT = Path(__file__).resolve().parents[1]
HEADER = ("# tool: Claude Code on the web (CLI 2.1.336); model: claude-opus-5-5 (configured and last served, per "
          "get_session; effort high); script: src/23_check_main_test.py")
lines = [HEADER]


def say(s=""):
    print(s)
    lines.append(s)


def main():
    print(HEADER + " (stdout)")
    d = pd.read_csv(ROOT / "results" / "12_analysis_test_half.csv", skiprows=1)
    say(f"rows read: {len(d)}")
    n = len(d)
    d = d[d["main_B"] == 1]
    say(f"main_B == 1: {n} -> {len(d)}")
    n = len(d)
    d = d[d["speech_type"].isin(["prepared", "spontaneous"])]
    say(f"prepared or spontaneous: {n} -> {len(d)}")
    tot = d.groupby("dep")["marker_count"].transform("sum")
    n = len(d)
    d = d[tot > 0].copy()
    say(f"deputies with markers > 0: {n} -> {len(d)}")
    d["late"] = (d["period"] == "late").astype(int)
    d["ramp"] = (d["period"] == "ramp").astype(int)
    d["prep"] = (d["speech_type"] == "prepared").astype(int)
    d["opp"] = (d["side"] == "opposition").astype(int)
    d["unk"] = (d["side"] == "unknown").astype(int)
    d["lp"] = d["late"] * d["prep"]
    d["rp"] = d["ramp"] * d["prep"]
    d = d.reset_index(drop=True)
    groups = pd.factorize(d["dep"])[0]
    m = smf.glm("marker_count ~ late + ramp + prep + lp + rp + opp + unk + C(dep) - 1", data=d,
                family=sm.families.Poisson(), offset=np.log(d["n_tokens"]))
    res = m.fit(cov_type="cluster", cov_kwds={"groups": groups})
    N, G, K = len(d), len(np.unique(groups)), len(res.params)
    b = res.params["lp"]
    se_sm = res.bse["lp"]
    se_main = se_sm / math.sqrt((N - 1) / (N - K))
    say(f"N {N}, G {G}, K {K}; converged {res.converged}")
    say(f"late x prepared: b = {b:.6f}; exp(b) - 1 = {100 * (math.exp(b) - 1):.2f}%")
    say(f"SE statsmodels default {se_sm:.6f}; rescaled to G/(G-1) only {se_main:.6f}")
    say(f"95% CI (z, G/(G-1)): {100 * (math.exp(b - 1.959964 * se_main) - 1):.2f}% to "
        f"{100 * (math.exp(b + 1.959964 * se_main) - 1):.2f}%")
    (ROOT / "results" / "14_main_test_check.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
