"""Run 1, stage 7: misclassification correction (plan.md Verification item 6 and its amendment of 2 Dec 2026).

Secondary analysis, reported next to the headline, never instead of it.
  a = share truly prepared (Manuel's hand label) among speeches the rule labels prepared; b = the same among those the
  rule labels spontaneous. Corrected = observed late x prepared / (a - b): (i) additive model, exact; (ii) Poisson,
  (exp(b) - 1) / (a - b), approximate (plan.md assumption 3).
  a, b: v1 rule labels used (amendment), v0.2 reported next to them; main model with all three spontaneous strata, the
  model without row 2.7 with a, b without the row-2.7 stratum, in both versions. Set used: combined (part 2 rows
  21-50 + round 2, 80); round 2 alone (50) reported only (plan.md item 6).
  a, b recomputed with the formulas of src/15 and asserted equal to results/07_ab.csv at commit DEBE (rule 22).
Models (src/20 fit, as src/23 run): Poisson B, Poisson B without row 2.7, additive OLS B, additive OLS B without
  row 2.7 (the last one never estimated before). b and SE of the first three checked against results/14 at REF14 and
  results/18 at REF18.
Bootstrap: 2,000 draws; draw j = (labels: random.Random(20595) in src/15's order, combined set, so that the label
  draws are exactly those of results/07_ab.csv; deputies: numpy default_rng(20595), G deputies with replacement from
  the main-model deputies, each copy its own FE; the same deputy draw for the four models). Percentile 95% (linear
  interpolation); draws with a - b <= 0 counted and excluded from the percentiles of the ratio; > 2.5% -> unbounded.
  Failed fits counted and excluded for that model only.
Position on the corrected scale: whether the 95% CI includes 0 only (no 8% comparison: see the text).

Input:  results/12_analysis_test_half.csv (no text); data/derived/speeches.csv and labels/ (hand labels, via src/09,
        src/13: counts only, never text); results/03_hand_label_strata.csv; results/13, 14, 18, 07_ab.csv at commits.
Output: results/19_misclass_correction.md, results/19_bootstrap_draws.csv (rule-15 headers).
Usage:  uv run python src/28_stage7_correction.py --time 5        (timing only, writes nothing)
        uv run python src/28_stage7_correction.py > results/19_misclass_correction_stdout.txt
Never prints speech text, names, headings or question titles.
"""

import collections
import csv
import importlib
import io
import math
import random
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
L = importlib.import_module("20_run1_lib")
h9 = importlib.import_module("09_hand_label_sample")
h13 = importlib.import_module("13_hand_label_round2")

SCRIPT = "src/28_stage7_correction.py"
OUT = L.RESULTS / "19_misclass_correction.md"
DRAWS = L.RESULTS / "19_bootstrap_draws.csv"
T = "late_x_prepared"
DEBE, REF14, REF18, REF13 = "debe707", "a86bb8a", "228c1ae", "136c964"
STRATA = [name for name, _, _ in h9.STRATA]          # row_2.6, row_2.7, other_spontaneous, prepared (src/15 order)
SPONT = {"all three": ["row_2.6", "row_2.7", "other_spontaneous"],
         "without row 2.7": ["row_2.6", "other_spontaneous"]}
VERSIONS = ("v1", "v0.2")
B = 2000
UNBOUNDED_SHARE = 0.025
COMB = "combined (part 2 rows 21-50 + round 2, 80)"
R2 = "round 2 alone (50)"
MODELS = [("Poisson, B", "poisson", False, "all three"),
          ("Poisson, B without row 2.7", "poisson", True, "without row 2.7"),
          ("additive, B", "ols", False, "all three"),
          ("additive, B without row 2.7", "ols", True, "without row 2.7")]

