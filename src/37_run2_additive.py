"""Run 2, stage 6: additive linear model and comparison with results/prediction.md (plan.md Test).

OLS of markers per 1,000 tokens (speech level, unweighted; run-2 choice, listed) with deputy fixed effects and side;
SE clustered by deputy (CRV1, G/(G-1)). Descriptive model (ramp, late) and main test (late, ramp, prepared, the two
interactions). 95% CIs; 90% CIs only for the comparison with the 90% predictive intervals of results/prediction.md.
Test half, main sample B (option A shown next to it, because the prediction predates the amendment to B).
Output: results/37_run2_additive.md
"""

import importlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
c = importlib.import_module("30_run2_common")
SCRIPT = "src/37_run2_additive.py"
DESC = ["ramp", "late", "side_opp", "side_unk"]
MAIN = ["late", "ramp", "prep", "late_x_prep", "ramp_x_prep", "side_opp", "side_unk"]


def inside(v, lo, hi):
    return "inside" if lo <= v <= hi else "outside"


def main():
    out = c.Report(SCRIPT)
    out("# Run 2, stage 6: additive model (markers per 1,000 tokens) and comparison with the prediction", "",
        "Reported only to compare with results/prediction.md (plan.md Test); the Poisson results of stages 1-2 are "
        "the ones that count. Marker vocabulary only; not a measure of AI use.", "")
    res = {}
    for sample in ["B", "A"]:
        out(f"## Sample {sample}", "")
        d = c.add_terms(c.model_sample(c.load_analysis(), out, sample))
        for name, terms in [("descriptive", DESC), ("main", MAIN)]:
            cols = c.usable(d, terms, out)
            fit = c.fit_ols(d, cols)
            r95 = c.coef_table(fit, cols, prop=False)
            r90 = c.coef_table(fit, cols, prop=False, z=c.Z90)
            out("", f"### {name} model, sample {sample}: N = {fit['N']}, G = {fit['G']}", "")
            out(*c.md_add(r95))
            res[(sample, name)] = {r["term"]: (r, r9) for r, r9 in zip(r95, r90)}
        rate = d.rate
        pre = d[d.period == "pre"]
        resid_sd = (rate - d.groupby("speaker_id").rate.transform("mean")).std(ddof=1)
        res[(sample, "stats")] = {
            "pre_rate_mean": pre.rate.mean(), "pre_rate_pooled": 1000 * pre.markers.sum() / pre.n_tokens.sum(),
            "resid_sd": resid_sd, "deputies": d.speaker_id.nunique(),
            "late_spont": int(((d.period == "late") & (d.speech_type == "spontaneous")).sum()),
            "late_spont_dep": d[(d.period == "late") & (d.speech_type == "spontaneous")].speaker_id.nunique(),
            "share_spont": (d.speech_type == "spontaneous").mean()}
        out("")

    B = res[("B", "main")]["late_x_prep"]
    out("## Headline additive numbers (sample B)", "",
        f"- Descriptive, late: {res[('B', 'descriptive')]['late'][0]['coef']:+.3f} markers per 1,000 tokens "
        f"(95% CI {res[('B', 'descriptive')]['late'][0]['ci_lo']:+.3f} to {res[('B', 'descriptive')]['late'][0]['ci_hi']:+.3f}).",
        f"- Main test, late × prepared: {B[0]['coef']:+.3f} per 1,000 (95% CI {B[0]['ci_lo']:+.3f} to "
        f"{B[0]['ci_hi']:+.3f}; SE {B[0]['se']:.3f}).", "")

    # ---------------------------------------------------------------- prediction comparison
    a = pd.read_csv(c.ANALYSIS_FILE, usecols=["sitting_id", "half", "speaker_id"])
    sit = pd.read_csv(c.DERIVED / "sittings.csv", dtype=str)
    sit = sit[sit.sampled == "True"]
    per = np.where(sit.sitting_date_list < "2022-11-30", "pre",
                   np.where(sit.sitting_date_list <= "2024-12-31", "ramp", "late"))
    n_sit = pd.Series(per).value_counts()
    sp_per_sit = len(a) / len(sit)
    sB, sA = res[("B", "stats")], res[("A", "stats")]
    out("## Comparison with results/prediction.md (90% predictive intervals)", "",
        "The prediction was written on 17 Nov 2026, before the switch to Poisson and before the amendment of the "
        "main sample to B; it describes the literal main sample (A). Both are shown; inside/outside is judged on "
        "B, the sample that counts, and on A in brackets. Working assumptions of the prediction have a plausible "
        "range, not a 90% interval; they are scored against that range and marked as assumptions.", "",
        "| item | prediction | observed B (A) | B inside? (A) | source |", "|---|---|---|---|---|")

    def row(item, pred, vB, vA, lo, hi, fmt, src):
        out(f"| {item} | {pred} | {fmt.format(vB)} ({fmt.format(vA)}) | {inside(vB, lo, hi)} ({inside(vA, lo, hi)}) "
            f"| {src} |")

    for key, item, pred, lo, hi in [
        (("descriptive", "late"), "1. descriptive, late (per 1,000)", "+1.5 (90%: +0.4 to +3.5)", 0.4, 3.5),
        (("main", "late_x_prep"), "2. main test, late × prepared (per 1,000)", "+0.4 (90%: −0.7 to +1.6)", -0.7, 1.6)]:
        vB, vA = res[("B", key[0])][key[1]][0]["coef"], res[("A", key[0])][key[1]][0]["coef"]
        row(item, pred, vB, vA, lo, hi, "{:+.3f}", "this file, OLS FE")
    for key, item, pred, lo, hi in [
        (("descriptive", "late"), "1. 90% CI of late excludes 0", "probability about 90%", None, None),
        (("main", "late_x_prep"), "2. outcome class (90% CI)", "≤0: 25%; positive, CI incl. 0: 50%; positive, CI excl. 0: 25%", None, None)]:
        r9B, r9A = res[("B", key[0])][key[1]][1], res[("A", key[0])][key[1]][1]
        def cls(r):
            if r["coef"] <= 0:
                return "estimate ≤ 0"
            return "positive, 90% CI includes 0" if r["ci_lo"] <= 0 else "positive, 90% CI excludes 0"
        txt = lambda r: f"{r['coef']:+.3f}, 90% CI {r['ci_lo']:+.3f} to {r['ci_hi']:+.3f}: {cls(r)}"
        out(f"| {item} | {pred} | {txt(r9B)} ({txt(r9A)}) | probability statement, not scorable as inside/outside "
            f"| this file |")
    vB, vA = res[("B", "main")]["late_x_prep"][0]["se"], res[("A", "main")]["late_x_prep"][0]["se"]
    row("2. SE of late × prepared (per 1,000)", "about 0.5–0.7", vB, vA, 0.5, 0.7, "{:.3f}", "this file")
    rB = res[("B", "descriptive")]["ramp"][0]["coef"]
    rA = res[("A", "descriptive")]["ramp"][0]["coef"]
    out(f"| 1. descriptive, ramp (per 1,000) | about +0.7 (point only) | {rB:+.3f} ({rA:+.3f}) | no interval: not "
        "scorable | this file |")
    pct_B = 100 * res[("B", "descriptive")]["late"][0]["coef"] / sB["pre_rate_mean"]
    pct_A = 100 * res[("A", "descriptive")]["late"][0]["coef"] / sA["pre_rate_mean"]
    out(f"| 1. late rise relative to the pre rate | about +25% (point only) | {pct_B:+.1f}% ({pct_A:+.1f}%) | no "
        "interval: not scorable | this file (additive late / mean pre speech rate) |")
    row("5. spontaneous late speeches, test half, main sample", "about 150 (90%: 60–300)", sB["late_spont"],
        sA["late_spont"], 60, 300, "{:d}", "results/31_run2_data.md")
    row("5. deputies with spontaneous late speeches", "about 50–80 (range)", sB["late_spont_dep"],
        sA["late_spont_dep"], 50, 80, "{:d}", "this file")
    out("| 5. spontaneous late speeches without the 'to verify' mappings | about 40 (90%: 15–90) | not scored: the "
        "prediction meant dropping the amendment speeches (row 2.6, then 'to verify'); the run-2 check drops only "
        "prepared mappings (Manuel, 4 Dec 2026), so spontaneous counts do not change | not scorable | "
        "results/36_run2_robustness.md |")
    row("assumption: pre marker rate (mean of speech rates, per 1,000)", "about 6 (plausible 3–12)",
        sB["pre_rate_mean"], sA["pre_rate_mean"], 3, 12, "{:.2f}", "this file")
    row("assumption: deputies in the main sample, per half", "about 75–100", sB["deputies"], sA["deputies"], 75, 100,
        "{:d}", "results/31_run2_data.md")
    row("assumption: share of kept speeches labelled spontaneous", "about 25–30%", 100 * sB["share_spont"],
        100 * sA["share_spont"], 25, 30, "{:.1f}%", "this file (model sample)")
    row("assumption: speech-level SD of the rate after deputy FE (per 1,000)", "about 4–5", sB["resid_sd"],
        sA["resid_sd"], 4, 5, "{:.2f}", "this file (rate minus deputy mean)")
    out(f"| assumption: sampled sittings pre / ramp / late | about 155 / 85 / 70 | {n_sit.get('pre', 0)} / "
        f"{n_sit.get('ramp', 0)} / {n_sit.get('late', 0)} (all sampled sittings, by list-page date) | "
        f"{'/'.join(inside(n_sit.get(p, 0), lo, hi) for p, lo, hi in [('pre', 140, 170), ('ramp', 75, 95), ('late', 60, 80)])}"
        " against ±10% of the guess (run-2 band; the prediction gives no range) | data/derived/sittings.csv |")
    out(f"| assumption: deputy speeches ≥ 150 tokens per sampled sitting | about 30 (plausible 15–50) | "
        f"{sp_per_sit:.1f} (both halves, all types) | {inside(sp_per_sit, 15, 50)} | data/derived/sittings.csv, "
        f"analysis file |")
    out("| 4. permutation p | about 0.15–0.5 | see results/35_run2_placebo.md | scored in the summary | "
        "results/35_run2_placebo.md |")
    out("| 4. fake-date placebos, CIs include 0 | probability about 75% that neither is significant at 10% | "
        "see results/35_run2_placebo.md (95% CIs, Poisson) | not scored here: different scale and level | "
        "results/35_run2_placebo.md |")
    out("", "Items of the prediction not listed (event-study shapes, reasons, ways the result could mislead) are "
        "qualitative and are not scored.")
    out.write(c.RESULTS / "37_run2_additive.md")


if __name__ == "__main__":
    main()
