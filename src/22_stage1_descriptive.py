"""Run 1, stage 1: the descriptive number of plan.md Test (first bullet), test half, main sample B.

"The rise of the marker rate in late, from a regression of the marker rate on a ramp dummy and a late dummy, pre as
reference. It says how much marker vocabulary rose, not why." Model as in plan.md "All models": speech-level Poisson,
marker count with offset log(n_tokens), deputy fixed effects, side (majority / opposition / unknown) as a control,
SE clustered by deputy; procedural and other.unclear excluded. Additive linear version (rate per 1,000 tokens, same
regressors) only to compare with results/prediction.md (plan.md Test, last bullet).

Input:  results/12_analysis_test_half.csv (rows with main_B = 1; no text).
Output: results/13_descriptive.md (rule-15 header). Stdout: the same lines.
No randomness. Usage: uv run python src/22_stage1_descriptive.py > results/13_descriptive_stdout.txt
"""

import collections
import importlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
L = importlib.import_module("20_run1_lib")

SCRIPT = "src/22_stage1_descriptive.py"
OUT = L.RESULTS / "13_descriptive.md"
TERMS = ["late", "ramp", "side_opposition", "side_unknown"]

CHOICES = [
    "Sample: main sample B (plan.md Data amendment), prepared and spontaneous speeches only (plan.md 'All "
    "models'); the descriptive number pools the two types, with no prepared term (plan.md: 'on a ramp dummy and a "
    "late dummy').",
    "Estimator and SE as src/19 / src/20: statsmodels GLM Poisson with one dummy per deputy, no global intercept; "
    "CRV1 clustered by deputy with G/(G-1) (main), fixest-style G/(G-1)(N-1)/(N-K_nonFE) also shown; 95% CI with "
    "z = 1.96.",
    "side unknown as its own dummy (reference majority); deputies with zero markers in all their kept speeches "
    "dropped (FE not identified), counted.",
    "Additive version: OLS of 1,000 x marker_count / n_tokens, one observation per speech, unweighted, same "
    "regressors and FE, same clustered SE; 90% CI shown because results/prediction.md gives 90% intervals.",
    "Reading table: pooled rate = 1,000 x sum of markers / sum of tokens; mean rate = mean over speeches of "
    "1,000 x markers / tokens. Raw, without deputy fixed effects: not the model estimate.",
]


def main():
    say = L.Out(SCRIPT)
    say("Run 1, stage 1: descriptive rise of the marker rate (plan.md Test, first bullet). Test half, main sample B.")
    say("It says how much marker vocabulary rose, not why; the marker words were chosen because they rose in the "
        "derivation half, so a rise here is expected by construction (plan.md Measure, Limit).")
    say()
    rows = L.read_analysis()
    say(f"Read {L.ANALYSIS.relative_to(L.ROOT)}: {len(rows)} rows")
    rows = L.restrict(rows, say, "B")
    rows = L.model_sample(rows, say)
    assert all(r["period"] in L.PERIODS for r in rows)

    # ---- reading table ----
    say()
    say("Marker rate per 1,000 tokens, raw (no fixed effects; for reading only)")
    say("| period | type | speeches | deputies | tokens | markers | pooled rate | mean of speech rates |")
    say("|---|---|---|---|---|---|---|---|")
    for p in L.PERIODS:
        for t in L.TYPES + ("both",):
            sel = [r for r in rows if r["period"] == p and (t == "both" or r["speech_type"] == t)]
            tok = sum(r["n_tokens"] for r in sel)
            mk = sum(r["marker_count"] for r in sel)
            mean = sum(1000 * r["marker_count"] / r["n_tokens"] for r in sel) / len(sel)
            say(f"| {p} | {t} | {len(sel)} | {len({r['dep'] for r in sel})} | {tok} | {mk} | {1000 * mk / tok:.2f} | "
                f"{mean:.2f} |")

    def x(r):
        return [r["period"] == "late", r["period"] == "ramp"] + L.side_terms(r)

    # ---- Poisson ----
    say()
    say("## Poisson (the descriptive number)")
    res = L.fit(rows, TERMS, x, "poisson")
    L.describe_fit(say, res, "Model")
    say(*L.POISSON_HEAD[:1])
    say(L.POISSON_HEAD[1])
    for t in res["terms"]:
        say(L.poisson_row(res, t))
    b, se, lo, hi, p = L.coef(res, "late")
    say()
    say(f"Descriptive number: the marker rate in late is {L.pct(b)} relative to pre (95% CI {L.pct(lo)} to "
        f"{L.pct(hi)}), within deputy, controlling for side.")
    b2, _, lo2, hi2, _ = L.coef(res, "ramp")
    say(f"Ramp relative to pre: {L.pct(b2)} (95% CI {L.pct(lo2)} to {L.pct(hi2)}).")

    # ---- additive OLS ----
    say()
    say("## Additive linear version (rate per 1,000 tokens; only for the comparison with results/prediction.md)")
    reso = L.fit(rows, TERMS, x, "ols")
    L.describe_fit(say, reso, "Model")
    say(L.OLS_HEAD[0])
    say(L.OLS_HEAD[1])
    for t in reso["terms"]:
        say(L.ols_row(reso, t))

    say()
    say("Choices plan.md does not cover (listed for Manuel)")
    for c in CHOICES:
        say(f"- {c}")
    say.write(OUT)


if __name__ == "__main__":
    main()