CHOICES = [
    "The additive model without row 2.7 was never estimated before (stage 2 has the Poisson version, stage 6 the "
    "additive main model only); it is fitted here because the correction of the without-row-2.7 test needs an additive "
    "estimate. Same filters as src/23 (B, drop row27 = 1, then the model-sample filters).",
    "Draws with a - b <= 0 are excluded from the percentiles of the corrected ratio (counted and reported); the ratio "
    "is not a correction there.",
    "Two random streams with the same seed number 20595: random.Random for the labels (src/15's stream, so the label "
    "draws equal those behind results/07_ab.csv) and numpy default_rng for the deputies.",
    "One deputy draw is shared by the four models of a bootstrap draw; deputies are drawn from the deputies of the "
    "main B model sample (those of the without-row-2.7 model are a subset); each model then applies its own filters "
    "(row-27 drop, zero-marker filter) to the resampled rows.",
    "Bootstrap fits without SE (b only), IRLS as src/20 (tol 1e-12, max 200 iterations); a fit that does not converge "
    "or whose design is not full rank is counted as failed and excluded for that model only.",
]


def git_show(commit, path):
    return subprocess.run(["git", "show", f"{commit}:{path}"], cwd=L.ROOT, capture_output=True,
                          check=True).stdout.decode()


def pctl(vals, q):
    """Linear interpolation between order statistics (as src/15 pctl and numpy's default)."""
    v = sorted(vals)
    pos = q * (len(v) - 1)
    lo = math.floor(pos)
    hi = min(lo + 1, len(v) - 1)
    return v[lo] + (v[hi] - v[lo]) * (pos - lo)


# ---------------- a, b (formulas of src/15) ----------------
def label_setup(say):
    pool, rule = h9.load(verbose=False)
    part1, part2, round2, info_r2, sizes_full, _, _ = h13.draw_round2(pool, rule)
    p1, p2, info12, sizes9 = h9.draw(pool, rule)
    assert part1 == p1 and part2 == p2 and sizes9 == sizes_full
    stratum = {s: info12[s][0] for s in part1 + part2}
    stratum.update({s: info_r2[s][0] for s in round2})
    by_id = {r["speech_id"]: r for r in pool}

    def in_dom(s):
        return by_id[s]["speech_type"] in ("prepared", "spontaneous")

    with open(L.RESULTS / "03_hand_label_strata.csv", newline="") as f:
        next(f)
        N02 = {r["stratum"]: int(r["pool_size_N_h"]) for r in csv.DictReader(f)}
    assert N02 == sizes_full
    pool_by = collections.defaultdict(list)
    for r in pool:
        pool_by[h9.stratum_of(*rule[r["speech_id"]])].append(r["speech_id"])
    N1 = {h: sum(in_dom(s) for s in pool_by[h]) for h in STRATA}
    manuel = {}
    for path, ids in ((h9.OUT1, part1), (h9.OUT2, part2), (h13.OUT3, round2)):
        rows = h9.read_file(path)
        assert [r["speech_id"] for r in rows] == ids
        for r in rows:
            manuel[r["speech_id"]] = r["label"].strip()
    say(f"Hand labels read (labels/, three files): {len(manuel)} (counts only). Pool sizes v0.2 N_h {N02}; known v1 "
        f"domain sizes {N1}.")
    sets = {COMB: part2[20:] + round2, R2: round2}
    data = {}
    for key, ids in sets.items():
        y = {h: [int(manuel[s] == "prepared") for s in ids if stratum[s] == h] for h in STRATA}
        d = {h: [int(in_dom(s)) for s in ids if stratum[s] == h] for h in STRATA}
        data[key] = (y, d)
        say(f"Set {key}: n_h {[len(y[h]) for h in STRATA]}; Manuel prepared {[sum(y[h]) for h in STRATA]}; in v1 "
            f"domain {[sum(d[h]) for h in STRATA]} (strata {STRATA})")
    return data, N02, N1


def y_v1(yb, db):
    return {h: [y for y, d in zip(yb[h], db[h]) if d] for h in STRATA}


