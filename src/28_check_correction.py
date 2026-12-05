"""Check of stage 7 (run 1): misclassification correction. Compares with results/19 at commit REF (rule 22).

Three parts, named by what they are:
  1. Model refit, independent in code (shares no code with src/20, src/15 or src/28): pandas for the samples,
     statsmodels formula Poisson (offset log(n_tokens)) and OLS (rate per 1,000 tokens) with C(dep) fixed effects,
     statsmodels' clustered covariance rescaled to G/(G-1) only. b and SE of late x prepared of the four models.
  2. Formula check, NOT independent: a and b recomputed with pandas from results/07_ab_strata.csv at DEBE (an output
     of src/15: n labelled, Manuel prepared, N used per stratum); corrected point values recomputed from them and the
     b of part 1, compared with results/19.
  3. Arithmetic check, NOT independent: counts of a - b <= 0, failed fits, draws used and percentile CIs recomputed with
     numpy on results/19_bootstrap_draws.csv at REF. The draws themselves are not redone.
Tolerance: half a unit of the printed digit; counts exact.
Output: results/19_misclass_correction_check.md (rule-15 header).
Usage:  uv run python src/28_check_correction.py > results/19_misclass_correction_check_stdout.txt
"""

import io
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf

ROOT = Path(__file__).resolve().parents[1]
REF = "21d6df9"
DEBE = "debe707"
HEADER = ("# tool: Claude Code on the web (CLI 2.1.336); model: claude-opus-5-5 (configured and last served, per "
          f"get_session; effort high); script: src/28_check_correction.py; reference: results/19 at commit {REF}")
lines = [HEADER]
ok = True
COMB = "combined (part 2 rows 21-50 + round 2, 80)"
R2 = "round 2 alone (50)"
MODELS = [("Poisson, B", "poisson", False, "all three"), ("Poisson, B without row 2.7", "poisson", True,
                                                           "without row 2.7"),
          ("additive, B", "ols", False, "all three"), ("additive, B without row 2.7", "ols", True, "without row 2.7")]


def say(s=""):
    print(s)
    lines.append(s)


def show(commit, path):
    return subprocess.run(["git", "show", f"{commit}:{path}"], cwd=ROOT, capture_output=True, check=True).stdout.decode()


def cmp(name, ref, mine, tol):
    global ok
    e = abs(ref - mine) <= tol
    ok &= bool(e)
    say(f"| {name} | {ref} | {mine:.6f} | {e} |")


def fit(d, fam):
    d = d.copy().reset_index(drop=True)
    d["late"] = (d["period"] == "late").astype(int)
    d["ramp"] = (d["period"] == "ramp").astype(int)
    d["prep"] = (d["speech_type"] == "prepared").astype(int)
    d["lp"], d["rp"] = d["late"] * d["prep"], d["ramp"] * d["prep"]
    d["opp"] = (d["side"] == "opposition").astype(int)
    d["unk"] = (d["side"] == "unknown").astype(int)
    d["rate"] = 1000 * d["marker_count"] / d["n_tokens"]
    terms = ["late", "ramp", "prep", "lp", "rp"] + [t for t in ("opp", "unk") if d[t].any()]
    g = pd.factorize(d["dep"])[0]
    rhs = " ~ C(dep) + " + " + ".join(terms) + " - 1"
    if fam == "poisson":
        r = smf.glm("marker_count" + rhs, data=d, family=sm.families.Poisson(),
                    offset=np.log(d["n_tokens"])).fit(cov_type="cluster", cov_kwds={"groups": g})
    else:
        r = smf.ols("rate" + rhs, data=d).fit(cov_type="cluster", cov_kwds={"groups": g})
    N, K = len(d), len(r.params)
    return float(r.params["lp"]), float(np.sqrt(r.cov_params().loc["lp", "lp"] * (N - K) / (N - 1)))


def pct_or_num(s, fam):
    s = s.strip()
    return float(s.rstrip("%")) / 100 if fam == "poisson" else float(s)


