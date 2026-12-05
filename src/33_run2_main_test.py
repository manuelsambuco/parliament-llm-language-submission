"""Run 2, stage 2: main test, late x prepared (plan.md Test; questions.md Q4).

Poisson, offset log(n_tokens): late, ramp, prepared, late x prepared, ramp x prepared, side; deputy fixed effects;
SE clustered by deputy (CRV1, G/(G-1)). Test half, main sample B. Also reported: without codebook row 2.7
(codebook.md point 3) and on option A (plan.md Data: sensitivity only; the result on B is the one that counts).
Output: results/33_run2_main_test.md, results/33_run2_main_test.csv
"""

import importlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
c = importlib.import_module("30_run2_common")
SCRIPT = "src/33_run2_main_test.py"
TERMS = ["late", "ramp", "prep", "late_x_prep", "ramp_x_prep", "side_opp", "side_unk"]


def run(out, label, sample, drop_rows=None):
    out(f"### {label}", "")
    d = c.add_terms(c.model_sample(c.load_analysis(), out, sample, drop_rows=drop_rows))
    cols = c.usable(d, TERMS, out)
    fit = c.fit_poisson(d, cols)
    sm = c.poisson_fe_statsmodels(d.markers, d[cols].to_numpy(), np.log(d.n_tokens), d.speaker_id)
    assert np.max(np.abs(fit["beta"] - sm["beta"])) < 1e-6
    assert np.max(np.abs(np.sqrt(np.diag(fit["V"])) - np.sqrt(np.diag(sm["V"])))) < 1e-6
    pl = d.groupby("speaker_id").apply(lambda g: {(p, t) for p, t in zip(g.period, g.speech_type)},
                                        include_groups=False)
    four = {("pre", "prepared"), ("pre", "spontaneous"), ("late", "prepared"), ("late", "spontaneous")}
    n_id = sum(1 for v in pl if four <= v)
    out("", f"N = {fit['N']} speeches, G = {fit['G']} deputies; deputies with both types in both pre and late: "
        f"{n_id}; converged: {fit['converged']}; statsmodels GLM with dummies gives the same coefficients and SEs "
        f"(difference < 1e-6).", "")
    rows = c.coef_table(fit, cols)
    out(*c.md_prop(rows))
    h = rows[cols.index("late_x_prep")]
    sm_se = np.sqrt(sm["V_sm_default"][cols.index("late_x_prep"), cols.index("late_x_prep")])
    out("", f"late x prepared: exp(b) − 1 = {h['pct']:+.1f}%, 95% CI {h['pct_lo']:+.1f}% to {h['pct_hi']:+.1f}%. "
        f"Against the 8% threshold: {c.verdict(h['pct_lo'], h['pct_hi'])}.",
        f"(Sensitivity: statsmodels default cluster SE {sm_se:.4f} vs main {h['se_log']:.4f}.)", "")
    for r in rows:
        r.update({"model": label, "N": fit["N"], "G": fit["G"], "deputies_identifying": n_id})
    return rows, h


def main():
    out = c.Report(SCRIPT)
    out("# Run 2, stage 2: main test (late × prepared)", "",
        "The test compares how much the marker rate rose in prepared versus spontaneous speeches of the same "
        "deputies. It measures language, not AI use; a gap is consistent with LLM-assisted drafting but also with "
        "any drift specific to prepared speech.", "")
    all_rows = []
    r, main_h = run(out, "Main: sample B, all prepared and spontaneous speeches", "B")
    all_rows += r
    r, h27 = run(out, "Sample B without codebook row 2.7 (ordini del giorno; codebook.md point 3)", "B",
                 drop_rows=({"2.7"}, "speeches labelled by codebook row 2.7 dropped (codebook.md point 3)"))
    all_rows += r
    r, hA = run(out, "Sensitivity: option A (literal main sample; plan.md Data)", "A")
    all_rows += r
    out("## Summary", "",
        "| model | late × prepared, exp(b) − 1 | 95% CI | reading against 8% (from the CI) |", "|---|---|---|---|")
    for lab, h in [("B (headline)", main_h), ("B without row 2.7", h27), ("A (sensitivity)", hA)]:
        out(f"| {lab} | {h['pct']:+.1f}% | {h['pct_lo']:+.1f}% to {h['pct_hi']:+.1f}% | "
            f"{c.verdict(h['pct_lo'], h['pct_hi'])} |")
    out("", "The result on B is the one that counts (plan.md Data). No causal claim: the design compares speech "
        "types within deputies over time; it does not observe how any speech was drafted.")
    pd.DataFrame(all_rows).to_csv(c.RESULTS / "33_run2_main_test.csv", index=False)
    with open(c.RESULTS / "33_run2_main_test.csv", "r+", encoding="utf-8") as f:
        body = f.read()
        f.seek(0)
        f.write(c.header(SCRIPT) + "\n" + body)
    out.write(c.RESULTS / "33_run2_main_test.md")


if __name__ == "__main__":
    main()
