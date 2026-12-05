"""Run 1, stage 6: additive linear model and comparison with results/prediction.md, test half, main sample B.

plan.md Test, last bullet: prediction.md was written before the switch to Poisson, in markers per 1,000 tokens, so the
descriptive rise and the main test are also reported with the additive linear model, only to compare them with the
prediction. prediction.md is quoted, never edited. The additive late x prepared coefficient is the input of stage 7
(plan.md misclassification correction, point (i)).

1. Additive main test: OLS of 1,000 x marker_count / n_tokens, one row per speech, unweighted, deputy FE, the stage-2
   terms, CRV1 G/(G-1); 95% and 90% CI (z), t(G-1); residual SD after FE.
2. Additive descriptive model refit and checked against results/13_descriptive.md at commit REF13 (rule 22).
3. Comparison table: every number of prediction.md scored, or listed as not scorable with the reason.

Input:  results/12_analysis_test_half.csv; results/12b (REF12B), results/13 (REF13), results/16 (REF16), results/17 (REF17),
        results/03_parse_counts.csv, results/03_build_report.md, results/03_build_stdout.txt (REF03), all via git show.
Output: results/18_additive_prediction.md (rule-15 header). Stdout: the same lines.
No randomness. Usage: uv run python src/27_stage6_additive.py > results/18_additive_prediction_stdout.txt
Independent recompute: src/27_check_additive.py.
"""

import ast
import collections
import csv
import importlib
import io
import math
import subprocess
import sys
from pathlib import Path

from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
L = importlib.import_module("20_run1_lib")

SCRIPT = "src/27_stage6_additive.py"
OUT = L.RESULTS / "18_additive_prediction.md"
T = "late_x_prepared"
REF13, REF16, REF17, REF03, REF12B = "136c964", "ae938bd", "87c577c", "1a19c4f", "188df5d"
Z90 = stats.norm.ppf(0.95)
N_SAMPLED = 310       # results/03_build_report.md: 310 sittings sampled (10 per quarter); checked below

CHOICES = [
    "OLS unweighted, one row per speech, deputy FE, same terms and clustered SE as the Poisson models (as stage 1); "
    "90% CIs shown because prediction.md gives 90% predictive intervals.",
    "Which prediction numbers are scored and the reasons for those not scored: table below. Sample-size rows scored "
    "on A, B as a note (Manuel, 4 Dec 2026: prediction.md's main sample was 'spoke in pre and in late', i.e. A); the "
    "first version scored them on B (mistakes.md).",
    "Placebos scored with 90% CIs (z = 1.645) from b and SE of results/16 (Poisson); no additive placebo models.",
    "Pre rate: the pooled rate (markers / tokens over the pre speeches of the B model sample) is the main version, "
    "declared in the plan before scoring (both values had already been seen in results/13); the mean of speech rates "
    "is secondary.",
    "Speeches per sampled sitting = deputy speeches of >= 150 tokens (all halves, all types) / 310 sampled sittings "
    "(the one not downloaded counted as sampled); per parsed sitting (309) shown next to it.",
    "Residual SD = sqrt(sum of squared OLS residuals / (N - K)) of the additive main model; additive MDE = 2.8 x SE.",
    "src/20 fit now also returns resid_sd (an added key; no earlier output changes).",
]


def show(commit, path):
    return subprocess.run(["git", "show", f"{commit}:{path}"], cwd=L.ROOT, capture_output=True,
                          check=True).stdout.decode()


def row_of(lines, start, prefix):
    i = next(j for j, x in enumerate(lines) if x.startswith(start))
    return next(x for x in lines[i:] if x.startswith(prefix)).split("|")


def ci90(b, se):
    return b - Z90 * se, b + Z90 * se


def inside(v, lo, hi):
    return "inside" if lo <= v <= hi else "outside"


