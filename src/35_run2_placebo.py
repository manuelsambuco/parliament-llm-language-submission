"""Run 2, stage 4: placebos (plan.md Test; questions.md Q5).

(1) Fake launch dates 30 Nov 2019 and 30 Nov 2020, pre-period speeches only, main sample B: Poisson with post_fake,
    prepared, post_fake x prepared, side, deputy fixed effects (one post dummy; run-2 choice, listed).
(2) Permutation: the prepared label is shuffled within deputy across all the deputy's kept speeches (each deputy
    keeps its number of prepared speeches), the main model is refitted; 2,000 draws, seed 20595.
Output: results/35_run2_placebo.md, results/35_run2_permutation.csv (the 2,000 permuted coefficients)
"""

import importlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
c = importlib.import_module("30_run2_common")
SCRIPT = "src/35_run2_placebo.py"
R = 2000
MAIN = ["late", "ramp", "prep", "late_x_prep", "ramp_x_prep", "side_opp", "side_unk"]


def main():
    out = c.Report(SCRIPT)
    out("# Run 2, stage 4: placebos", "", "Marker vocabulary only; not a measure of AI use.", "")
    out("## Fake launch dates (pre-period data only)", "")
    summary = []
    for fake in ["2019-11-30", "2020-11-30"]:
        out(f"### Fake date {fake}", "")
        d = c.add_terms(c.model_sample(c.load_analysis(), out, "B", periods=["pre"]))
        d["post"] = (d.sitting_date >= fake).astype(float)
        d["post_x_prep"] = d.post * d.prep
        cols = c.usable(d, ["post", "prep", "post_x_prep", "side_opp", "side_unk"], out)
        fit = c.fit_poisson(d, cols)
        n_id = sum(1 for _, g in d.groupby("speaker_id")
                   if {(p, t) for p, t in zip(g.post, g.speech_type)} >=
                   {(0.0, "prepared"), (0.0, "spontaneous"), (1.0, "prepared"), (1.0, "spontaneous")})
        out("", f"Speeches before / after the fake date: {int((d.post == 0).sum())} / {int((d.post == 1).sum())}; "
            f"N = {fit['N']}, G = {fit['G']}; deputies with both types before and after: {n_id}; converged: "
            f"{fit['converged']}.", "")
        rows = c.coef_table(fit, cols)
        out(*c.md_prop(rows))
        h = rows[cols.index("post_x_prep")]
        summary.append((fake, h))
        out("", f"post x prepared at {fake}: {h['pct']:+.1f}% (95% CI {h['pct_lo']:+.1f}% to {h['pct_hi']:+.1f}%).", "")
    out("Note: the markers were selected on their rise from pre to late in the derivation half, not on any change "
        "inside pre, so these placebos test for gaps that appear without ChatGPT; the 2019 date sits close to the "
        "Conte I → Conte II switch (5 Sep 2019) and the 2020 window includes the switch to Draghi (13 Feb 2021).", "")

    out("## Permutation of the prepared label within deputy", "")
    d = c.add_terms(c.model_sample(c.load_analysis(), out, "B"))
    cols = c.usable(d, MAIN, out)
    j = cols.index("late_x_prep")
    off = np.log(d.n_tokens.to_numpy())
    obs = c.fit_poisson(d, cols)["beta"][j]
    rng = np.random.default_rng(c.SEED)
    gid = pd.factorize(d.speaker_id)[0]
    order = np.argsort(gid, kind="stable")
    bounds = np.flatnonzero(np.diff(gid[order])) + 1
    blocks = np.split(order, bounds)
    prep0 = d.prep.to_numpy()
    per = d[["late", "ramp", "side_opp", "side_unk"]].to_numpy()
    perm = np.empty(R)
    nconv = 0
    for r in range(R):
        p = prep0.copy()
        for b in blocks:
            p[b] = prep0[rng.permutation(b)]
        X = pd.DataFrame({"late": d.late.to_numpy(), "ramp": d.ramp.to_numpy(), "prep": p,
                          "late_x_prep": d.late.to_numpy() * p, "ramp_x_prep": d.ramp.to_numpy() * p,
                          "side_opp": d.side_opp.to_numpy(), "side_unk": d.side_unk.to_numpy()})[cols].to_numpy()
        f = c.poisson_fe(d.markers.to_numpy(), X, off, gid)
        nconv += f["converged"]
        perm[r] = f["beta"][j]
    p2 = (1 + np.sum(np.abs(perm) >= abs(obs))) / (1 + R)
    p1 = (1 + np.sum(perm >= obs)) / (1 + R)
    out("", f"Draws: {R}, seed {c.SEED}; refits converged: {nconv} of {R}.",
        f"Observed late x prepared (log scale): {obs:+.4f} (exp − 1 = {100 * (np.exp(obs) - 1):+.1f}%).",
        f"Permutation distribution: mean {perm.mean():+.4f}, SD {perm.std(ddof=1):.4f}, 2.5th-97.5th percentile "
        f"{np.quantile(perm, 0.025):+.4f} to {np.quantile(perm, 0.975):+.4f}.",
        f"Share of permuted values below the observed one: {np.mean(perm < obs):.3f}.",
        f"p two-sided = (1 + #|perm| >= |obs|) / (1 + R) = {p2:.4f}; p one-sided (perm >= obs) = {p1:.4f}.", "")
    out("Reading: the permutation keeps each deputy's numbers of prepared and spontaneous speeches but breaks the "
        "link between label and period; it does not rely on the clustered SE (plan.md Power). It tests a stronger "
        "null than 'no extra rise in prepared' (labels also differ in level), so it is a check, not the test.", "")
    out("## Summary", "", "| placebo | estimate | 95% CI / p |", "|---|---|---|")
    for fake, h in summary:
        out(f"| fake date {fake}, post × prepared | {h['pct']:+.1f}% | {h['pct_lo']:+.1f}% to {h['pct_hi']:+.1f}% |")
    out(f"| permutation of prepared within deputy, late × prepared | {100 * (np.exp(obs) - 1):+.1f}% | "
        f"p two-sided {p2:.3f} |")
    pd.DataFrame({"draw": np.arange(1, R + 1), "late_x_prep_log": perm}).to_csv(
        c.RESULTS / "35_run2_permutation.csv", index=False)
    body = (c.RESULTS / "35_run2_permutation.csv").read_text()
    (c.RESULTS / "35_run2_permutation.csv").write_text(c.header(SCRIPT) + "\n" + body)
    out.write(c.RESULTS / "35_run2_placebo.md")


if __name__ == "__main__":
    main()