def cells(yb, db, N02, N1, yv1_os=None):
    """(a, b) for version x strata spec; src/15 formulas (the comparison estimator with estimated domain size is not
    computed: it is not used)."""
    yv1 = y_v1(yb, db)
    if yv1_os is not None:
        yv1["other_spontaneous"] = yv1_os
    out = {}
    for spec, sp in SPONT.items():
        a02 = sum(yb["prepared"]) / len(yb["prepared"])
        b02 = sum(N02[h] * sum(yb[h]) / len(yb[h]) for h in sp) / sum(N02[h] for h in sp)
        a1 = sum(yv1["prepared"]) / len(yv1["prepared"])
        b1 = sum(N1[h] * sum(yv1[h]) / len(yv1[h]) for h in sp) / sum(N1[h] for h in sp)
        assert a1 == a02
        out[("v0.2", spec)] = (a02, b02)
        out[("v1", spec)] = (a1, b1)
    return out


def label_draws(y_all, d_all, N02, N1):
    """The B label draws of src/15 for one set: random.Random(20595), strata in src/15 order, then the v1
    other-spontaneous post-stratum."""
    rng = random.Random(L.SEED)
    os_dom = y_v1(y_all, d_all)["other_spontaneous"]
    out = []
    for _ in range(B):
        yb, db = {}, {}
        for h in STRATA:
            n = len(y_all[h])
            idx = rng.choices(range(n), k=n)
            yb[h] = [y_all[h][i] for i in idx]
            db[h] = [d_all[h][i] for i in idx]
        idx = rng.choices(range(len(os_dom)), k=len(os_dom))
        out.append(cells(yb, db, N02, N1, [os_dom[i] for i in idx]))
    return out


# ---------------- models ----------------
def zero_filter(rows):
    tot = collections.Counter()
    for r in rows:
        tot[r["dep"]] += r["marker_count"]
    return [r for r in rows if tot[r["dep"]] > 0]


def model_rows(main_rows, drop27):
    """Rows of a model from the main-model rows: drop row 2.7 if asked, then the zero-marker filter (the type filter
    is already applied). Equal to src/23's pipeline (asserted on the original sample)."""
    rows = [r for r in main_rows if not (drop27 and r["row27"])]
    return zero_filter(rows) if drop27 else rows


def fit_b(rows, family):
    try:
        res = L.fit(rows, L.MAIN_TERMS, L.main_x, family, with_se=False)
    except (AssertionError, np.linalg.LinAlgError):
        return None
    if not res["converged"]:
        return None
    return float(res["b"][res["terms"].index(T)])


def deputy_resample(by_dep, deps, rng):
    idx = rng.integers(0, len(deps), len(deps))
    rows = []
    for k, i in enumerate(idx):
        for r in by_dep[deps[i]]:
            c = dict(r)
            c["dep"] = f"{deps[i]}#{k}"
            rows.append(c)
    return rows


def one_draw(by_dep, deps, rng):
    main = deputy_resample(by_dep, deps, rng)
    out = []
    for _, fam, drop27, _ in MODELS:
        out.append(fit_b(model_rows(main, drop27), fam))
    return out


def corrected(model_family, beta, a, b):
    eff = math.exp(beta) - 1 if model_family == "poisson" else beta
    return eff / (a - b)


def fmt(fam, x):
    return f"{100 * x:.1f}%" if fam == "poisson" else f"{x:.3f}"


