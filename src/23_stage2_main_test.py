"""Run 1, stage 2: the main test of plan.md (the headline), test half.

Difference-in-differences, plan.md Test: marker count on late, ramp, prepared, late x prepared, ramp x prepared; Poisson
with offset log(n_tokens), deputy fixed effects, side (majority / opposition / unknown) as a control, SE clustered by
deputy; procedural and other.unclear excluded. Headline: exp(b) - 1 of late x prepared.

Models:
  1. main sample B (plan.md Data amendment): THE HEADLINE
  2. main sample B without codebook row 2.7 speeches (codebook.md point 3)
  3. main sample A (literal definition): SENSITIVITY ONLY (plan.md Data amendment: the result on B counts)
Positions read from the CI only: does it include 0 and the 8% threshold; inconclusive when it includes both (plan.md
power update). Also compared with the B MDE and the B proxy bound, read from results/12b by src/20 power_values().

Input:  results/12_analysis_test_half.csv (no text). Output: results/14_main_test.md (rule-15 header).
No randomness. Usage: uv run python src/23_stage2_main_test.py > results/14_main_test_stdout.txt
Independent recompute: src/23_check_main_test.py (shares no code with this script or src/20).
"""

import collections
import importlib
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
L = importlib.import_module("20_run1_lib")

SCRIPT = "src/23_stage2_main_test.py"
OUT = L.RESULTS / "14_main_test.md"
T = "late_x_prepared"

CHOICES = [
    "Estimator and SE as src/19 / src/20: statsmodels GLM Poisson with one dummy per deputy, no global intercept; "
    "CRV1 clustered by deputy, G/(G-1) (main, Manuel's choice); fixest-style G/(G-1)(N-1)/(N-K_nonFE) shown; 95% CI "
    "with z = 1.96 (main) and with t(G-1) next to it (Manuel, for the R recompute; R fixest uses t(G-1) for "
    "clustered SE by default).",
    "side unknown as its own dummy (reference majority); deputies with zero markers in all their kept speeches "
    "dropped (FE not identified), counted; deputies with a single type or a single period kept (they inform the "
    "other coefficients), counted.",
    "Without row 2.7: the speeches with row27 = 1 are dropped before the zero-marker filter; the rest of the model is "
    "unchanged.",
    "Positions are read from the CI only (does it include 0, does it include 8%), never from the point estimate "
    "alone; 'inconclusive' when the CI includes both, per plan.md power update. Text corrected on 3 Dec 2026 without "
    "re-running the models (Manuel): the first version compared the point estimate with the falsifier and the "
    "threshold (mistakes.md).",
]


def side_limit(say, rows):
    unk = collections.defaultdict(set)
    pre_side = collections.defaultdict(set)
    for r in rows:
        if r["side"] == "unknown":
            unk[r["dep"]].add(r["period"])
        if r["period"] == "pre":
            pre_side[r["dep"]].add(r["side"])
    say(f"- Speeches with side unknown (model sample): {sum(r['side'] == 'unknown' for r in rows)} of {len(rows)}; by "
        f"period " + str(dict(collections.Counter(r['period'] for r in rows if r['side'] == 'unknown'))) + ".")
    say(f"- Deputies with >= 1 unknown speech: {len(unk)}; with unknown speeches only in pre: "
        f"{sum(1 for v in unk.values() if v == {'pre'})}; with every pre speech unknown: "
        f"{sum(1 for v in pre_side.values() if v == {'unknown'})}.")


def run(say, rows, label, option, drop27=False):
    say()
    say(f"## {label}")
    rows = L.restrict(rows, say, option)
    if drop27:
        n0 = len(rows)
        rows = [r for r in rows if not r["row27"]]
        say(f"[without row 2.7] drop speeches labelled by codebook row 2.7 (codebook.md point 3): {n0} -> {len(rows)} "
            f"speeches")
    rows = L.model_sample(rows, say)
    say()
    say("| period | prepared: speeches / deputies | spontaneous: speeches / deputies |")
    say("|---|---|---|")
    for p in L.PERIODS:
        cells = []
        for t in L.TYPES:
            sel = [r for r in rows if r["period"] == p and r["speech_type"] == t]
            cells.append(f"{len(sel)} / {len({r['dep'] for r in sel})}")
        say(f"| {p} | {cells[0]} | {cells[1]} |")
    types = collections.defaultdict(set)
    for r in rows:
        types[r["dep"]].add(r["speech_type"])
    say(f"Deputies with both types in both pre and late (identify late x prepared within deputy): "
        f"{L.full_cell_deputies(rows)} of {len(types)}; deputies with a single speech type (kept): "
        f"{sum(1 for v in types.values() if len(v) == 1)}")
    res = L.fit(rows, L.MAIN_TERMS, L.main_x, "poisson")
    say()
    L.describe_fit(say, res, "Model")
    say(L.POISSON_HEAD[0])
    say(L.POISSON_HEAD[1])
    for t in res["terms"]:
        say(L.poisson_row(res, t))
    b, se, lo, hi, p = L.coef(res, T)
    _, _, lot, hit, pt = L.coef(res, T, t_df=res["G"] - 1)
    _, sef, lof, hif, _ = L.coef(res, T, V="V_fixest", t_df=res["G"] - 1)
    say()
    say(f"late x prepared: exp(b) - 1 = {L.pct(b)}; 95% CI (z, G/(G-1)) {L.pct(lo)} to {L.pct(hi)}, p = {p:.4f}; "
        f"95% CI (t({res['G'] - 1}), G/(G-1)) {L.pct(lot)} to {L.pct(hit)}, p = {pt:.4f}; R-fixest-style (SE {sef:.4f}, "
        f"t({res['G'] - 1})) {L.pct(lof)} to {L.pct(hif)}.")
    return rows, res, (b, se, lo, hi, p)


