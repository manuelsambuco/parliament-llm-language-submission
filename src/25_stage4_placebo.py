"""Run 1, stage 4: placebo dates and permutation test of plan.md Test, test half, main sample B.

Placebo (plan.md): "the main test repeated with fake launch dates inside pre (30 Nov 2019, 30 Nov 2020), using only pre
data". Pre speeches only; fake post = sitting on or after 30 Nov 2019 (resp. 2020), from the column placebo_post_2019
(resp. 2020) of results/12; terms post, prepared, post x prepared, side, deputy FE (no ramp: it cannot be defined inside
pre). Poisson, offset log(n_tokens), SE clustered by deputy (CRV1, G/(G-1)), as the main test.

Permutation (plan.md): "a permutation test that shuffles the prepared label within deputy". The speech type (prepared /
spontaneous) is shuffled within each deputy across all that deputy's model speeches; the main model of stage 2 is refit;
2,000 draws, numpy default_rng(20595); statistic b of late x prepared; two-sided p = (1 + #|b_perm| >= |b_obs|) /
(1 + draws used); failed fits counted. It does not rely on the clustered SE.

Positions read from the CIs only (AGENTS.md rule 25).
Input:  results/12_analysis_test_half.csv (no text). Output: results/16_placebo_permutation.md (rule-15 header),
        results/16_permutation_draws.csv (the 2,000 permuted b, rule-15 header). Stdout: the same lines.
Usage:  uv run python src/25_stage4_placebo.py > results/16_placebo_permutation_stdout.txt
Independent recompute of the placebo models: src/25_check_placebo.py.
"""

import collections
import importlib
import math
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
L = importlib.import_module("20_run1_lib")

SCRIPT = "src/25_stage4_placebo.py"
OUT = L.RESULTS / "16_placebo_permutation.md"
OUT_DRAWS = L.RESULTS / "16_permutation_draws.csv"
DRAWS = 2000
T = "late_x_prepared"
PLACEBO_TERMS = ["post", "prepared", "post_x_prepared", "side_opposition", "side_unknown"]

CHOICES = [
    "Estimator and SE as src/20 (stages 1-3): statsmodels GLM Poisson with one dummy per deputy, no global intercept; "
    "CRV1 clustered by deputy, G/(G-1); 95% CI with z (main) and t(G-1) next to it.",
    "Placebo sample: main sample B restricted to pre speeches, then the model-sample filters (prepared or "
    "spontaneous; deputies with zero markers in all their kept pre speeches dropped, counted). Fake post from the "
    "sitting date (stage-0 columns placebo_post_2019 / 2020). No ramp term.",
    "Permutation: shuffle within deputy across all periods (the deputy's number of prepared speeches is kept, its "
    "timing is not); side and period stay with the speech; numpy default_rng(20595), one generator for all draws, "
    "deputies in sorted order; refits without SE (only b is used); a fit that fails or does not converge is counted "
    "and left out.",
    "p-value: (1 + #|b_perm| >= |b_obs|) / (1 + draws used); also the share of permuted b below b_obs.",
]


def placebo(say, rows, year):
    say()
    say(f"## Placebo: fake launch date 30 Nov {year} (pre speeches only)")
    flag = f"placebo_post_{year}"
    n0 = len(rows)
    pre = [r for r in rows if r["period"] == "pre"]
    say(f"[placebo {year}] filter period = pre: {n0} -> {len(pre)} speeches; deputies "
        f"{len({r['dep'] for r in rows})} -> {len({r['dep'] for r in pre})}")
    m = L.model_sample(pre, say, f"placebo {year}")
    say()
    say("| fake period | prepared: speeches / deputies | spontaneous: speeches / deputies |")
    say("|---|---|---|")
    for v, lab in ((0, f"before 30 Nov {year}"), (1, f"30 Nov {year} - 29 Nov 2022")):
        cells = []
        for t in L.TYPES:
            sel = [r for r in m if r[flag] == v and r["speech_type"] == t]
            cells.append(f"{len(sel)} / {len({r['dep'] for r in sel})}")
        say(f"| {lab} | {cells[0]} | {cells[1]} |")
    full = 0
    cells = collections.defaultdict(set)
    for r in m:
        cells[r["dep"]].add((r[flag], r["speech_type"]))
    full = sum(1 for v in cells.values() if len(v) == 4)
    say(f"Deputies with both types both before and after the fake date: {full} of {len(cells)}")

    def x(r):
        post, prep = r[flag] == 1, r["speech_type"] == "prepared"
        return [post, prep, post and prep] + L.side_terms(r)

    res = L.fit(m, PLACEBO_TERMS, x, "poisson")
    say()
    L.describe_fit(say, res, "Model")
    say(L.POISSON_HEAD[0])
    say(L.POISSON_HEAD[1])
    for t in res["terms"]:
        say(L.poisson_row(res, t))
    b, se, lo, hi, p = L.coef(res, "post_x_prepared")
    _, _, lot, hit, _ = L.coef(res, "post_x_prepared", t_df=res["G"] - 1)
    th = math.log(1 + L.THRESHOLD)
    say()
    say(f"post x prepared (placebo {year}): exp(b) - 1 = {L.pct(b)}; 95% CI (z) {L.pct(lo)} to {L.pct(hi)}, p = {p:.4f}; "
        f"95% CI (t({res['G'] - 1})) {L.pct(lot)} to {L.pct(hit)}.")
    say(f"Position: CI (z) includes 0: {lo <= 0 <= hi}; includes 8%: {lo <= th <= hi}.")
    return b, se, lo, hi


