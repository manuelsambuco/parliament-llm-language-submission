"""Run 1, stage 5: robustness checks of plan.md Test, test half, main sample B.

1. Majority versus opposition (plan.md Test: "Robustness: majority versus opposition (using side)"). Manuel: a deputy's
   group is their side in late (all late prepared/spontaneous speeches majority -> majority; all opposition ->
   opposition; mixed or any unknown -> deputy dropped, counted); deputies with no late prepared/spontaneous speech are
   dropped and counted on their own line. plan.md Test: speeches with side unknown are dropped, and counted, in this
   check: every unknown-side speech, in every period, before the zero-marker filter. Main model of stage 2 in each group.
   Rule fixed before any estimate (Manuel, 4 Dec 2026, after seeing the counts majority 2, opposition 12): a group with
   fewer than 5 deputies with both types in both pre and late is labelled "not informative" and not commented.
2. Main test without the speeches of the codebook mappings marked "(to verify)" (column to_verify of results/12).

Positions read from the CIs only (AGENTS.md rule 25). The group estimates are not compared with each other.
Input:  results/12_analysis_test_half.csv (no text); results/14_main_test.md (headline, quoted in the summary).
Output: results/17_robustness.md (rule-15 header). Stdout: the same lines.
No randomness. Usage: uv run python src/26_stage5_robustness.py > results/17_robustness_stdout.txt
Independent recompute: src/26_check_robustness.py.
"""

import collections
import importlib
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
L = importlib.import_module("20_run1_lib")

SCRIPT = "src/26_stage5_robustness.py"
OUT = L.RESULTS / "17_robustness.md"
T = "late_x_prepared"
MIN_FULL = 5          # Manuel's rule, fixed before any estimate
GROUPS = ("majority", "opposition")

CHOICES = [
    "Estimator and SE as src/20 (stages 1-4): statsmodels GLM Poisson with one dummy per deputy, no global intercept; "
    "CRV1 clustered by deputy, G/(G-1); 95% CI with z (main) and t(G-1) next to it.",
    "Side check: deputies of B with no late prepared/spontaneous speech have no side in late; they are dropped and "
    "counted on their own line.",
    "Side check: side_opposition kept as a control inside each group model (pre side can differ from late side); "
    "side_unknown is all zero after the unknown filter and is dropped by src/20 fit.",
    "Side check: no test of the majority-opposition difference (plan.md does not ask for one).",
    "Rule (Manuel, 4 Dec 2026): a group with fewer than 5 deputies with both types in both pre and late gets its "
    "estimate reported but labelled 'not informative' and not commented. Set after seeing the per-group deputy counts "
    "(majority 2, opposition 12, read-only count in the planning of this stage) and before any estimate.",
    "Without to_verify: the speeches with to_verify = 1 are dropped before the zero-marker filter; unknown side kept "
    "(plan.md drops unknown side only in the side check).",
]


def position(say, lo, hi):
    th = math.log(1 + L.THRESHOLD)
    say(f"Position (CI only): CI (z) includes 0: {lo <= 0 <= hi}; includes 8%: {lo <= th <= hi}.")


def estimate(say, rows, label):
    res = L.fit(rows, L.MAIN_TERMS, L.main_x, "poisson")
    L.describe_fit(say, res, label)
    say(L.POISSON_HEAD[0])
    say(L.POISSON_HEAD[1])
    for t in res["terms"]:
        say(L.poisson_row(res, t))
    b, se, lo, hi, p = L.coef(res, T)
    _, _, lot, hit, _ = L.coef(res, T, t_df=res["G"] - 1)
    say(f"late x prepared: exp(b) - 1 = {L.pct(b)}; 95% CI (z) {L.pct(lo)} to {L.pct(hi)}, p = {p:.4f}; 95% CI "
        f"(t({res['G'] - 1})) {L.pct(lot)} to {L.pct(hit)}.")
    return b, se, lo, hi