def main():
    say = L.Out(SCRIPT)
    say("Run 1, stage 6: additive linear model and comparison with results/prediction.md (plan.md Test, last bullet). "
        "Test half, main sample B. We measure language, not AI use.")
    rows = L.read_analysis()
    say(f"Read {L.ANALYSIS.relative_to(L.ROOT)}: {len(rows)} rows")
    rB = L.model_sample(L.restrict(rows, say, "B"), say, "B model sample")
    rA = L.model_sample(L.restrict(rows, say, "A"), say, "A model sample (sample-size rows only)")

    # ---- 1. additive main test ----
    say()
    say("## 1. Additive main test (rate per 1,000 tokens), main sample B")
    res = L.fit(rB, L.MAIN_TERMS, L.main_x, "ols")
    L.describe_fit(say, res, "Model")
    say(L.OLS_HEAD[0])
    say(L.OLS_HEAD[1])
    for t in res["terms"]:
        say(L.ols_row(res, t))
    b, se, lo, hi, p = L.coef(res, T)
    _, _, lot, hit, _ = L.coef(res, T, t_df=res["G"] - 1)
    lo90, hi90 = ci90(b, se)
    say(f"late x prepared (additive): b = {b:.3f} per 1,000 tokens, SE {se:.3f}; 95% CI (z) {lo:.3f} to {hi:.3f}; "
        f"90% CI (z) {lo90:.3f} to {hi90:.3f}; 95% CI (t({res['G'] - 1})) {lot:.3f} to {hit:.3f}; p = {p:.4f}.")
    say(f"Position (CI only): 95% CI includes 0: {lo <= 0 <= hi}; 90% CI includes 0: {lo90 <= 0 <= hi90}. No "
        f"comparison with the 8% threshold, which is proportional (plan.md).")
    say(f"Residual SD after deputy FE (speech level): {res['resid_sd']:.3f} per 1,000 tokens; additive MDE = 2.8 x SE "
        f"= {2.8 * se:.3f} per 1,000 tokens.")

    # ---- 2. additive descriptive ----
    say()
    say(f"## 2. Additive descriptive model (stage 1), reproducibility check (run) against results/13 at {REF13}")
    TERMS = ["late", "ramp", "side_opposition", "side_unknown"]
    resd = L.fit(rB, TERMS, lambda r: [r["period"] == "late", r["period"] == "ramp"] + L.side_terms(r), "ols")
    r13 = show(REF13, "results/13_descriptive.md").splitlines()
    eq = True
    dv = {}
    for t in ("late", "ramp"):
        bb, ss, *_ = L.coef(resd, t)
        rr = row_of(r13, "## Additive linear version", f"| {t} |")
        same = f"{bb:.3f}" == rr[2].strip() and f"{ss:.3f}" == rr[3].strip()
        eq &= same
        dv[t] = (bb, ss)
        say(f"{t}: b = {bb:.3f}, SE {ss:.3f}; results/13: b = {rr[2].strip()}, SE {rr[3].strip()}; equal at 3 decimals: "
            f"{same}")
    assert eq
    pois_late = row_of(r13, "## Poisson (the descriptive number)", "| late |")

    # ---- counts for the table ----
    def share_spont(rs):
        return sum(r["speech_type"] == "spontaneous" for r in rs) / len(rs)

    def late_spont(rs):
        s = [r for r in rs if r["period"] == "late" and r["speech_type"] == "spontaneous"]
        return len(s), len({r["dep"] for r in s})

    pre = [r for r in rB if r["period"] == "pre"]
    pooled = 1000 * sum(r["marker_count"] for r in pre) / sum(r["n_tokens"] for r in pre)
    mean_rate = sum(1000 * r["marker_count"] / r["n_tokens"] for r in pre) / len(pre)
    raw = row_of(r13, "Marker rate per 1,000 tokens, raw", "| pre | both |")
    assert f"{pooled:.2f}" == raw[7].strip() and f"{mean_rate:.2f}" == raw[8].strip()

    pc = list(csv.DictReader(io.StringIO(show(REF03, "results/03_parse_counts.csv").split("\n", 1)[1])))
    by_per = collections.Counter(L.b7.period_of(r["date_in_report"]) for r in pc)
    rep = show(REF03, "results/03_build_report.md")
    assert "`18-0474` (24 Mar 2021, 2021Q1) failed again" in rep and "so 310 sittings were sampled" in rep
    assert all(r["sitting_id"] != "18-0474" for r in pc) and len(pc) == 309
    by_per["pre"] += 1          # 18-0474, 24 Mar 2021: sampled, not downloaded
    assert sum(by_per.values()) == N_SAMPLED
    sp_line = next(x for x in show(REF03, "results/03_build_stdout.txt").splitlines() if "speeches by period:" in x)
    sp = ast.literal_eval(sp_line.split("speeches by period:")[1].strip())
    per_sitting, per_parsed = sum(sp.values()) / N_SAMPLED, sum(sp.values()) / len(pc)

    r16 = show(REF16, "results/16_placebo_permutation.md").splitlines()
    plac = {}
    for y in (2019, 2020):
        rr = row_of(r16, f"## Placebo: fake launch date 30 Nov {y}", "| post_x_prepared |")
        plac[y] = (float(rr[2]), float(rr[3]))
    p_perm = float(next(x for x in r16 if x.startswith("Observed b = ")).split("= ")[-1].rstrip("."))
    r17 = show(REF17, "results/17_robustness.md").splitlines()
    tv_late_sp = int(row_of(r17, "## Counts", "| to_verify dropped, late, spontaneous |")[2])
    nsB, ndB = late_spont(rB)
    nsA, ndA = late_spont(rA)
    tvB = [r for r in rB if not r["to_verify"]]
    ns_tv, nd_tv = late_spont(tvB)
    assert nsB - ns_tv == tv_late_sp

    # ---- 3. table ----
    say()
    say("## 3. Comparison with results/prediction.md")
    say("- prediction.md gives 90% predictive intervals for the number the study would report; scoring the reported "
        "number against them is what they were made for. This is not a verdict on the falsifier: the reading of the "
        "main test stays the CI-based one of stage 2 (results/14_main_test.md; AGENTS.md rule 25).")
    say("- The predictive intervals were built for the literal main sample (A, as plan.md read on 17 Nov 2026). The "
        "estimates are on B (57 deputies), the main sample; the sample-size rows are scored on A, with B as a note.")
    say("- Additive estimates are from part 1 of this file unless another file is named. Files of earlier phases are "
        "read at the commit shown.")
    say()
    say("| prediction.md item | predicted (90% interval) | observed (B; A where shown) | source | verdict |")
    say("|---|---|---|---|---|")
    W = []
    ON_A = ("(on A: prediction.md's main sample was 'spoke in pre and in late', i.e. A; B as a note; "
            "Manuel, 4 Dec 2026)")

    def add(item, pred, obs, src, verdict):
        W.append(verdict)
        say(f"| {item} | {pred} | {obs} | {src} | {verdict} |")

    s13 = f"results/13_descriptive.md at {REF13} (src/22)"
    s03 = f"results/03_parse_counts.csv, 03_build_report.md, 03_build_stdout.txt at {REF03} (src/07)"
    add("Assumption: pre-period marker rate", "about 6 per 1,000 (3-12)",
        f"pooled {pooled:.2f} (main); mean of speech rates {mean_rate:.2f} (secondary; also outside 3-12: "
        f"{not 3 <= mean_rate <= 12}, so the choice of the main version does not change the verdict)",
        s13 + " and this script",
        inside(pooled, 3, 12))
    add("Assumption: deputy speeches per sampled sitting", "about 30 (15-50)",
        f"{per_sitting:.1f} per sampled sitting ({per_parsed:.1f} per parsed sitting)", s03, inside(per_sitting, 15, 50))
    for per, pv in (("pre", 155), ("ramp", 85), ("late", 70)):
        add(f"Assumption: sampled sittings, {per}", f"about {pv} (point guess, no interval)", f"{by_per[per]}", s03,
            "not scorable: point guess without an interval (observed reported)")
    add("Assumption: deputies in the main sample per half", "about 75-100",
        f"A {len({r['dep'] for r in rA})}; note: B {len({r['dep'] for r in rB})}",
        "results/12_analysis_test_half.csv (src/21)", f"{inside(len({r['dep'] for r in rA}), 75, 100)} " + ON_A)
    r12b = show(REF12B, "results/12b_main_sample_options.md").splitlines()
    both = {}
    for o in ("A", "B"):
        both[o] = sum(int(row_of(r12b, f"## {h} half", f"| {o} | ")[2]) for h in ("test", "derivation"))
    assert both["A"] - len({r["dep"] for r in rA}) > 0 and both["B"] - len({r["dep"] for r in rB}) > 0
    add("Assumption: deputies in the main sample, both halves", "about 150-200",
        f"A {both['A']} (test + derivation half); note: B {both['B']}", f"results/12b_main_sample_options.md at "
        f"{REF12B} (src/21b)", f"{inside(both['A'], 150, 200)} " + ON_A)
    add("Assumption: share of kept speeches labelled spontaneous", "about 25-30%",
        f"A {100 * share_spont(rA):.1f}%; note: B {100 * share_spont(rB):.1f}%",
        "results/12_analysis_test_half.csv (src/21)", f"{inside(100 * share_spont(rA), 25, 30)} " + ON_A)
    add("Assumption: speech-level SD of the rate after deputy FE", "about 4-5 per 1,000",
        f"{res['resid_sd']:.2f}; relative to the pre rate: {res['resid_sd'] / pooled:.3f} (predicted 4.5 / 6 = "
        f"{4.5 / 6:.3f})", "this file, part 1", inside(res["resid_sd"], 4, 5) + " (one cause, see the note below)")
    lo9, hi9 = ci90(*dv["late"])
    add("1. Descriptive rise, late (additive)", "+1.5 per 1,000 (+0.4 to +3.5)",
        f"{dv['late'][0]:+.3f} (90% CI {lo9:.3f} to {hi9:.3f})", s13, inside(dv["late"][0], 0.4, 3.5))
    lo9, hi9 = ci90(*dv["ramp"])
    add("1. Ramp coefficient (additive)", "about +0.7 (no interval)",
        f"{dv['ramp'][0]:+.3f} (90% CI {lo9:.3f} to {hi9:.3f})", s13,
        "not scorable: point guess without an interval (observed reported)")
    add("1. Rise in % of the pre rate", "about +25% (no interval)",
        f"Poisson late {pois_late[4].strip()} (95% CI {pois_late[5].strip()})", s13,
        "not scorable: point guess without an interval (observed reported)")
    lo9, hi9 = ci90(*dv["late"])
    add("1. Probability about 90% that late is positive with 90% CI excluding 0", "a probability",
        f"realised: positive, 90% CI {lo9:.3f} to {hi9:.3f} excludes 0: {lo9 > 0}", s13,
        "not scorable: a probability is not scored on one outcome (outcome reported)")
    add("2. Main test, late x prepared (additive)", "+0.4 per 1,000 (-0.7 to +1.6)",
        f"{b:+.3f} (90% CI {lo90:.3f} to {hi90:.3f})", "this file, part 1", inside(b, -0.7, 1.6))
    add("2. SE of late x prepared (additive)", "about 0.5-0.7", f"{se:.3f}; relative to the pre rate: "
        f"{se / pooled:.3f} (predicted 0.6 / 6 = {0.6 / 6:.3f})", "this file, part 1",
        inside(se, 0.5, 0.7) + " (one cause, see the note below)")
    cat = ("estimate <= 0" if b <= 0 else "positive, 90% CI includes 0" if lo90 <= 0 else
           "positive, 90% CI excludes 0")
    add("2. Outcome table (<= 0: 25%; positive, 90% CI includes 0: 50%; positive, 90% CI excludes 0: 25%)",
        "probabilities", f"realised category: {cat} (90% CI {lo90:.3f} to {hi90:.3f}); the first category's wording "
        f"'falsifier met' is the prediction's, not a verdict", "this file, part 1",
        "not scorable: probabilities (realised category reported)")
    add("2. Threshold 'near 0.5 per 1,000': P(estimate below) 55%, P(upper CI end below) 10%", "probabilities", "-",
        "-", "not scorable: the threshold is the proportional 8% (plan.md), not 0.5 per 1,000")
    add("3. Event study: pre interactions +-0.5 to 1, ramp about 0, late +0.3 to +0.6; level shapes", "additive units",
        "-", "-", "not scorable: additive event study not estimated (plan.md asks for the additive model only for the "
                  "descriptive rise and the main test); the prediction assumed reference 2022H2, the run uses 2022H1")
    for y in (2019, 2020):
        bb, ss = plac[y]
        l9, h9 = ci90(bb, ss)
        add(f"4. Placebo 30 Nov {y}: CI including 0", "CI includes 0",
            f"Poisson b {bb:.4f}, SE {ss:.4f}; 90% CI (z = 1.645) {l9:.4f} to {h9:.4f}; includes 0: {l9 <= 0 <= h9}",
            f"results/16_placebo_permutation.md at {REF16} (src/25)", "inside" if l9 <= 0 <= h9 else "outside")
    add("4. Placebos: abs(estimate) < 0.6 per 1,000", "additive size", "-", "-",
        "not scorable: no additive placebo models (plan.md asks for the additive model only for the descriptive rise "
        "and the main test)")
    add("4. Probability about 25% that at least one placebo is significant at 10%", "a probability",
        "realised: see the two placebo rows", "-", "not scorable: a probability (outcome reported in the rows above)")
    add("4. Permutation p", "about 0.15-0.5", f"{p_perm:.4f}", f"results/16_placebo_permutation.md at {REF16} (src/25)",
        inside(p_perm, 0.15, 0.5))
    add("5. Late spontaneous speeches, main sample", "about 150 (60-300)", f"A {nsA}; note: B {nsB}",
        "results/12_analysis_test_half.csv (src/21)", f"{inside(nsA, 60, 300)} " + ON_A)
    add("5. Deputies with late spontaneous speeches", "about 50-80", f"A {ndA}; note: B {ndB}",
        "results/12_analysis_test_half.csv (src/21)", f"{inside(ndA, 50, 80)} " + ON_A)
    add("5. Smallest detectable effect at 80% power (additive)", "about 1.5-2 per 1,000",
        f"2.8 x SE = {2.8 * se:.3f}; relative to the pre rate: {2.8 * se / pooled:.3f} (predicted 1.75 / 6 = "
        f"{1.75 / 6:.3f})", "this file, part 1", inside(2.8 * se, 1.5, 2.0) + " (one cause, see the note below)")
    add("5. Late spontaneous speeches without the 'to verify' mappings", "about 40 (15-90)",
        f"B {ns_tv} (dropped: {tv_late_sp})", f"results/17_robustness.md at {REF17} (src/26)",
        "not scorable: different definition (the prediction assumed a set that drops spontaneous speeches, Esame "
        "degli articoli; the marked set drops only prepared speeches)")
    add("6. Ways the result could mislead; inconsistencies noted", "no numbers", "-", "-", "not scored: no numbers")
    say()
    say(f"Note: four rows are outside for one cause, the level of the marker rate: the pre rate is {pooled:.2f} per "
        f"1,000 against about 6 predicted, and the SE, the MDE and the residual SD scale with it. Relative to the pre "
        f"rate, the residual SD is {res['resid_sd'] / pooled:.3f} (predicted 4.5 / 6 = {4.5 / 6:.3f}), the SE "
        f"{se / pooled:.3f} (predicted 0.6 / 6 = {0.6 / 6:.3f}) and the MDE {2.8 * se / pooled:.3f} (predicted "
        f"1.75 / 6 = {1.75 / 6:.3f}; midpoints of the predicted ranges): in relative terms the variability is not "
        f"higher than predicted. These are four rows with one cause, not four independent misses.")
    say("Note: the sample-size rows (deputies per half, deputies on both halves, share spontaneous, late spontaneous "
        "speeches and their deputies) are scored on A, because prediction.md's main sample was 'spoke in pre and in "
        "late' (A); the same principle as the 'without to verify' row (different definition). B is shown as a note.")
    vc = collections.Counter(v.split()[0] if v.split()[0] in ("inside", "outside") else "not scorable" for v in W)
    say(f"Rows: {len(W)}; verdicts: " + ", ".join(f"{k} {n}" for k, n in sorted(vc.items())) + ".")
    say()
    say("Choices plan.md does not cover (listed for Manuel)")
    for c in CHOICES:
        say(f"- {c}")
    say.write(OUT)


if __name__ == "__main__":
    main()