def main():
    print(HEADER + " (stdout)")
    md = show(REF, "results/19_misclass_correction.md").splitlines()

    # ---- 1. model refit ----
    d0 = pd.read_csv(ROOT / "results" / "12_analysis_test_half.csv", skiprows=1)
    d0 = d0[(d0["main_B"] == 1)]
    say("## 1. Model refit (independent in code)")
    say(f"| quantity | src/28 (results/19 at {REF}) | this script | equal |")
    say("|---|---|---|---|")
    beta = {}
    for name, fam, drop27, _ in MODELS:
        d = d0[d0["row27"] == 0] if drop27 else d0
        d = d[d["speech_type"].isin(["prepared", "spontaneous"])]
        d = d[d.groupby("dep")["marker_count"].transform("sum") > 0]
        b, se = fit(d, fam)
        beta[name] = b
        row = next(x for x in md if x.startswith(f"| {name} | {len(d)} |")).split("|")
        cmp(f"{name}: b", float(row[4]), b, 5e-5)
        cmp(f"{name}: SE", float(row[5]), se, 5e-5)

    # ---- 2. formula check ----
    st = pd.read_csv(io.StringIO(show(DEBE, "results/07_ab_strata.csv")), skiprows=1)
    say()
    say("## 2. Formula check (NOT independent: inputs are src/15's per-stratum counts)")
    say(f"| quantity | src/28 (results/19 at {REF}) | this script | equal |")
    say("|---|---|---|---|")
    ab = {}
    for (s, v, spec), g in st.groupby(["set", "label_version", "spontaneous_strata"]):
        pa = g[g["enters"] == "a"]
        pb = g[g["enters"] == "b"]
        a = float(pa["n_manuel_prepared"].iloc[0] / pa["n_labelled"].iloc[0])
        b = float((pb["N_used"] * pb["n_manuel_prepared"] / pb["n_labelled"]).sum() / pb["N_used"].sum())
        ab[(s, v, spec)] = (a, b)
        row = next(x for x in md if x.startswith(f"| {s} | {v} | {spec} |")).split("|")
        cmp(f"{s[:8]} {v} {spec}: a", float(row[4]), a, 5e-5)
        cmp(f"{s[:8]} {v} {spec}: b", float(row[5]), b, 5e-5)
    tab = {}
    for x in md:
        for name, fam, _, spec in MODELS:
            for v in ("v1", "v0.2"):
                if x.startswith(f"| {name} | {v} |"):
                    tab[(name, v)] = x.split("|")
    for name, fam, _, spec in MODELS:
        for v in ("v1", "v0.2"):
            a, b = ab[(COMB, v, spec)]
            eff = np.exp(beta[name]) - 1 if fam == "poisson" else beta[name]
            row = tab[(name, v)]
            tol = 5e-4
            cmp(f"{name} {v}: corrected", pct_or_num(row[5], fam), eff / (a - b), tol)

    # ---- 3. arithmetic check ----
    dr = pd.read_csv(io.StringIO(show(REF, "results/19_bootstrap_draws.csv")), skiprows=1)
    say()
    say("## 3. Arithmetic check on the saved draws (NOT independent; draws not redone)")
    say(f"| quantity | src/28 (results/19 at {REF}) | this script | equal |")
    say("|---|---|---|---|")
    bcols = [c for c in dr.columns if c.startswith("beta_")]
    assert len(dr) == 2000 and len(bcols) == 4
    for m, (name, fam, _, spec) in enumerate(MODELS):
        bt = dr[bcols[m]]
        for v in ("v1", "v0.2"):
            sp = spec.replace(" ", "_")
            a, b = dr[f"a_{v}_{sp}"], dr[f"b_{v}_{sp}"]
            row = tab[(name, v)]
            le0 = int((a - b <= 0).sum())
            failed = int(bt.isna().sum())
            use = (~bt.isna()) & (a - b > 0)
            eff = np.exp(bt[use]) - 1 if fam == "poisson" else bt[use]
            vals = (eff / (a[use] - b[use])).to_numpy()
            cmp(f"{name} {v}: draws a - b <= 0", int(row[7]), le0, 0)
            cmp(f"{name} {v}: failed fits", int(row[8]), failed, 0)
            cmp(f"{name} {v}: draws used", int(row[9]), len(vals), 0)
            if le0 / 2000 <= 0.025:
                lo_s, hi_s = row[6].split(" to ")
                lo, hi = np.percentile(vals, [2.5, 97.5])
                cmp(f"{name} {v}: CI low", pct_or_num(lo_s, fam), lo, 5e-4)
                cmp(f"{name} {v}: CI high", pct_or_num(hi_s, fam), hi, 5e-4)
    say()
    say(f"All equal: {ok}. Part 1 independent in code, not in library (statsmodels); parts 2 and 3 are formula and "
        "arithmetic checks, not independent.")
    (ROOT / "results" / "19_misclass_correction_check.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
