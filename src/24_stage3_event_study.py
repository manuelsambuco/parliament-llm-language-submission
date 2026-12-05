"""Run 1, stage 3: event study and pre-trend check of plan.md Test, test half, main sample B.

Event study (plan.md): the main model with one dummy per half-year and its interaction with prepared, reference 2022H1;
Poisson, offset log(n_tokens), deputy fixed effects, side (majority / opposition / unknown) as a control, SE clustered
by deputy (CRV1, G/(G-1)); procedural and other.unclear excluded. Half-year bins as in stage 0 (results/12): the 2022H2
bin holds only pre sittings; ramp sittings of 30 Nov - 31 Dec 2022 are in 2023H1.

Pre-trend check (plan.md), method of the approved run-1 plan:
  part 1: the 7 pre interactions (2019H1-2021H2, 2022H2), each with its CI, and a joint Wald test that all are 0
          (clustered V; chi2(7) and F(7, G-1)).
  part 2: unweighted OLS of the pre interaction path theta_j (2019H1-2022H2, reference 2022H1 = 0 included) on the
          half-year index, projected to the late half-years 2025H1-2026H2; unweighted late mean of theta minus the
          projected mean, written as a linear contrast c'theta of the event-study coefficients, SE = sqrt(c'Vc).
Positions read from the CIs and the test only (AGENTS.md rule 25); plan.md gives no threshold for "close to zero".

Input:  results/12_analysis_test_half.csv (no text); results/14_main_test.md (headline, quoted next to part 2);
        results/12_analysis_test_half.md (count of XIX pre speeches, quoted in a limit).
Output: results/15_event_study.md, results/15_event_study.csv (rule-15 header line). Stdout: the same lines.
No randomness. Usage: uv run python src/24_stage3_event_study.py > results/15_event_study_stdout.txt
Independent recompute: src/24_check_event_study.py (shares no code with this script or src/20).
"""

import collections
import importlib
import math
import re
import sys
from pathlib import Path

import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
L = importlib.import_module("20_run1_lib")

SCRIPT = "src/24_stage3_event_study.py"
OUT = L.RESULTS / "15_event_study.md"
OUT_CSV = L.RESULTS / "15_event_study.csv"
REF = "2022H1"
LATE_BINS = ["2025H1", "2025H2", "2026H1", "2026H2"]

CHOICES = [
    "Estimator and SE as src/20 (stages 1-2): statsmodels GLM Poisson with one dummy per deputy, no global intercept; "
    "CRV1 clustered by deputy, G/(G-1); 95% CI with z (main) and t(G-1) next to it.",
    "Reference 2022H1 for both the half-year dummies and the prepared x half-year interactions; no bin merged; an "
    "interaction whose bin has no speech of one type would be dropped and listed (none in B).",
    "Part 1: joint Wald test of the 7 pre interactions with the clustered V, chi2(7) and F(7, G-1) = W/7 (the chi2 "
    "over-rejects with few clusters); no pass/fail verdict, since plan.md gives no threshold for 'close to zero'.",
    "Part 2 (approved run-1 plan): half-year index with 2022H1 = 0; unweighted OLS over the 8 pre bins with theta = 0 "
    "at 2022H1; unweighted mean over the 4 late bins; contrast c'theta with the clustered V; slope reported per "
    "half-year.",
    "No figure (matplotlib is not installed).",
]


def idx(h):
    return L.HALFYEARS.index(h) - L.HALFYEARS.index(REF)


def read_quoted():
    """Numbers quoted from earlier results files (rule 3): headline of stage 2 and the XIX pre speech count."""
    head = [x for x in (L.RESULTS / "14_main_test.md").read_text(encoding="utf-8").splitlines()
            if x.startswith("| B | headline |")]
    assert len(head) == 1
    _, _, _, est, ci, _ = head[0].split("|")
    xix = [x for x in (L.RESULTS / "12_analysis_test_half.md").read_text(encoding="utf-8").splitlines()
           if "XIX pre speeches (13 Oct - 29 Nov 2022) of B deputies" in x]
    assert len(xix) == 1
    m = re.search(r": (\d+); prepared (\d+), spontaneous (\d+)", xix[0])
    return est.strip(), ci.strip(), int(m.group(1)), int(m.group(2)), int(m.group(3))


