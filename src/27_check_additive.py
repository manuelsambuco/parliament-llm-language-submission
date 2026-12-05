"""Independent recompute of stage 6 (run 1): additive models and the observed values of the prediction table.

Shares no code with src/20 or src/27 (AGENTS.md rule 20): pandas for samples and counts, statsmodels formula OLS
(C(dep) fixed effects) with statsmodels' clustered covariance rescaled to G/(G-1) only, its own period rule for the
sitting dates. Compares with results/18_additive_prediction.md at commit REF (rule 22); tolerance half a unit of the
printed digit; counts exact.
Output: results/18_additive_prediction_check.md (rule-15 header).
Usage:  uv run python src/27_check_additive.py > results/18_additive_prediction_check_stdout.txt
"""

import ast
import io
import re
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

ROOT = Path(__file__).resolve().parents[1]
REF = "228c1ae"
HEADER = ("# tool: Claude Code on the web (CLI 2.1.336); model: claude-opus-5-5 (configured and last served, per "
          f"get_session; effort high); script: src/27_check_additive.py; reference: results/18 at commit {REF}")
lines = [HEADER]
ok = True


def say(s=""):
    print(s)
    lines.append(s)


def show(commit, path):
    return subprocess.run(["git", "show", f"{commit}:{path}"], cwd=ROOT, capture_output=True, check=True).stdout.decode()


def cmp(name, ref, mine, tol):
    global ok
    e = abs(ref - mine) <= tol
    ok &= e
    say(f"| {name} | {ref} | {mine:.6f} | {e} |")


def ols(d, terms, name):
    d = d.reset_index(drop=True)
    g = pd.factorize(d["dep"])[0]
    r = smf.ols("rate ~ C(dep) + " + " + ".join(terms) + " - 1", data=d).fit(cov_type="cluster",
                                                                            cov_kwds={"groups": g})
    N, K = len(d), len(r.params)
    se = float(np.sqrt(r.cov_params().loc[name, name] * (N - K) / (N - 1)))
    return float(r.params[name]), se, float(np.sqrt((r.resid ** 2).sum() / (N - K)))


