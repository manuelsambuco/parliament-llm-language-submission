"""Run 1, stage 0 correction: three definitions of the main sample, for Manuel's decision (plan.md is not changed).

plan.md says two different things: Data, "Main sample: deputies with at least one speech in pre and at least one in
late"; the falsifier, "Among deputies who sat in both the XVIII and XIX legislatures". The pre period (to 29 Nov 2022)
also holds XIX sittings of 13 Oct - 29 Nov 2022, so the literal definition admits deputies whose only pre speeches are
from the first weeks of the XIX legislature.

Options:
  A  literal (plan.md Data, applied in stage 0): >= 1 speech in pre and >= 1 in late.
  B  >= 1 pre speech in the XVIII legislature and >= 1 in late: a proxy for "sat in both" (membership is not in the
     data; only speeches of >= 150 tokens are observed). Their XIX pre speeches stay in pre.
  C  B, and pre = XVIII speeches only (XIX pre speeches dropped). Same as dropping XIX pre speeches before the main-
     sample filter of A.

Test half: counts only (no marker rate, no estimate). Derivation half: the same counts plus the SE of late x prepared
and MDE = exp(2.8 x SE) - 1 of the main model (src/20 fit, as src/19; the estimate is never printed or written).

Input:  data/derived/speeches.csv (offline rebuild), plan.md at HEAD (frozen list).
Output: results/12b_main_sample_options.md (rule-15 header). Stdout: the same lines.
Since 4 Dec 2026 also the proxy upper CI bounds exp(1.96 SE) - 1 for A and B (read by src/20 power_values()).
No randomness. Never prints text, names or headings.
Usage:  uv run python src/21b_main_sample_options.py > results/12b_main_sample_options_stdout.txt
"""

import collections
import csv
import importlib
import math
import sys
from pathlib import Path

csv.field_size_limit(10**9)
sys.path.insert(0, str(Path(__file__).resolve().parent))
L = importlib.import_module("20_run1_lib")

SCRIPT = "src/21b_main_sample_options.py"
OUT = L.RESULTS / "12b_main_sample_options.md"
OPTIONS = [("A", "literal: >= 1 speech in pre and >= 1 in late (plan.md Data; stage 0)"),
           ("B", ">= 1 pre speech in the XVIII and >= 1 in late; XIX pre speeches kept"),
           ("C", "B, and pre = XVIII speeches only")]