def main():
    say = L.Out(SCRIPT)
    say("Run 1, stage 3: event study and pre-trend check (plan.md Test), test half, main sample B. We measure "
        "language, not AI use.")
    rows = L.read_analysis()
    say(f"Read {L.ANALYSIS.relative_to(L.ROOT)}: {len(rows)} rows")
    rows = L.restrict(rows, say, "B")
    rows = L.model_sample(rows, say)
    bins = [h for h in L.HALFYEARS if any(r["halfyear"] == h for r in rows)]
    assert REF in bins and set(LATE_BINS) <= set(bins)
    assert all(r["halfyear"] in bins for r in rows)
    per = {h: sorted({r["period"] for r in rows if r["halfyear"] == h}) for h in bins}
    assert all(len(v) == 1 for v in per.values()), "a half-year bin mixes periods"
    per = {h: v[0] for h, v in per.items()}

    # ---- counts per bin x type ----
    say()
    say("## Speeches and deputies per half-year and type (model sample)")
    say("| half-year | period | index | prepared: speeches / deputies | spontaneous: speeches / deputies |")
    say("|---|---|---|---|---|")
    cnt = {}
    for h in bins:
        cells = []
        for t in L.TYPES:
            sel = [r for r in rows if r["halfyear"] == h and r["speech_type"] == t]
            cnt[(h, t)] = (len(sel), len({r["dep"] for r in sel}))
            cells.append(f"{cnt[(h, t)][0]} / {cnt[(h, t)][1]}")
        say(f"| {h}{' (ref.)' if h == REF else ''} | {per[h]} | {idx(h)} | {cells[0]} | {cells[1]} |")
    nonref = [h for h in bins if h != REF]
    empty = [h for h in nonref if min(cnt[(h, t)][0] for t in L.TYPES) == 0]
    say(f"Interactions dropped because a bin has no speech of one type: {len(empty)}" +
        (f" ({', '.join(empty)})" if empty else ""))
    ibins = [h for h in nonref if h not in empty]

    # ---- event study ----
    terms = [f"hy_{h}" for h in nonref] + ["prepared"] + [f"prep_x_{h}" for h in ibins] + \
            ["side_opposition", "side_unknown"]

    def x(r):
        prep = r["speech_type"] == "prepared"
        return [r["halfyear"] == h for h in nonref] + [prep] + [prep and r["halfyear"] == h for h in ibins] + \
            L.side_terms(r)

    res = L.fit(rows, terms, x, "poisson")
    G = res["G"]
    say()
    say("## Event study")
    L.describe_fit(say, res, "Model")
    say()
    say(f"prepared x half-year (reference {REF}): exp(b) - 1 = how much higher the prepared-minus-spontaneous gap in "
        f"the marker rate is in that half-year than in {REF}, within deputy, controlling for side.")
    say(f"| half-year | period | b | SE | exp(b) - 1 | 95% CI (z) | 95% CI (t({G - 1})) | p (z) |")
    say("|---|---|---|---|---|---|---|---|")
    csv_lines = [L.header(SCRIPT),
                 "halfyear,period,index,prepared_speeches,prepared_deputies,spontaneous_speeches,spontaneous_deputies,"
                 "b,se,exp_b_minus_1,ci_z_lo,ci_z_hi,ci_t_lo,ci_t_hi,p_z"]
    for h in bins:
        c = [cnt[(h, t)][k] for t in L.TYPES for k in (0, 1)]
        if h == REF or h in empty:
            say(f"| {h} | {per[h]} | {'reference' if h == REF else 'dropped'} | | | | | |")
            csv_lines.append(f"{h},{per[h]},{idx(h)}," + ",".join(map(str, c)) + ",,,,,,,,")
            continue
        b, se, lo, hi, p = L.coef(res, f"prep_x_{h}")
        _, _, lot, hit, _ = L.coef(res, f"prep_x_{h}", t_df=G - 1)
        say(f"| {h} | {per[h]} | {b:.4f} | {se:.4f} | {L.pct(b)} | {L.pct(lo)} to {L.pct(hi)} | {L.pct(lot)} to "
            f"{L.pct(hit)} | {p:.4f} |")
        csv_lines.append(f"{h},{per[h]},{idx(h)}," + ",".join(map(str, c)) +
                         f",{b:.8f},{se:.8f},{math.exp(b) - 1:.6f},{math.exp(lo) - 1:.6f},{math.exp(hi) - 1:.6f},"
                         f"{math.exp(lot) - 1:.6f},{math.exp(hit) - 1:.6f},{p:.6f}")
    say()
    say("All non-FE terms:")
    say(L.POISSON_HEAD[0])
    say(L.POISSON_HEAD[1])
    for t in res["terms"]:
        say(L.poisson_row(res, t))

    # ---- pre-trend check, part 1 ----
    pre_bins = [h for h in ibins if per[h] == "pre"]
    jp = [res["terms"].index(f"prep_x_{h}") for h in pre_bins]
    th = res["b"][jp]
    Vp = res["V"][np.ix_(jp, jp)]
    W = float(th @ np.linalg.solve(Vp, th))
    q = len(pre_bins)
    p_chi = float(stats.chi2.sf(W, q))
    p_f = float(stats.f.sf(W / q, q, G - 1))
    n_inc0 = 0
    for h in pre_bins:
        _, _, lo, hi, _ = L.coef(res, f"prep_x_{h}")
        n_inc0 += lo <= 0 <= hi
    say()
    say("## Pre-trend check, part 1: pre-period interactions")
    say(f"Pre interactions: {q} ({', '.join(pre_bins)}); 95% CI (z) includes 0 for {n_inc0} of {q} (table above).")
    say(f"Joint Wald test, all {q} = 0, clustered V (G/(G-1)): W = {W:.4f}; chi2({q}) p = {p_chi:.4f}; "
        f"F({q}, {G - 1}) = W/{q} = {W / q:.4f}, p = {p_f:.4f}.")
    say("Reading: from the CIs and the joint test only; plan.md gives no threshold for 'close to zero', so no pass/fail "
        "verdict is given here.")

    # ---- pre-trend check, part 2 ----
    pre_all = [h for h in bins if per[h] == "pre"]            # 8 bins including the reference
    assert REF in pre_all and set(pre_bins) == set(pre_all) - {REF}
    X = np.column_stack([np.ones(len(pre_all)), [idx(h) for h in pre_all]])
    A = np.linalg.solve(X.T @ X, X.T)                          # (2 x 8): [alpha, beta] = A theta_pre
    late = [h for h in LATE_BINS if h in ibins]
    assert late == LATE_BINS
    xbar_late = float(np.mean([idx(h) for h in late]))
    ints = [f"prep_x_{h}" for h in ibins]
    jint = [res["terms"].index(t) for t in ints]
    Vi = res["V"][np.ix_(jint, jint)]
    bi = res["b"][jint]

    def vec(weights_pre, weights_late):
        c = np.zeros(len(ints))
        for h, w in zip(pre_all, weights_pre):
            if h != REF:                                       # theta_REF = 0: its weight multiplies zero
                c[ints.index(f"prep_x_{h}")] += w
        for h, w in weights_late.items():
            c[ints.index(f"prep_x_{h}")] += w
        return c

    proj_w = np.array([1.0, xbar_late]) @ A                    # projected mean at the late bins
    c_contrast = vec(-proj_w, {h: 1 / len(late) for h in late})
    c_slope = vec(A[1], {})
    c_latemean = vec(np.zeros(len(pre_all)), {h: 1 / len(late) for h in late})
    c_proj = vec(proj_w, {})
    crit_t = stats.t.ppf(0.975, G - 1)

    def lin(c):
        est = float(c @ bi)
        se = math.sqrt(float(c @ Vi @ c))
        p = 2 * stats.norm.sf(abs(est / se))
        return est, se, est - L.Z95 * se, est + L.Z95 * se, est - crit_t * se, est + crit_t * se, p

    say()
    say("## Pre-trend check, part 2: linear pre trend in the gap, projected to late")
    say(f"OLS (unweighted) of the pre interactions on the half-year index ({', '.join(pre_all)}; index "
        f"{idx(pre_all[0])} to {idx(pre_all[-1])}; theta = 0 at {REF}); projection to {', '.join(late)} (mean index "
        f"{xbar_late:.1f}).")
    say(f"| quantity | estimate (log scale) | SE | exp - 1 | 95% CI (z) | 95% CI (t({G - 1})) | p (z) |")
    say("|---|---|---|---|---|---|---|")
    out2 = {}
    for name, c in (("pre slope, per half-year", c_slope), ("late mean of theta (4 bins, unweighted)", c_latemean),
                    ("projected mean at the late bins", c_proj),
                    ("late mean minus projected mean (c'theta): THE CHECK", c_contrast)):
        e, se, lo, hi, lot, hit, p = lin(c)
        out2[name] = (e, se, lo, hi, lot, hit, p)
        say(f"| {name} | {e:.4f} | {se:.4f} | {L.pct(e)} | {L.pct(lo)} to {L.pct(hi)} | {L.pct(lot)} to "
            f"{L.pct(hit)} | {p:.4f} |")
    say("Weights c of the contrast on the prepared x half-year coefficients (the reference has none):")
    say("| " + " | ".join(h for h in ibins) + " |")
    say("|" + "---|" * len(ibins))
    say("| " + " | ".join(f"{w:.4f}" for w in c_contrast) + " |")
    e, se, lo, hi, *_ = out2["late mean minus projected mean (c'theta): THE CHECK"]
    say(f"Position: late mean minus projection {L.pct(e)}, 95% CI (z) {L.pct(lo)} to {L.pct(hi)}; CI includes 0: "
        f"{lo <= 0 <= hi}; CI includes 8%: {lo <= math.log(1 + L.THRESHOLD) <= hi}.")

    # ---- limits ----
    est, ci, n_xix, n_xix_prep, n_xix_spont = read_quoted()
    say()
    say("## Limits (no new model)")
    say(f"- The part-2 contrast is not the main test's late x prepared. It averages the 4 late bins with equal weight, "
        f"so 2026H2 (sittings of Jul-Sep 2026 only; {cnt[('2026H2', 'prepared')][0]} prepared and "
        f"{cnt[('2026H2', 'spontaneous')][0]} spontaneous speeches here) weighs as much as a full half-year, and it is "
        f"measured against the projected pre trend, not against the pre average. The main test (stage 2, "
        f"results/14_main_test.md) weighs speeches through the Poisson likelihood and compares late with the whole pre "
        f"period: headline late x prepared {est}, 95% CI (z) {ci}. The two answer different questions; their "
        f"difference is not tested here (different models, no joint covariance).")
    say(f"- 2022H2 is the last point of the pre trend and, in B, holds the {n_xix_prep} prepared XIX pre speeches "
        f"(13 Oct - 29 Nov 2022; {n_xix} XIX pre speeches in all, {n_xix_spont} spontaneous; results/12_analysis_test_"
        f"half.md), from the first weeks of a new legislature (new government, confidence debate). In the model sample "
        f"2022H2 has {cnt[('2022H2', 'prepared')][0]} prepared and {cnt[('2022H2', 'spontaneous')][0]} spontaneous "
        f"speeches. An end point weighs on the OLS slope more than a middle point.")
    say("- Few deputies carry the within-deputy contrast in each bin (counts above); the clustered SE and the Wald test "
        "rely on 57 clusters.")

    say()
    say("Choices plan.md does not cover (listed for Manuel)")
    for c in CHOICES:
        say(f"- {c}")
    say.write(OUT)
    OUT_CSV.write_text("\n".join(csv_lines) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_CSV.relative_to(L.ROOT)}")


if __name__ == "__main__":
    main()
