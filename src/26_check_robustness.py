"""Independent recompute of stage 5 (run 1): counts and estimates of the robustness checks, main sample B.

Shares no code with src/20 or src/26 (AGENTS.md rule 20): pandas for every filter and count, statsmodels formula API
for the Poisson fits (C(dep) fixed effects, offset log(n_tokens)), statsmodels' clustered covariance rescaled to
G/(G-1) only. Compares every row of the 'Counts' table and the b and SE of late x prepared of the three models with
results/17_robustness.md at commit REF (rule 22). Tolerance for b and SE: 5e-5 (printed at 4 decimals); counts: exact.
Output: results/17_robustness_check.md (rule-15 header).
Usage:  uv run python src/26_check_robustness.py > results/17_robustness_check_stdout.txt
"""

import subprocess
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf

ROOT = Path(__file__).resolve().parents[1]
REF = "87c577c"
HEADER = ("# tool: Claude Code on the web (CLI 2.1.336); model: claude-opus-5-5 (configured and last served, per "
          f"get_session; effort high); script: src/26_check_robustness.py; reference: results/17 at commit {REF}")
lines = [HEADER]


def say(s=""):
    print(s)
    lines.append(s)


def fit(d):
    d = d.copy().reset_index(drop=True)
    d["late"] = (d["period"] == "late").astype(int)
    d["ramp"] = (d["period"] == "ramp").astype(int)
    d["prep"] = (d["speech_type"] == "prepared").astype(int)
    d["lp"] = d["late"] * d["prep"]
    d["rp"] = d["ramp"] * d["prep"]
    d["opp"] = (d["side"] == "opposition").astype(int)
    d["unk"] = (d["side"] == "unknown").astype(int)
    terms = ["late", "ramp", "prep", "lp", "rp"] + [t for t in ("opp", "unk") if d[t].any()]
    g = pd.factorize(d["dep"])[0]
    r = smf.glm("marker_count ~ C(dep) + " + " + ".join(terms) + " - 1", data=d, family=sm.families.Poisson(),
                offset=np.log(d["n_tokens"])).fit(cov_type="cluster", cov_kwds={"groups": g})
    N, K = len(d), len(r.params)
    return float(r.params["lp"]), float(np.sqrt(r.cov_params().loc["lp", "lp"] * (N - K) / (N - 1)))


def full_cells(d):
    c = d[d["period"].isin(["pre", "late"])].groupby("dep").apply(
        lambda x: x[["period", "speech_type"]].drop_duplicates().shape[0])
    return int((c == 4).sum())


def zero_filter(d):
    return d[d.groupby("dep")["marker_count"].transform("sum") > 0]


def main():
    print(HEADER + " (stdout)")
    d = pd.read_csv(ROOT / "results" / "12_analysis_test_half.csv", skiprows=1)
    d = d[(d["main_B"] == 1) & d["speech_type"].isin(["prepared", "spontaneous"])]
    mine = {}

    late = d[d["period"] == "late"].groupby("dep")["side"].agg(lambda s: set(s))
    grp = {}
    for dep in d["dep"].unique():
        s = late.get(dep)
        grp[dep] = ("no late speech" if s is None else s.pop() if s in ({"majority"}, {"opposition"})
                    else "mixed or unknown in late")
    d = d.assign(grp=d["dep"].map(grp))
    for g in ("majority", "opposition", "mixed or unknown in late", "no late speech"):
        mine[f"deputies, {g}"] = int(d.loc[d["grp"] == g, "dep"].nunique())
        mine[f"speeches, {g}"] = int((d["grp"] == g).sum())
    k = d[d["grp"].isin(["majority", "opposition"])]
    for g in ("majority", "opposition"):
        for p in ("pre", "ramp", "late"):
            mine[f"unknown dropped, {g}, {p}"] = int(((k["grp"] == g) & (k["period"] == p)
                                                      & (k["side"] == "unknown")).sum())
    k = k[k["side"] != "unknown"]
    est = {}
    for g in ("majority", "opposition"):
        m = zero_filter(k[k["grp"] == g])
        mine[f"model speeches, {g}"] = len(m)
        mine[f"model deputies, {g}"] = int(m["dep"].nunique())
        mine[f"deputies with both types in pre and late, {g}"] = full_cells(m)
        est[f"side in late: {g}"] = fit(m)
    for p in ("pre", "ramp", "late"):
        for t in ("prepared", "spontaneous"):
            mine[f"to_verify dropped, {p}, {t}"] = int(((d["to_verify"] == 1) & (d["period"] == p)
                                                        & (d["speech_type"] == t)).sum())
    v = zero_filter(d[d["to_verify"] == 0])
    mine["model speeches, without to_verify"] = len(v)
    mine["model deputies, without to_verify"] = int(v["dep"].nunique())
    mine["deputies with both types in pre and late, without to_verify"] = full_cells(v)
    est["B without to_verify"] = fit(v)

    md = subprocess.run(["git", "show", f"{REF}:results/17_robustness.md"], cwd=ROOT, capture_output=True,
                        check=True).stdout.decode().splitlines()
    i = md.index("## Counts (compared by src/26_check_robustness.py)")
    ref = {}
    for x in md[i + 3:]:
        if not x.startswith("| "):
            break
        _, key, val, _ = x.split("|")
        ref[key.strip()] = int(val)
    say("## Counts")
    say(f"| count | src/26 (results/17 at {REF}) | this script | equal |")
    say("|---|---|---|---|")
    ok = set(ref) == set(mine)
    for key in ref:
        eq = ref[key] == mine.get(key)
        ok &= eq
        say(f"| {key} | {ref[key]} | {mine.get(key)} | {eq} |")
    say(f"Same set of counts in both: {set(ref) == set(mine)}")

    say()
    say("## late x prepared (b and SE, G/(G-1); tolerance 5e-5)")
    say(f"| model | b src/26 | b here | SE src/26 | SE here | equal |")
    say("|---|---|---|---|---|---|")
    heads = {"side in late: majority": "### Group: majority", "side in late: opposition": "### Group: opposition",
             "B without to_verify": "## 2. Main test without"}
    for name, (b, se) in est.items():
        start = next(j for j, x in enumerate(md) if x.startswith(heads[name]))
        row = next(x for x in md[start:] if x.startswith("| late_x_prepared |")).split("|")
        rb, rse = float(row[2]), float(row[3])
        eq = abs(rb - b) < 5e-5 and abs(rse - se) < 5e-5
        ok &= eq
        say(f"| {name} | {rb:.4f} | {b:.6f} | {rse:.4f} | {se:.6f} | {eq} |")
    say()
    say(f"All equal: {ok}. Independent in code, not in library (statsmodels).")
    (ROOT / "results" / "17_robustness_check.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
