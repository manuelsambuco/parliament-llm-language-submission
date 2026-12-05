"""Run 2, stage 5: robustness (plan.md Test).

(1) Majority versus opposition: speeches with side unknown dropped and counted; main model with every non-FE term
    interacted with opposition (run-2 choice, listed): late x prepared for majority, for opposition, difference.
(2) Main test without the "(to verify)" mappings of codebook.md: rows 2.4, 2.10, 2.11 and the Step 3 rows
    end-of-sitting interventions and commemoration (Manuel, 4 Dec 2026: the tables' marks).
Test half, main sample B. Output: results/36_run2_robustness.md
"""

import importlib
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
c = importlib.import_module("30_run2_common")
SCRIPT = "src/36_run2_robustness.py"
BASE = ["late", "ramp", "prep", "late_x_prep", "ramp_x_prep"]
FOUR = {("pre", "prepared"), ("pre", "spontaneous"), ("late", "prepared"), ("late", "spontaneous")}


def n_ident(d):
    return sum(1 for _, g in d.groupby("speaker_id") if {(p, t) for p, t in zip(g.period, g.speech_type)} >= FOUR)


def main():
    out = c.Report(SCRIPT)
    out("# Run 2, stage 5: robustness", "", "Marker vocabulary only; not a measure of AI use.", "")

    out("## 1. Majority versus opposition", "")
    full = c.add_terms(c.model_sample(c.load_analysis(), out, "B"))
    out(f"- Speeches with side unknown in the main model sample: {int((full.side == 'unknown').sum())} "
        f"(dropped below, counted here).")
    d = c.add_terms(c.model_sample(c.load_analysis(), out, "B", drop_unknown_side=True))
    out("", "| side | period | prepared | spontaneous | deputies |", "|---|---|---|---|---|")
    for s in ["majority", "opposition"]:
        for p in ["pre", "ramp", "late"]:
            x = d[(d.side == s) & (d.period == p)]
            out(f"| {s} | {p} | {(x.speech_type == 'prepared').sum()} | {(x.speech_type == 'spontaneous').sum()} | "
                f"{x.speaker_id.nunique()} |")
    sw = d.groupby("speaker_id").side.nunique()
    out("", f"- Deputies with speeches on both sides (switched between majority and opposition): {int((sw == 2).sum())} "
        f"of {len(sw)}.",
        f"- Deputies with both types in both pre and late within majority speeches: {n_ident(d[d.side == 'majority'])}; "
        f"within opposition speeches: {n_ident(d[d.side == 'opposition'])}.", "")
    terms = BASE + ["side_opp"] + [f"{t}_x_opp" for t in BASE]
    for t in BASE:
        d[f"{t}_x_opp"] = d[t] * d.side_opp
    cols = c.usable(d, terms, out)
    fit = c.fit_poisson(d, cols)
    out(f"Fully interacted Poisson: N = {fit['N']}, G = {fit['G']}; converged: {fit['converged']}.", "")
    out(*c.md_prop(c.coef_table(fit, cols)))
    k = len(cols)
    rows = []
    for lab, names in [("majority", ["late_x_prep"]), ("opposition", ["late_x_prep", "late_x_prep_x_opp"]),
                       ("opposition minus majority (ratio of proportional effects)", ["late_x_prep_x_opp"])]:
        if not all(n in cols for n in names):
            out(f"- {lab}: not identified (term missing).")
            continue
        w = np.zeros(k)
        for n in names:
            w[cols.index(n)] = 1
        b = float(w @ fit["beta"])
        se = float(np.sqrt(w @ fit["V"] @ w))
        r = c.coef_row(lab, b, se)
        rows.append(r)
    out("", "| late × prepared | exp(b) − 1 | 95% CI |", "|---|---|---|")
    for r in rows:
        out(f"| {r['term']} | {r['pct']:+.1f}% | {r['pct_lo']:+.1f}% to {r['pct_hi']:+.1f}% |")
    out("", "Reading: side is the speech's side on its sitting date, so deputies who switched side contribute to both "
        "groups; late-period majority speeches are the Meloni coalition only. No verdict against the threshold is "
        "drawn from this split.",
        f"Warning: the majority estimate rests on "
        f"{int(((d.side == 'majority') & (d.period == 'late') & (d.speech_type == 'spontaneous')).sum())} "
        f"spontaneous late speeches, and {n_ident(d[d.side == 'majority'])} deputies have both types in both pre "
        "and late among their majority speeches, so its late × prepared term is identified only by comparisons "
        "across deputies and sides, through the fixed effects. Its size (and that of the difference) is not a "
        "usable estimate; the opposition estimate is the only one of the two with within-deputy support.", "")

    out("## 2. Main test without the '(to verify)' mappings", "")
    d = c.add_terms(c.model_sample(
        c.load_analysis(), out, "B",
        drop_rows=(c.TO_VERIFY, "speeches labelled by a '(to verify)' mapping dropped (rows 2.4, 2.10, 2.11; Step 3 "
                                "end-of-sitting interventions and commemoration)")))
    cols = c.usable(d, BASE + ["side_opp", "side_unk"], out)
    fit = c.fit_poisson(d, cols)
    out("", f"N = {fit['N']}, G = {fit['G']}; deputies with both types in both pre and late: {n_ident(d)}; "
        f"converged: {fit['converged']}.", "")
    rows = c.coef_table(fit, cols)
    out(*c.md_prop(rows))
    h = rows[cols.index("late_x_prep")]
    out("", f"late x prepared without the '(to verify)' mappings: {h['pct']:+.1f}% (95% CI {h['pct_lo']:+.1f}% to "
        f"{h['pct_hi']:+.1f}%). Against 8%: {c.verdict(h['pct_lo'], h['pct_hi'])}.")
    out.write(c.RESULTS / "36_run2_robustness.md")


if __name__ == "__main__":
    main()