def main():
    say = L.Out(SCRIPT)
    say("Run 1, stage 5: robustness (plan.md Test), test half, main sample B. We measure language, not AI use.")
    rows = L.read_analysis()
    say(f"Read {L.ANALYSIS.relative_to(L.ROOT)}: {len(rows)} rows")
    rB = L.restrict(rows, say, "B")
    n0 = len(rB)
    rT = [r for r in rB if r["speech_type"] in L.TYPES]
    say(f"[B] filter speech_type prepared or spontaneous: {n0} -> {len(rT)} speeches; deputies "
        f"{len({r['dep'] for r in rT})}")
    counts = collections.OrderedDict()

    # ================= 1. side in late =================
    say()
    say("## 1. Majority versus opposition (group = the deputy's side in late)")
    late_sides = collections.defaultdict(set)
    for r in rT:
        if r["period"] == "late":
            late_sides[r["dep"]].add(r["side"])
    deps = sorted({r["dep"] for r in rT})
    group = {}
    for d in deps:
        s = late_sides.get(d)
        if not s:
            group[d] = "no late speech"
        elif s == {"majority"}:
            group[d] = "majority"
        elif s == {"opposition"}:
            group[d] = "opposition"
        else:
            group[d] = "mixed or unknown in late"
    say("| group | deputies | speeches (prepared or spontaneous) |")
    say("|---|---|---|")
    for g in GROUPS + ("mixed or unknown in late", "no late speech"):
        dd = [d for d in deps if group[d] == g]
        ns = sum(1 for r in rT if group[r["dep"]] == g)
        say(f"| {g} | {len(dd)} | {ns} |")
        counts[f"deputies, {g}"] = len(dd)
        counts[f"speeches, {g}"] = ns
    kept = [r for r in rT if group[r["dep"]] in GROUPS]
    say(f"[side check] keep deputies with group majority or opposition: {len(rT)} -> {len(kept)} speeches; deputies "
        f"{len(deps)} -> {len({r['dep'] for r in kept})}")
    say()
    say("Speeches with side unknown dropped (plan.md Test), by group and period:")
    say("| group | pre | ramp | late | total |")
    say("|---|---|---|---|---|")
    for g in GROUPS:
        c = collections.Counter(r["period"] for r in kept if group[r["dep"]] == g and r["side"] == "unknown")
        say(f"| {g} | {c['pre']} | {c['ramp']} | {c['late']} | {sum(c.values())} |")
        for p in L.PERIODS:
            counts[f"unknown dropped, {g}, {p}"] = c[p]
    n1 = len(kept)
    kept = [r for r in kept if r["side"] != "unknown"]
    say(f"[side check] drop speeches with side unknown, every period: {n1} -> {len(kept)} speeches; deputies "
        f"{len({r['dep'] for r in kept})}")

    out1 = {}
    say()
    for g in GROUPS:
        say(f"### Group: {g}")
        gr = L.model_sample([r for r in kept if group[r["dep"]] == g], say, f"{g}")
        full = L.full_cell_deputies(gr)
        informative = full >= MIN_FULL
        counts[f"model speeches, {g}"] = len(gr)
        counts[f"model deputies, {g}"] = len({r["dep"] for r in gr})
        counts[f"deputies with both types in pre and late, {g}"] = full
        say(f"Deputies with both types in both pre and late: {full} (rule: at least {MIN_FULL} for an informative "
            f"estimate): {'informative' if informative else 'NOT INFORMATIVE'}")
        b, se, lo, hi = estimate(say, gr, "Model")
        out1[g] = (b, se, lo, hi, informative, full)
        if informative:
            position(say, lo, hi)
        else:
            say("Not informative (fewer than 5 deputies with both types in both pre and late): reported, not "
                "commented.")
        say()
    say("| group | deputies with both types in pre and late | late x prepared | 95% CI (z) | label |")
    say("|---|---|---|---|---|")
    for g in GROUPS:
        b, se, lo, hi, inf, full = out1[g]
        say(f"| {g} | {full} | {L.pct(b)} | {L.pct(lo)} to {L.pct(hi)} | "
            f"{'informative' if inf else 'not informative'} |")
    say("The two estimates are not compared with each other: if one CI excludes 0 and the other does not, this does "
        "not mean that the groups differ.")

    # ================= 2. without to_verify =================
    say()
    say("## 2. Main test without the speeches of the mappings marked \"(to verify)\"")
    tv = [r for r in rT if r["to_verify"]]
    say("Speeches dropped (to_verify = 1), by period and type:")
    say("| period | prepared | spontaneous |")
    say("|---|---|---|")
    for p in L.PERIODS:
        c = collections.Counter(r["speech_type"] for r in tv if r["period"] == p)
        say(f"| {p} | {c['prepared']} | {c['spontaneous']} |")
        for t in L.TYPES:
            counts[f"to_verify dropped, {p}, {t}"] = c[t]
    rv = [r for r in rT if not r["to_verify"]]
    say(f"[without to_verify] drop speeches with to_verify = 1: {len(rT)} -> {len(rv)} speeches; deputies "
        f"{len({r['dep'] for r in rT})} -> {len({r['dep'] for r in rv})}")
    rv = L.model_sample(rv, say, "without to_verify")
    counts["model speeches, without to_verify"] = len(rv)
    counts["model deputies, without to_verify"] = len({r["dep"] for r in rv})
    full_v = L.full_cell_deputies(rv)
    counts["deputies with both types in pre and late, without to_verify"] = full_v
    say(f"Deputies with both types in both pre and late: {full_v}")
    bv, sev, lov, hiv = estimate(say, rv, "Model")
    position(say, lov, hiv)
    say("Limit (Manuel): Step 3 government communications are the same situation as row 2.4 (prepared by rule, not "
        "verified) but are not marked '(to verify)' in codebook.md, so they stay in this model.")

    # ================= summary =================
    head = [x for x in (L.RESULTS / "14_main_test.md").read_text(encoding="utf-8").splitlines()
            if x.startswith("| B | headline |")]
    assert len(head) == 1
    _, _, _, est, ci, _ = head[0].split("|")
    say()
    say("## Summary")
    say("| model | late x prepared | 95% CI (z) | label |")
    say("|---|---|---|---|")
    say(f"| headline, B (stage 2, results/14_main_test.md) | {est.strip()} | {ci.strip()} | |")
    for g in GROUPS:
        b, se, lo, hi, inf, _ = out1[g]
        say(f"| side in late: {g} | {L.pct(b)} | {L.pct(lo)} to {L.pct(hi)} | "
            f"{'informative' if inf else 'not informative'} |")
    say(f"| B without to_verify | {L.pct(bv)} | {L.pct(lov)} to {L.pct(hiv)} | |")

    say()
    say("## Counts (compared by src/26_check_robustness.py)")
    say("| count | value |")
    say("|---|---|")
    for k, v in counts.items():
        say(f"| {k} | {v} |")
    say()
    say("Choices plan.md does not cover (listed for Manuel)")
    for c in CHOICES:
        say(f"- {c}")
    say.write(OUT)


if __name__ == "__main__":
    main()
