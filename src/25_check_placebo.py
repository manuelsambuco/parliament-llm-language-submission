"""Independent check of stage 4 (run 1): placebo models and permutation p-value, main sample B.

Shares no code with src/20 or src/25 (AGENTS.md rule 20).
  - Placebo 2019 and 2020: pandas sample (main_B, pre, prepared or spontaneous, deputies with markers > 0), statsmodels
    formula Poisson with C(dep), offset log(n_tokens); statsmodels' clustered covariance rescaled to G/(G-1) only.
    Compares b and SE of post x prepared with results/16_placebo_permutation.md at commit REF (4 decimals: tol 5e-5).
  - Permutation: reads the 2,000 draws in results/16_permutation_draws.csv at REF and the observed b from the
    stage-2 check file results/14_main_test_check.md at b3a38a0 (written by src/23_check_main_test.py, which shares
    no code with src/20), and recomputes the two-sided p and the share below with pandas. This checks the arithmetic on
    the draws, not the draws themselves (the shuffle is not redone here).
Output: results/16_placebo_permutation_check.md (rule-15 header).
Usage:  uv run python src/25_check_placebo.py > results/16_placebo_permutation_check_stdout.txt
"""

import io
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf

ROOT = Path(__file__).resolve().parents[1]
REF = "ae938bd"
REF14C = "b3a38a0"
HEADER = ("# tool: Claude Code on the web (CLI 2.1.336); model: claude-opus-5-5 (configured and last served, per "
          f"get_session; effort high); script: src/25_check_placebo.py; reference: results/16 at commit {REF}")
lines = [HEADER]


def say(s=""):
    print(s)
    lines.append(s)


def show(commit, path):
    return subprocess.run(["git", "show", f"{commit}:{path}"], cwd=ROOT, capture_output=True, check=True).stdout.decode()


def main():
    print(HEADER + " (stdout)")
    md = show(REF, "results/16_placebo_permutation.md").splitlines()
    d0 = pd.read_csv(ROOT / "results" / "12_analysis_test_half.csv", skiprows=1)
    ok = True
    say("| check | src/25 (results/16 at " + REF + ") | this script | |difference| | equal |")
    say("|---|---|---|---|---|")
    for year in (2019, 2020):
        d = d0[(d0["main_B"] == 1) & (d0["period"] == "pre") & d0["speech_type"].isin(["prepared", "spontaneous"])]
        d = d[d.groupby("dep")["marker_count"].transform("sum") > 0].copy().reset_index(drop=True)
        d["post"] = d[f"placebo_post_{year}"]
        d["prep"] = (d["speech_type"] == "prepared").astype(int)
        d["pp"] = d["post"] * d["prep"]
        d["opp"] = (d["side"] == "opposition").astype(int)
        d["unk"] = (d["side"] == "unknown").astype(int)
        g = pd.factorize(d["dep"])[0]
        r = smf.glm("marker_count ~ C(dep) + post + prep + pp + opp + unk - 1", data=d, family=sm.families.Poisson(),
                    offset=np.log(d["n_tokens"])).fit(cov_type="cluster", cov_kwds={"groups": g})
        N, K = len(d), len(r.params)
        se = float(np.sqrt(r.cov_params().loc["pp", "pp"] * (N - K) / (N - 1)))
        b = float(r.params["pp"])
        start = md.index(f"## Placebo: fake launch date 30 Nov {year} (pre speeches only)")
        row = next(x for x in md[start:] if x.startswith("| post_x_prepared |")).split("|")
        say(f"(placebo {year}: N {N}, deputies {len(np.unique(g))}, converged {r.converged})")
        for name, ref, mine in ((f"placebo {year}: b of post x prepared", float(row[2]), b),
                                (f"placebo {year}: SE, G/(G-1)", float(row[3]), se)):
            diff = abs(ref - mine)
            ok &= diff < 5e-5
            say(f"| {name} | {ref:.4f} | {mine:.6f} | {diff:.1e} | {diff < 5e-5} |")

    dr = pd.read_csv(io.StringIO(show(REF, "results/16_permutation_draws.csv")), skiprows=1)
    used = dr["b_late_x_prepared"].dropna()
    c14 = show(REF14C, "results/14_main_test_check.md")
    b_obs = float(c14.split("late x prepared: b = ")[1].split(";")[0])
    p_mine = (1 + int((used.abs() >= abs(b_obs)).sum())) / (1 + len(used))
    below = float((used < b_obs).mean())
    pline = next(x for x in md if x.startswith("Observed b = "))
    p_ref = float(pline.split("= ")[-1].rstrip("."))
    below_ref = float(pline.split("share of permuted b below it ")[1].split(";")[0])
    say(f"(permutation: draws in the file {len(dr)}, used {len(used)}; observed b from results/14_main_test_check.md "
        f"at {REF14C}: {b_obs:.6f})")
    for name, ref, mine, tol in (("permutation two-sided p", p_ref, p_mine, 5e-5),
                                 ("share of permuted b below the observed", below_ref, below, 5e-4)):
        diff = abs(ref - mine)
        ok &= diff < tol
        say(f"| {name} | {ref} | {mine:.6f} | {diff:.1e} | {diff < tol} |")
    say()
    say(f"All equal within the printed precision: {ok}. Placebo: independent in code, not in library (statsmodels). "
        f"Permutation: arithmetic on the saved draws only.")
    (ROOT / "results" / "16_placebo_permutation_check.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