def position(say, b, lo, hi):
    e, elo, ehi = (math.exp(x) - 1 for x in (b, lo, hi))
    th = L.THRESHOLD
    pw = L.power_values()
    inc0, inc8 = elo <= 0 <= ehi, elo <= th <= ehi
    say(f"- Point estimate {100 * e:.1f}%; 95% CI (z) {100 * elo:.1f}% to {100 * ehi:.1f}%; CI includes 0: {inc0}; CI "
        f"includes 8%: {inc8}" + (": inconclusive per plan.md power update (the data neither reject nor confirm the "
                                  "falsifier)." if inc0 and inc8 else "."))
    say(f"- 95% CI (z) {100 * elo:.1f}% to {100 * ehi:.1f}%: includes 0: {elo <= 0 <= ehi}; includes 8%: "
        f"{elo <= th <= ehi}; entirely above 8%: {elo > th}; entirely below 8%: {ehi < th}; entirely below 0: "
        f"{ehi < 0}.")
    say(f"- CI width compared with plan.md's power statements: half-width on the log scale "
        f"{(hi - lo) / 2:.4f} (SE x 1.96); B MDE (derivation-half proxy) {100 * pw['MDE_B']:.1f}%; proxy upper CI bound "
        f"for a zero estimate {100 * pw['CI_BOUND_B']:.1f}%; on this test-half SE, exp(1.96 x SE) - 1 = "
        f"{100 * (math.exp((hi - lo) / 2) - 1):.1f}% and exp(2.8 x SE) - 1 = "
        f"{100 * (math.exp(2.8 * (hi - lo) / 2 / L.Z95) - 1):.1f}%.")


def main():
    say = L.Out(SCRIPT)
    say("Run 1, stage 2: main test (headline), late x prepared, test half. We measure language, not AI use.")
    rows = L.read_analysis()
    say(f"Read {L.ANALYSIS.relative_to(L.ROOT)}: {len(rows)} rows")

    mB, resB, (b, se, lo, hi, p) = run(say, rows, "1. Main sample B: the headline", "B")
    say()
    say("Headline positions (main sample B):")
    position(say, b, lo, hi)

    _, _, (b7, _, lo7, hi7, _) = run(say, rows, "2. Main sample B without codebook row 2.7 (codebook.md point 3)",
                                     "B", drop27=True)
    say()
    say("Positions (B without row 2.7):")
    position(say, b7, lo7, hi7)

    _, _, (bA, _, loA, hiA, _) = run(say, rows, "3. Main sample A (literal definition): SENSITIVITY ONLY; the result "
                                     "on B counts (plan.md Data amendment)", "A")
    say()
    say("Positions (A, sensitivity only):")
    position(say, bA, loA, hiA)

    say()
    say("## Summary")
    say("| model | role | exp(b) - 1 of late x prepared | 95% CI (z) |")
    say("|---|---|---|---|")
    say(f"| B | headline | {L.pct(b)} | {L.pct(lo)} to {L.pct(hi)} |")
    say(f"| B without row 2.7 | codebook point 3 | {L.pct(b7)} | {L.pct(lo7)} to {L.pct(hi7)} |")
    say(f"| A | sensitivity only | {L.pct(bA)} | {L.pct(loA)} to {L.pct(hiA)} |")

    say()
    say("## Limit: side unknown (Manuel: no new model; reported as a limit)")
    side_limit(say, mB)
    say("- With deputy fixed effects, for a deputy whose unknown speeches are all in pre the unknown dummy partly "
        "coincides with that deputy's pre period, so it can absorb part of the pre level and shift the period terms. "
        "The design is full rank; the effect on late x prepared was not computed (no model without unknown-side "
        "speeches was run).")
    say()
    say("## Limits stated in plan.md that apply here")
    say("- Few deputies carry the within-deputy contrast (counts above), so the clustered SE may be too small; the "
        "permutation of the prepared label within deputy (stage 4) does not rely on it.")
    say("- Rule labels are imperfect (a - b = 0.39, results/07_ab.csv); the observed gap is diluted (stage 7).")

    say()
    say("Choices plan.md does not cover (listed for Manuel)")
    for c in CHOICES:
        say(f"- {c}")
    say.write(OUT)


if __name__ == "__main__":
    main()