def main():
    say = L.Out(SCRIPT)
    words = L.frozen_words()
    say(f"Frozen marker words read from plan.md at HEAD: {len(words)}")
    with open(L.DERIVED / "speeches.csv", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    say(f"Speeches read: {len(rows)}")
    for r in rows:
        r["dep"] = r["speaker_id"]   # kept in memory only, never printed
        r["n_tokens"] = int(r["n_tokens"])
        r["marker_count"] = sum(1 for w, _, _ in L.tokens_with_case(r["text"]) if w in words)
        del r["text"], r["stage_directions"]

    sets = {}
    for half in ("test", "derivation"):
        hr = [r for r in rows if r["half"] == half]
        per, leg_pre = collections.defaultdict(set), collections.defaultdict(set)
        for r in hr:
            per[r["dep"]].add(r["period"])
            if r["period"] == "pre":
                leg_pre[r["dep"]].add(r["legislature"])
        A = {d for d, p in per.items() if {"pre", "late"} <= p}
        B = {d for d in A if "18" in leg_pre[d]}
        comp = collections.Counter(tuple(sorted(leg_pre[d])) for d in A)
        xix_only = [r for r in hr if r["dep"] in A and r["period"] == "pre" and leg_pre[r["dep"]] == {"19"}]
        say()
        say(f"## {half} half")
        say(f"Filter half = {half}: {len(rows)} -> {len(hr)} speeches")
        say(f"Deputies of option A by legislature of their pre speeches: only XVIII {comp[('18',)]}, both "
            f"{comp[('18', '19')]}, only XIX {comp[('19',)]} (total {len(A)})")
        say(f"Pre speeches of the only-XIX deputies: {len(xix_only)}; by type "
            + str(dict(sorted(collections.Counter(r['speech_type'] for r in xix_only).items()))))
        say()
        say("| option | deputies | speeches, all types | speeches, prepared or spontaneous | pre prep. | pre spont. | "
            "ramp prep. | ramp spont. | late prep. | late spont. | deputies with both types in pre and late |")
        say("|---|---|---|---|---|---|---|---|---|---|---|")
        full_sets = {}
        for name, _ in OPTIONS:
            deps = A if name == "A" else B
            s = [r for r in hr if r["dep"] in deps
                 and not (name == "C" and r["period"] == "pre" and r["legislature"] == "19")]
            t = [r for r in s if r["speech_type"] in L.TYPES]
            c = collections.Counter((r["period"], r["speech_type"]) for r in t)
            cells = collections.defaultdict(set)
            for r in t:
                cells[r["dep"]].add((r["period"], r["speech_type"]))
            need = {(p, ty) for p in ("pre", "late") for ty in L.TYPES}
            full_sets[name] = {d for d, v in cells.items() if need <= v}
            say(f"| {name} | {len(deps)} | {len(s)} | {len(t)} | {c[('pre', 'prepared')]} | "
                f"{c[('pre', 'spontaneous')]} | {c[('ramp', 'prepared')]} | {c[('ramp', 'spontaneous')]} | "
                f"{c[('late', 'prepared')]} | {c[('late', 'spontaneous')]} | {len(full_sets[name])} |")
            sets[(half, name)] = t
        say(f"Deputies with both types in both pre and late: the same set in A, B and C: "
            f"{full_sets['A'] == full_sets['B'] == full_sets['C']}; all of them have a pre speech in the XVIII: "
            f"{all('18' in leg_pre[d] for d in full_sets['A'])}")

    say()
    say("## MDE of the main test on the derivation half (SE only, as src/19; the estimate is never printed)")
    say("| option | N (model) | deputies = clusters | SE of late x prepared, G/(G-1) | MDE = exp(2.8 SE) - 1 |")
    say("|---|---|---|---|---|")
    mde, se_of = {}, {}
    for name, _ in OPTIONS:
        m = L.model_sample(sets[("derivation", name)], lambda *a: None)
        res = L.fit(m, L.MAIN_TERMS, L.main_x)
        assert res["converged"]
        j = res["terms"].index("late_x_prepared")
        se = math.sqrt(float(res["V"][j, j]))
        mde[name] = math.exp(2.8 * se) - 1
        se_of[name] = se
        say(f"| {name} | {res['N']} | {res['G']} | {se:.4f} | {100 * mde[name]:.1f}% |")
    say("Option A reproduces results/11_mde_derivation.md (src/19): same N, G and SE.")

    # Added 4 Dec 2026 (Manuel): the proxy bounds of plan.md's power update, so that src/20 reads them from here
    say()
    say("## Proxy upper CI bounds (plan.md power update), derivation-half SE of late x prepared, G/(G-1)")
    say("| option | SE | proxy upper CI bound for a zero estimate = exp(1.96 SE) - 1 | MDE = exp(2.8 SE) - 1 |")
    say("|---|---|---|---|")
    for name in ("A", "B"):
        say(f"| {name} | {se_of[name]:.4f} | {100 * (math.exp(1.96 * se_of[name]) - 1):.1f}% | "
            f"{100 * (math.exp(2.8 * se_of[name]) - 1):.1f}% |")

    say()
    say("## Options")
    for name, d in OPTIONS:
        say(f"- {name}: {d}")
    say()
    say("## What changes (no estimate computed)")
    say("- Q3 (descriptive rise, deputy fixed effects): under A, the only-XIX deputies enter pre only with the "
        "speeches listed above, from the first weeks of the XIX legislature (new government, confidence debate); "
        "their pre baseline is not a XVIII baseline, and their ramp and late speeches are a large share of the "
        "ramp and late cells. Under B and C, Q3 is the rise for deputies observed speaking in the XVIII.")
    say("- Main test: the deputies with both types in both pre and late are the same in all options, so the "
        "within-deputy contrast that identifies late x prepared most directly does not change; the other deputies "
        "add information through the other coefficients. Derivation-half MDE: "
        + ", ".join(f"{n} {100 * mde[n]:.1f}%" for n, _ in OPTIONS) + f" (threshold {100 * L.THRESHOLD:.0f}%).")
    say("- B vs C: C also removes the XIX pre speeches of the deputies kept in B, so pre is the XVIII only.")
    say("- B and C use speaking as a proxy for sitting: a deputy who sat in the XVIII without a final speech there "
        "is not observable in these data.")
    say.write(OUT)


if __name__ == "__main__":
    main()