def main():
    timing = "--time" in sys.argv
    say = L.Out(SCRIPT)
    say("Run 1, stage 7: misclassification correction (plan.md Verification item 6 and its amendment). SECONDARY "
        "analysis, next to the headline, never instead of it. Test half, main sample B. We measure language, not AI "
        "use.")

    # ---- a, b ----
    say()
    say("## 1. a and b (hand labels, derivation half, pre period)")
    data, N02, N1 = label_setup(say)
    point_ab = {key: cells(*data[key], N02, N1) for key in data}
    ref = list(csv.DictReader(io.StringIO("\n".join(git_show(DEBE, "results/07_ab.csv").splitlines()[1:]))))
    nchk = 0
    for key in data:
        for (v, spec), (a, b) in point_ab[key].items():
            r = [x for x in ref if x["set"] == key and x["label_version"] == v and x["spontaneous_strata"] == spec]
            assert len(r) == 1
            assert (f"{a:.4f}", f"{b:.4f}", f"{a - b:.4f}") == (r[0]["a"], r[0]["b"], r[0]["a_minus_b"]), (key, v, spec)
            nchk += 1
    say(f"a, b, a - b recomputed here equal results/07_ab.csv at {DEBE} (4 decimals): True ({nchk} cells, run).")
    say("| set | label version | spontaneous strata | a | b | a - b | role |")
    say("|---|---|---|---|---|---|---|")
    for key in (COMB, R2):
        for spec in SPONT:
            for v in VERSIONS:
                a, b = point_ab[key][(v, spec)]
                role = ("used for the correction" if key == COMB and v == "v1" else
                        "reported next to v1" if key == COMB else "reported only (plan.md item 6), not used")
                say(f"| {key} | {v} | {spec} | {a:.4f} | {b:.4f} | {a - b:.4f} | {role} |")

    # ---- models ----
    say()
    say("## 2. The four models (late x prepared, observed)")
    rows = L.read_analysis()
    say(f"Read {L.ANALYSIS.relative_to(L.ROOT)}: {len(rows)} rows")
    rB = L.restrict(rows, say, "B")
    main_rows = L.model_sample(rB, say, "B")
    n0 = len(rB)
    r27 = [r for r in rB if not r["row27"]]
    say(f"[B without row 2.7] drop speeches labelled by codebook row 2.7: {n0} -> {len(r27)} speeches")
    r27 = L.model_sample(r27, say, "B without row 2.7")
    assert [r["row"] for r in model_rows(main_rows, True)] == [r["row"] for r in r27]
    say("Without-row-2.7 rows rebuilt from the main-model rows equal the direct pipeline (as src/23): True (run).")
    obs = {}
    say("| model | N | deputies | b | SE, G/(G-1) | 95% CI (z) of b | converged |")
    say("|---|---|---|---|---|---|---|")
    for name, fam, drop27, _ in MODELS:
        mr = r27 if drop27 else main_rows
        res = L.fit(mr, L.MAIN_TERMS, L.main_x, fam)
        b, se, lo, hi, _ = L.coef(res, T)
        obs[name] = (b, se, res)
        say(f"| {name} | {res['N']} | {res['G']} | {b:.4f} | {se:.4f} | {lo:.4f} to {hi:.4f} | {res['converged']} |")
    r14 = git_show(REF14, "results/14_main_test.md").splitlines()
    r18 = git_show(REF18, "results/18_additive_prediction.md").splitlines()

    def row_after(lines, head):
        i = next(j for j, x in enumerate(lines) if x.startswith(head))
        return next(x for x in lines[i:] if x.startswith(f"| {T} |")).split("|")

    rep = []
    for name, lines, head, nd in (("Poisson, B", r14, "## 1. Main sample B", 4),
                                  ("Poisson, B without row 2.7", r14, "## 2. Main sample B without", 4),
                                  ("additive, B", r18, "## 1. Additive main test", 3)):
        rr = row_after(lines, head)
        b, se, _ = obs[name]
        eq = f"{b:.{nd}f}" == rr[2].strip() and f"{se:.{nd}f}" == rr[3].strip()
        assert eq, name
        rep.append(name)
    say(f"Reproducibility (run): b and SE equal results/14 at {REF14} (Poisson, 4 decimals) and results/18 at {REF18} "
        f"(additive B, 3 decimals): True for {', '.join(rep)}. The additive model without row 2.7 is new.")

    # ---- composition ----
    say()
    say("## 3. Composition of the B model sample by period (for the time-stability limit)")
    say("| period | speeches | row27 = 1 | share row27 | to_verify = 1 | share to_verify |")
    say("|---|---|---|---|---|---|")
    for p in L.PERIODS:
        s = [r for r in main_rows if r["period"] == p]
        n27 = sum(1 for r in s if r["row27"])
        ntv = sum(1 for r in s if r["to_verify"])
        say(f"| {p} | {len(s)} | {n27} | {n27 / len(s):.3f} | {ntv} | {ntv / len(s):.3f} |")
    say("| period | spontaneous speeches | row27 = 1 among them | share |")
    say("|---|---|---|---|")
    for p in L.PERIODS:
        s = [r for r in main_rows if r["period"] == p and r["speech_type"] == "spontaneous"]
        n27 = sum(1 for r in s if r["row27"])
        say(f"| {p} | {len(s)} | {n27} | {n27 / len(s):.3f} |")

    # ---- bootstrap setup ----
    by_dep = collections.defaultdict(list)
    for r in main_rows:
        by_dep[r["dep"]].append(r)
    deps = sorted(by_dep)
    lab = label_draws(*data[COMB], N02, N1)
    ref_le0 = {(r["label_version"], r["spontaneous_strata"]): int(r["boot_draws_a_minus_b_le_0"]) for r in ref
               if r["set"] == COMB and r["label_version"] in VERSIONS}
    mine_le0 = {c: sum(1 for d in lab if d[c][0] - d[c][1] <= 0) for c in ref_le0}
    assert mine_le0 == ref_le0, (mine_le0, ref_le0)
    rng = np.random.default_rng(L.SEED)

    if timing:
        n = int(sys.argv[sys.argv.index("--time") + 1])
        t0 = time.perf_counter()
        for _ in range(n):
            one_draw(by_dep, deps, rng)
        dt = (time.perf_counter() - t0) / n
        print(f"TIMING: {n} draws, {dt:.2f} s per draw (4 fits); projected {B} draws: {dt * B / 60:.1f} min. "
              f"Nothing written.")
        return

    # ---- bootstrap ----
    say()
    say("## 4. Bootstrap (2,000 draws)")
    say(f"Label draws (random.Random({L.SEED}), src/15 order, combined set): draws with a - b <= 0 equal "
        f"results/07_ab.csv at {DEBE}: True ({mine_le0}) (run).")
    say(f"Deputy draws: numpy default_rng({L.SEED}), {len(deps)} deputies with replacement from the main B model "
        f"sample, one draw shared by the four models.")
    betas = []
    t0 = time.perf_counter()
    for j in range(B):
        betas.append(one_draw(by_dep, deps, rng))
        if (j + 1) % 100 == 0:
            print(f"  progress: {j + 1}/{B} draws, {time.perf_counter() - t0:.0f} s", flush=True)
    keys = [(v, spec) for spec in SPONT for v in VERSIONS]
    with open(DRAWS, "w", newline="") as f:
        f.write(L.header(SCRIPT) + "\n")
        w = csv.writer(f)
        w.writerow(["draw"] + [f"{x}_{v}_{spec.replace(' ', '_')}" for v, spec in keys for x in ("a", "b")]
                   + [f"beta_{n.replace(', ', '_').replace(' ', '_')}" for n, _, _, _ in MODELS])
        for j in range(B):
            w.writerow([j + 1] + [f"{lab[j][c][i]:.10f}" for c in keys for i in (0, 1)]
                       + ["" if x is None else f"{x:.10f}" for x in betas[j]])

    # ---- corrections ----
    say()
    say("## 5. Corrected late x prepared (SECONDARY; the headline of results/14 does not change)")
    say("Poisson: corrected proportional change = (exp(b) - 1) / (a - b), approximate. Additive: b / (a - b), per "
        "1,000 tokens, exact under assumptions (1) and (2).")
    say("| model | label version | observed | a - b | corrected | 95% bootstrap CI (percentile) | draws a - b <= 0 | "
        "failed fits | draws used | CI includes 0 |")
    say("|---|---|---|---|---|---|---|---|---|---|")
    summary = []
    for m, (name, fam, _, spec) in enumerate(MODELS):
        b_obs = obs[name][0]
        for v in VERSIONS:
            a, bb = point_ab[COMB][(v, spec)]
            corr = corrected(fam, b_obs, a, bb)
            le0 = sum(1 for d in lab if d[(v, spec)][0] - d[(v, spec)][1] <= 0)
            failed = sum(1 for x in betas if x[m] is None)
            vals = [corrected(fam, betas[j][m], *lab[j][(v, spec)]) for j in range(B)
                    if betas[j][m] is not None and lab[j][(v, spec)][0] - lab[j][(v, spec)][1] > 0]
            if le0 / B > UNBOUNDED_SHARE:
                ci, inc0 = "unbounded (> 2.5% of draws with a - b <= 0)", "unbounded"
            else:
                lo, hi = pctl(vals, 0.025), pctl(vals, 0.975)
                ci, inc0 = f"{fmt(fam, lo)} to {fmt(fam, hi)}", str(lo <= 0 <= hi)
            observed = fmt(fam, math.exp(b_obs) - 1 if fam == "poisson" else b_obs)
            say(f"| {name} | {v} | {observed} | {a - bb:.4f} | {fmt(fam, corr)} | {ci} | {le0} | {failed} | "
                f"{len(vals)} | {inc0} |")
            summary.append((name, v, fmt(fam, corr), ci, inc0))
    say("Used for the correction: v1 (amendment of 2 Dec 2026); v0.2 as pre-registered, alongside.")
    say("Position: read from the 95% CI only, and only with respect to 0 (AGENTS.md rule 25). No comparison with the "
        "8% threshold on the corrected scale: plan.md set the threshold at 8%, below 10%, precisely to allow for the "
        "dilution from imperfect labels (plan.md cites a - b = 0.39 from results/07_ab.csv: v1, all three strata, "
        "row 1 of the table in section 1); comparing a corrected estimate with 8% would count the "
        "dilution twice.")

    # ---- assumptions and limits ----
    r13 = git_show(REF13, "results/13_descriptive.md").splitlines()
    pre = {t: next(x for x in r13 if x.startswith(f"| pre | {t} |")).split("|") for t in L.TYPES}
    say()
    say("## 6. Assumptions (plan.md item 6) and limits")
    say("(1) the rule's errors are unrelated to the marker words; (2) any LLM effect is only in truly prepared "
        "speeches; (3) for the Poisson estimate the correction holds only approximately: it needs a small effect and "
        "similar baseline marker rates in truly prepared and other speeches.")
    say(f"Next to (3): raw pre rates by rule type, test half, B (results/13_descriptive.md at {REF13}, no model): "
        f"pooled {pre['prepared'][7].strip()} prepared vs {pre['spontaneous'][7].strip()} spontaneous; mean of "
        f"speech rates {pre['prepared'][8].strip()} vs {pre['spontaneous'][8].strip()} (per 1,000 tokens). These are "
        "rule types, not true types.")
    say("Limit: a and b come from pre-period speeches of the derivation half; they are applied to the late-vs-pre "
        "change of the test half. The correction assumes that the rule's error rates do not change over time. Section "
        "3 shows the shares of row-2.7 and to_verify speeches by period in the B model sample: if the mix of codebook "
        "rows changes, the error rates may change too.")
    say("Limit: in v1 the other-spontaneous part of b rests on one labelled speech (domain of 5 in the pool), weighted "
        "with the known domain size (plan.md amendment).")
    say("No causal claim: a corrected estimate re-scales the observed difference under assumptions (1)-(3); it does "
        "not identify a cause. We measure language, not AI use.")
    say()
    say("Choices plan.md does not cover (listed for Manuel)")
    for c in CHOICES:
        say(f"- {c}")
    say.write(OUT)
    print(f"Bootstrap time (stdout only, not in the results file): {time.perf_counter() - t0:.0f} s.")


if __name__ == "__main__":
    main()