def main():
    print(HEADER + " (stdout)")
    md = show(REF, "results/18_additive_prediction.md").splitlines()
    d0 = pd.read_csv(ROOT / "results" / "12_analysis_test_half.csv", skiprows=1)
    d0 = d0[d0["speech_type"].isin(["prepared", "spontaneous"])]
    d0 = d0[d0.groupby("dep")["marker_count"].transform("sum") > 0].copy()
    d0["rate"] = 1000 * d0["marker_count"] / d0["n_tokens"]
    for c, v in (("late", "late"), ("ramp", "ramp")):
        d0[c] = (d0["period"] == v).astype(int)
    d0["prep"] = (d0["speech_type"] == "prepared").astype(int)
    d0["lp"], d0["rp"] = d0["late"] * d0["prep"], d0["ramp"] * d0["prep"]
    d0["opp"] = (d0["side"] == "opposition").astype(int)
    d0["unk"] = (d0["side"] == "unknown").astype(int)
    B = d0[d0["main_B"] == 1]
    A = d0

    say(f"| quantity | src/27 (results/18 at {REF}) | this script | equal |")
    say("|---|---|---|---|")
    b, se, rsd = ols(B, ["late", "ramp", "prep", "lp", "rp", "opp", "unk"], "lp")
    row = next(x for x in md if x.startswith("| late_x_prepared |")).split("|")
    cmp("additive main: b late x prepared", float(row[2]), b, 5e-4)
    cmp("additive main: SE", float(row[3]), se, 5e-4)
    rline = next(x for x in md if x.startswith("Residual SD after deputy FE"))
    cmp("residual SD", float(re.search(r"level\): ([\d.]+)", rline).group(1)), rsd, 5e-4)
    cmp("MDE 2.8 x SE", float(re.search(r"= ([\d.]+) per 1,000 tokens\.$", rline).group(1)), 2.8 * se, 5e-4)
    for t in ("late", "ramp"):
        bb, ss, _ = ols(B, ["late", "ramp", "opp", "unk"], t)
        dl = next(x for x in md if x.startswith(f"{t}: b = "))
        cmp(f"additive descriptive: b {t}", float(re.search(r"b = ([-\d.]+)", dl).group(1)), bb, 5e-4)
        cmp(f"additive descriptive: SE {t}", float(re.search(r"SE ([\d.]+)", dl).group(1)), ss, 5e-4)

    def cell(start):
        return next(x for x in md if x.startswith(start)).split("|")[3]

    pre = B[B["period"] == "pre"]
    c = cell("| Assumption: pre-period marker rate |")
    cmp("pre rate pooled", float(re.search(r"pooled ([\d.]+)", c).group(1)),
        1000 * pre["marker_count"].sum() / pre["n_tokens"].sum(), 5e-3)
    cmp("pre rate, mean of speech rates", float(re.search(r"speech rates ([\d.]+)", c).group(1)), pre["rate"].mean(),
        5e-3)
    c = cell("| Assumption: share of kept speeches labelled spontaneous |")
    for o, d in (("B", B), ("A", A)):
        cmp(f"share spontaneous {o} (%)", float(re.search(rf"{o} ([\d.]+)%", c).group(1)),
            100 * (d["speech_type"] == "spontaneous").mean(), 5e-2)
    c = cell("| Assumption: deputies in the main sample per half |")
    for o, d in (("B", B), ("A", A)):
        cmp(f"deputies {o}", int(re.search(rf"{o} (\d+)", c).group(1)), d["dep"].nunique(), 0)
    for start, f in (("| 5. Late spontaneous speeches, main sample |", "n"),
                     ("| 5. Deputies with late spontaneous speeches |", "d")):
        c = cell(start)
        for o, d in (("B", B), ("A", A)):
            s = d[(d["period"] == "late") & (d["speech_type"] == "spontaneous")]
            cmp(f"late spontaneous {'speeches' if f == 'n' else 'deputies'} {o}",
                int(re.search(rf"{o} (\d+)", c).group(1)), len(s) if f == "n" else s["dep"].nunique(), 0)

    pc = pd.read_csv(io.StringIO(show("1a19c4f", "results/03_parse_counts.csv")), skiprows=1)
    per = np.where(pc["date_in_report"] <= "2022-11-29", "pre",
                   np.where(pc["date_in_report"] <= "2024-12-31", "ramp", "late"))
    cnt = pd.Series(per).value_counts().to_dict()
    cnt["pre"] += 1                                     # 18-0474, not downloaded (results/03_build_report.md)
    for p in ("pre", "ramp", "late"):
        cmp(f"sampled sittings {p}", int(cell(f"| Assumption: sampled sittings, {p} |")), cnt[p], 0)
    spl = next(x for x in show("1a19c4f", "results/03_build_stdout.txt").splitlines() if "speeches by period:" in x)
    tot = sum(ast.literal_eval(spl.split("speeches by period:")[1].strip()).values())
    cmp("speeches per sampled sitting", float(cell("| Assumption: deputy speeches per sampled sitting |").split()[0]),
        tot / 310, 5e-2)
    r16 = show("ae938bd", "results/16_placebo_permutation.md").splitlines()
    for y in (2019, 2020):
        i = r16.index(f"## Placebo: fake launch date 30 Nov {y} (pre speeches only)")
        rr = next(x for x in r16[i:] if x.startswith("| post_x_prepared |")).split("|")
        bb, ss = float(rr[2]), float(rr[3])
        c = cell(f"| 4. Placebo 30 Nov {y}: CI including 0 |")
        lo, hi = (float(v) for v in re.search(r"1\.645\) ([-\d.]+) to ([-\d.]+)", c).groups())
        cmp(f"placebo {y}: 90% CI low", lo, bb - 1.6448536 * ss, 5e-5)
        cmp(f"placebo {y}: 90% CI high", hi, bb + 1.6448536 * ss, 5e-5)
    pooled = 1000 * pre["marker_count"].sum() / pre["n_tokens"].sum()
    for start, val in (("| Assumption: speech-level SD of the rate after deputy FE |", rsd),
                       ("| 2. SE of late x prepared (additive) |", se),
                       ("| 5. Smallest detectable effect at 80% power (additive) |", 2.8 * se)):
        c = cell(start)
        cmp(f"ratio to the pre rate: {start.split('|')[1].strip()}",
            float(re.search(r"relative to the pre rate: ([\d.]+)", c).group(1)), val / pooled, 5e-4)
    verdicts = [x.split("|")[5].strip() for x in md if x.startswith("| ") and x.count("|") == 6
                and not x.startswith("| prediction.md item") and not x.startswith("| term")]
    tally = {k: sum(v.split()[0] == k for v in verdicts) for k in ("inside", "outside")}
    tline = next(x for x in md if x.startswith("Rows: "))
    for k in ("inside", "outside"):
        cmp(f"tally {k} (recounted from the table rows)", int(re.search(rf"{k} (\d+)", tline).group(1)), tally[k], 0)
    say()
    say(f"All equal: {ok}. Independent in code, not in library (statsmodels).")
    (ROOT / "results" / "18_additive_prediction_check.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