def permutation(say, rows):
    say()
    say(f"## Permutation of the prepared label within deputy ({DRAWS} draws, seed {L.SEED})")
    rows = L.restrict(rows, say, "B")
    rows = L.model_sample(rows, say)
    res = L.fit(rows, L.MAIN_TERMS, L.main_x, "poisson")
    b_obs, se, lo, hi, p = L.coef(res, T)
    say(f"Observed (stage-2 model refit here): b = {b_obs:.6f}, exp(b) - 1 = {L.pct(b_obs)}, clustered p = {p:.4f}")
    idx = collections.defaultdict(list)
    for i, r in enumerate(rows):
        idx[r["dep"]].append(i)
    deps = sorted(idx)
    types = [r["speech_type"] for r in rows]
    n_mixed = sum(1 for d in deps if len({types[i] for i in idx[d]}) == 2)
    say(f"Deputies: {len(deps)}; with both types (the only ones a within-deputy shuffle changes): {n_mixed}")
    # sanity: the identity permutation reproduces b_obs through the same code path
    same = [dict(r, speech_type=types[i]) for i, r in enumerate(rows)]
    b_id = L.fit(same, L.MAIN_TERMS, L.main_x, with_se=False, check_sm=False)["b"][L.MAIN_TERMS.index(T)]
    say(f"Identity permutation through the draw code: b = {b_id:.6f}; equal to observed within 1e-9: "
        f"{abs(b_id - b_obs) < 1e-9}")
    rng = np.random.default_rng(L.SEED)
    draws, fails = [], 0
    for _ in range(DRAWS):
        new = list(types)
        for d in deps:
            ii = idx[d]
            perm = rng.permutation(len(ii))
            for a, j in zip(ii, perm):
                new[a] = types[ii[j]]
        sh = [dict(r, speech_type=new[i]) for i, r in enumerate(rows)]
        try:
            f = L.fit(sh, L.MAIN_TERMS, L.main_x, with_se=False, check_sm=False)
            if not f["converged"]:
                fails += 1
                draws.append(None)
                continue
            draws.append(float(f["b"][f["terms"].index(T)]))
        except (AssertionError, np.linalg.LinAlgError):
            fails += 1
            draws.append(None)
    d = np.array([x for x in draws if x is not None])
    p2 = (1 + np.sum(np.abs(d) >= abs(b_obs))) / (1 + len(d))
    say(f"Draws: {DRAWS}; failed fits: {fails}; used: {len(d)}.")
    say(f"Permuted b of late x prepared: mean {d.mean():.4f}, SD {d.std(ddof=1):.4f}, 2.5% {np.percentile(d, 2.5):.4f}, "
        f"97.5% {np.percentile(d, 97.5):.4f}.")
    say(f"Observed b = {b_obs:.4f}: share of permuted b below it {np.mean(d < b_obs):.3f}; two-sided permutation p = "
        f"(1 + #|b_perm| >= |b_obs|) / (1 + draws used) = {p2:.4f}.")
    say(f"For comparison: SD of the permuted b {d.std(ddof=1):.4f} vs clustered SE of the observed b {se:.4f}.")
    say("The 2.5%-97.5% range is the spread of b under the shuffle, not a confidence interval of the estimate.")
    lines = [L.header(SCRIPT), "draw,b_late_x_prepared"] + \
            [f"{k + 1},{'' if x is None else f'{x:.8f}'}" for k, x in enumerate(draws)]
    OUT_DRAWS.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return d, b_obs, p2, n_mixed, deps


def main():
    say = L.Out(SCRIPT)
    say("Run 1, stage 4: placebo dates and permutation test (plan.md Test), test half, main sample B. We measure "
        "language, not AI use.")
    rows = L.read_analysis()
    say(f"Read {L.ANALYSIS.relative_to(L.ROOT)}: {len(rows)} rows")
    rB = L.restrict(rows, say, "B")
    out = {y: placebo(say, rB, y) for y in (2019, 2020)}
    d, b_obs, p2, n_mixed, deps = permutation(say, rows)

    say()
    say("## Summary")
    say("| test | statistic | estimate | 95% CI (z) or permutation p |")
    say("|---|---|---|---|")
    for y, (b, se, lo, hi) in out.items():
        say(f"| placebo 30 Nov {y} | post x prepared | {L.pct(b)} | {L.pct(lo)} to {L.pct(hi)} |")
    say(f"| permutation within deputy | late x prepared | {L.pct(b_obs)} | p = {p2:.4f} ({len(d)} draws) |")
    say()
    say("## Limits")
    xix = [x for x in (L.RESULTS / "12_analysis_test_half.md").read_text(encoding="utf-8").splitlines()
           if "XIX pre speeches (13 Oct - 29 Nov 2022) of B deputies" in x]
    assert len(xix) == 1
    n_xix_prep = int(re.search(r"; prepared (\d+),", xix[0]).group(1))
    say("- Placebo: the fake 'post' windows are long (3 years for 2019, 2 years for 2020) and include the XVIII-XIX "
        f"transition of 2022 (the {n_xix_prep} prepared XIX pre speeches of B, results/12_analysis_test_half.md); a "
        "placebo gap can reflect any change inside pre, not only a false positive of the design.")
    say(f"- Permutation: the shuffle keeps each deputy's number of prepared speeches but breaks its link with time; "
        f"only the {n_mixed} of {len(deps)} deputies with both types contribute variation to the permutation "
        f"distribution.")
    say()
    say("Choices plan.md does not cover (listed for Manuel)")
    for c in CHOICES:
        say(f"- {c}")
    say.write(OUT)
    print(f"Wrote {OUT_DRAWS.relative_to(L.ROOT)}")


if __name__ == "__main__":
    main()
