"""Codebook version 1: agreement with Manuel's hand labels on the v1 domain, and a, b, a - b for the
misclassification correction (plan.md Verification item 6, with the amendment of 2 Dec 2026; AGENTS.md rule 21).

Input:  data/derived/speeches.csv (version 1 build; via src/09 load())
        labels/hand_labels_50.csv, labels/hand_labels_50_part2.csv, labels/hand_labels_round2.csv (Manuel's labels;
            read as stored, never written; the review decisions of labels/disagreements_review.csv are not applied)
        results/03_hand_label_strata.csv (pre-registered N_h), results/06_label_changes_hand_label_sets.csv
            (v1 domain counts from src/14, which compares with an independent v0.2 build: the check of this script)
        results/04_hand_label_agreement.csv (cross-check: per-stratum agreement where v1 = v0.2)
Output: results/07_v1_agreement.csv         agreement of v1 on its domain (prepared or spontaneous under v1):
                                            A1 first round (100 labels), A2 round 2 (50 labels); never pooled
        results/07_v1_agreement_counts.csv  whole sample, counts only: v0.2 stratum x v1 rule label x Manuel label
        results/07_ab.csv                   a, b, a - b: version {v1, v0.2} x set {combined, round 2} x
                                            spontaneous strata {all three, without row 2.7}; plus comparison rows
        results/07_ab_strata.csv            per cell and stratum: N used, FPC frame, n, Manuel prepared, share
        results/07_ab_report.md             tables and flags; every number from the four CSVs above
        stdout: counts only (results/07_ab_stdout.txt)

Strata (Manuel's review of the plan, 2 Dec 2026):
  v0.2: the pre-registered strata, N_h = 538 / 378 / 114 / 1674 (row 2.6 / row 2.7 / other spontaneous / prepared).
  v1:   post-stratification with the KNOWN v1 domain sizes 538 / 378 / 5 / 1674. The domain is a deterministic
        function of the rule, known for every pool speech; it is not estimated. With 1 labelled speech in the v1
        other-spontaneous post-stratum its variance cannot be estimated (term set to 0, flagged).
  Comparison only: v1 domain estimator with ESTIMATED domain size (v0.2 N_h, all n_h units, domain indicator,
        linearised variance). Shown to make the gap with the known size visible; not used.
Agreement: Manuel's label equals the rule label; his other.unclear is disagreement (as src/10).
a, b: y = 1 if Manuel says prepared (other.unclear, procedural, spontaneous = 0). a = prepared stratum mean;
  b = N-weighted mean of the spontaneous strata means. Sets: combined = rows 21-50 of part 2 + round 2;
  round 2 alone. The first 70 labels are not used for a and b (pre-registered).
Variance: stratified, Var = sum (N_h/N)^2 (1 - n_h/F_h) p_h (1 - p_h) / (n_h - 1); 95% normal interval, not
  clipped. Weights use the full N_h (target: the full pool, pre-registered). FPC frame F_h = the pool the set was
  drawn from: first round = full pool; round 2 = pool minus the 100; combined = pool minus the first 70 (given the
  per-stratum counts, the 80 are a simple random sample within stratum of that remainder).
Bootstrap: 2,000 draws, random.Random(20595) per set, percentile 95% (linear interpolation). Each draw resamples
  with replacement within row 2.6, row 2.7, other spontaneous (all v0.2 units), prepared, in 09's order, then the
  v1 other-spontaneous post-stratum from its in-domain units. Rows 2.6, 2.7 and prepared are shared by v1 and v0.2,
  so the versions are paired. Draws with a - b <= 0 are counted; above 2.5% the correction interval is unbounded.
  This is the label half of the pre-registered bootstrap; the deputy half needs the regression (not done here).

Never prints speech text, names, headings or question titles.
"""

import collections
import csv
import importlib
import math
import random
import sys
from pathlib import Path

csv.field_size_limit(10**9)
sys.path.insert(0, str(Path(__file__).resolve().parent))
h9 = importlib.import_module("09_hand_label_sample")
h13 = importlib.import_module("13_hand_label_round2")

ROOT = h9.ROOT
RESULTS = h9.RESULTS
HEADER = ("# tool: Claude Code on the web (CLI 2.1.334); model: claude-opus-5-5 "
          "(configured and last served, per get_session; effort high); script: src/15_codebook_v1_ab.py")
LABELS4 = ["prepared", "spontaneous", "procedural", "other.unclear"]
STRATA = [name for name, _, _ in h9.STRATA]  # row_2.6, row_2.7, other_spontaneous, prepared
SPONT = {"all three": ["row_2.6", "row_2.7", "other_spontaneous"],
         "without row 2.7": ["row_2.6", "other_spontaneous"]}
Z = 1.96
B = 2000
SEED = 20595
UNBOUNDED_SHARE = 0.025


def f3(x):
    return "" if x is None else f"{x:.3f}"


def f4(x):
    return "" if x is None else f"{x:.4f}"


def wilson(x, n, z=Z):
    p = x / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return c - h, c + h


def pctl(vals, q):
    """Percentile with linear interpolation between order statistics (numpy's default)."""
    v = sorted(vals)
    pos = q * (len(v) - 1)
    lo = math.floor(pos)
    hi = min(lo + 1, len(v) - 1)
    return v[lo] + (v[hi] - v[lo]) * (pos - lo)


def strat(ys_by, N, F, strata):
    """Stratified mean of 0/1 outcomes. ys_by[h] = list of 0/1; N[h] weights; F[h] FPC frames.

    Returns (estimate, variance, [strata whose variance is not estimable: n_h == 1])."""
    Ntot = sum(N[h] for h in strata)
    est, var, noest = 0.0, 0.0, []
    for h in strata:
        y = ys_by[h]
        n = len(y)
        assert n >= 1, f"empty stratum {h}"
        p = sum(y) / n
        est += N[h] / Ntot * p
        if n == 1:
            noest.append(h)
        else:
            var += (N[h] / Ntot) ** 2 * (1 - n / F[h]) * p * (1 - p) / (n - 1)
    return est, var, noest


def domain_est(ys_by, dom_by, N, F, strata):
    """Domain mean with ESTIMATED domain size (comparison only): weights N_h / n_h over all n_h units,
    domain indicator d; linearised variance with FPC. Returns (estimate, variance, estimated domain sizes)."""
    num = sum(N[h] / len(ys_by[h]) * sum(y for y, d in zip(ys_by[h], dom_by[h]) if d) for h in strata)
    den = sum(N[h] / len(ys_by[h]) * sum(dom_by[h]) for h in strata)
    est = num / den
    var = 0.0
    for h in strata:
        n = len(ys_by[h])
        z = [d * (y - est) / den for y, d in zip(ys_by[h], dom_by[h])]
        zb = sum(z) / n
        s2 = sum((zi - zb) ** 2 for zi in z) / (n - 1) if n > 1 else 0.0
        var += N[h] ** 2 * (1 - n / F[h]) * s2 / n
    size = {h: N[h] * sum(dom_by[h]) / len(ys_by[h]) for h in strata}
    return est, var, size


def write_csv(path, rows, fields):
    with open(path, "w", newline="") as f:
        f.write(HEADER + "\n")
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def read_results(name):
    with open(RESULTS / name, newline="") as f:
        next(f)
        return list(csv.DictReader(f))


def main():
    print(HEADER + " (stdout)")
    pool, rule = h9.load()
    part1, part2, round2, info_r2, sizes_full, sizes_left, quotas = h13.draw_round2(pool, rule)
    p1, p2, info12, sizes9 = h9.draw(pool, rule)
    assert part1 == p1 and part2 == p2 and sizes9 == sizes_full
    stratum = {s: info12[s][0] for s in part1 + part2}
    stratum.update({s: info_r2[s][0] for s in round2})
    v02_label = {s: ("prepared" if stratum[s] == "prepared" else "spontaneous") for s in stratum}
    by_id = {r["speech_id"]: r for r in pool}
    v1_label = {s: by_id[s]["speech_type"] for s in stratum}  # frozen v1 rule label, as built by src/07
    assert set(v1_label.values()) <= {"prepared", "spontaneous", "other.unclear"}

    # ---- pre-registered N_h ----
    N02 = {r["stratum"]: int(r["pool_size_N_h"]) for r in read_results("03_hand_label_strata.csv")}
    assert N02 == sizes_full, "N_h differ from results/03_hand_label_strata.csv"
    print(f"Pre-registered N_h equal results/03_hand_label_strata.csv: True ({N02})")

    # ---- known v1 domain sizes, checked against src/14's file (independent v0.2 build) ----
    s14 = read_results("06_label_changes_hand_label_sets.csv")
    in_dom = lambda s: by_id[s]["speech_type"] in ("prepared", "spontaneous")  # noqa: E731
    pool_by = collections.defaultdict(list)
    for r in pool:
        pool_by[h9.stratum_of(*rule[r["speech_id"]])].append(r["speech_id"])
    N1 = {h: sum(in_dom(s) for s in pool_by[h]) for h in STRATA}
    sets14 = {"pool (derivation, pre, >= 150 tokens, v0.2 prepared or spontaneous)": [s for h in STRATA
                                                                                     for s in pool_by[h]],
              "part 1 (speeches 1-50)": part1, "part 2 rows 1-20 (speeches 51-70)": part2[:20],
              "part 2 rows 21-50 (speeches 71-100)": part2[20:], "round 2 (50)": round2}
    print("Check against results/06_label_changes_hand_label_sets.csv (v1 domain = n - n_other_unclear_in_v1):")
    for r in s14:
        ids = [s for s in sets14[r["set"]] if h9.stratum_of(*rule[s]) == r["stratum_v02"]]
        mine_n, mine_out = len(ids), sum(not in_dom(s) for s in ids)
        ok = mine_n == int(r["n_speeches"]) and mine_out == int(r["n_other_unclear_in_v1"])
        print(f"  {r['set'][:36]:36s} {r['stratum_v02']:18s} n {mine_n:4d}  in v1 domain {mine_n - mine_out:4d}  "
              f"equal: {ok}")
        assert ok
    assert N1 == {h: int(r["n_speeches"]) - int(r["n_other_unclear_in_v1"]) for r in s14
                  if r["set"].startswith("pool") for h in [r["stratum_v02"]]}
    print(f"Known v1 domain sizes (post-strata): {N1}")
    # v1 differs from v0.2 only by dropping speeches: inside the domain the two labels are identical
    assert all(v1_label[s] == v02_label[s] for s in stratum if in_dom(s))

    # ---- Manuel's labels ----
    manuel = {}
    for path, ids in ((h9.OUT1, part1), (h9.OUT2, part2), (h13.OUT3, round2)):
        rows = h9.read_file(path)
        assert [r["speech_id"] for r in rows] == ids
        for r in rows:
            manuel[r["speech_id"]] = r["label"].strip()
        print(f"Read {path.relative_to(ROOT)}: {len(rows)} rows; speech_id order equals the draw: True")
    assert all(v in LABELS4 for v in manuel.values()) and len(manuel) == 150

    # ---- FPC frames ----
    def frame(prior_ids, version):
        """Pool speeches of each stratum not yet labelled when the set was drawn (v1: domain only)."""
        prior = set(prior_ids)
        out = {}
        for h in STRATA:
            ids = [s for s in pool_by[h] if s not in prior and (version == "v0.2" or in_dom(s))]
            out[h] = len(ids)
        return out

    sets = {"first round (100)": (part1 + part2, []),
            "combined (part 2 rows 21-50 + round 2, 80)": (part2[20:] + round2, part1 + part2[:20]),
            "round 2 alone (50)": (round2, part1 + part2)}
    FR = {(k, v): frame(prior, v) for k, (_, prior) in sets.items() for v in ("v1", "v0.2")}
    for k in sets:
        print(f"FPC frame, {k}: v0.2 {FR[(k, 'v0.2')]}; v1 {FR[(k, 'v1')]}")

    # ================= Part A: agreement of v1 on its domain =================
    agree_rows, count_rows = [], []
    for part_name, key, flag in (
            ("A1", "first round (100)",
             "OPTIMISTIC (AGENTS.md rule 21): the v1 change was decided on these labels; also mixes the two "
             "labelling regimes of the first round (results/04_label_drift.md)"),
            ("A2", "round 2 alone (50)",
             "not used to decide the change (rule 21: not flagged optimistic); caveats: criterion 'delivery', "
             "not the round-1 criterion; Manuel already knew these labels on 2 Dec 2026 when he decided the "
             "change; not a test of the change (1 rule label changes)")):
        ids = sets[key][0]
        dom = [s for s in ids if in_dom(s)]
        print(f"{part_name} {key}: restrict to the v1 domain (v1 labels prepared or spontaneous): "
              f"{len(ids)} -> {len(dom)}")
        ys = {h: [int(manuel[s] == v1_label[s]) for s in dom if stratum[s] == h] for h in STRATA}
        F = FR[(key, "v1")]
        for h in STRATA:
            y = ys[h]
            lo, hi = wilson(sum(y), len(y))
            agree_rows.append({"part": part_name, "set": key, "level": "stratum (v1 post-stratum)", "group": h,
                               "v1_rule_label": "prepared" if h == "prepared" else "spontaneous",
                               "n_in_domain": len(y), "n_agree": sum(y), "agreement": f3(sum(y) / len(y)),
                               "ci95_low": f3(lo), "ci95_high": f3(hi), "ci_method": "Wilson",
                               "N_known_v1": N1[h], "fpc_frame": F[h], "flag": flag})
            print(f"  {h}: in domain {len(y)}, agree {sum(y)}")
        for grp, strata in (("v1 rule label prepared", ["prepared"]),
                            ("v1 rule label spontaneous", SPONT["all three"]),
                            ("overall (v1 domain)", STRATA)):
            est, var, noest = strat(ys, N1, F, strata)
            se = math.sqrt(var)
            note = (f"; variance not estimable (n = 1) in: {', '.join(noest)}" if noest else "")
            agree_rows.append({"part": part_name, "set": key, "level": "reweighted, known v1 domain sizes",
                               "group": grp, "v1_rule_label": "",
                               "n_in_domain": sum(len(ys[h]) for h in strata),
                               "n_agree": sum(sum(ys[h]) for h in strata), "agreement": f3(est),
                               "ci95_low": f3(est - Z * se), "ci95_high": f3(est + Z * se),
                               "ci_method": f"stratified normal, FPC; SE = {se:.4f}{note}",
                               "N_known_v1": sum(N1[h] for h in strata), "fpc_frame": sum(F[h] for h in strata),
                               "flag": flag})
            print(f"  {grp}: {f3(est)} (SE {se:.4f}){note}")
        # whole sample: counts only
        cnt = collections.Counter((stratum[s], v1_label[s], manuel[s]) for s in ids)
        for h in STRATA:
            for rl in ("prepared", "spontaneous", "other.unclear"):
                for ml in LABELS4:
                    if cnt[(h, rl, ml)]:
                        count_rows.append({"set": key, "v02_stratum": h, "v1_rule_label": rl, "manuel_label": ml,
                                           "n_speeches": cnt[(h, rl, ml)]})
        assert sum(c["n_speeches"] for c in count_rows if c["set"] == key) == len(ids)
    # cross-check: in rows 2.6, 2.7 and prepared the first-round v1 agreement equals src/10's (labels identical)
    a10 = {r["group"]: (int(r["n_sampled"]), int(r["n_agree"])) for r in read_results("04_hand_label_agreement.csv")
           if r["level"] == "stratum"}
    for r in agree_rows:
        if r["part"] == "A1" and r["level"].startswith("stratum") and r["group"] != "other_spontaneous":
            assert (r["n_in_domain"], r["n_agree"]) == a10[r["group"]]
    print("Cross-check: A1 rows 2.6, 2.7, prepared equal results/04_hand_label_agreement.csv: True")
    write_csv(RESULTS / "07_v1_agreement.csv", agree_rows, list(agree_rows[0]))
    write_csv(RESULTS / "07_v1_agreement_counts.csv", count_rows, list(count_rows[0]))

    # ================= Part B: a, b, a - b =================
    ab_rows, strata_rows = [], []
    for key in ("combined (part 2 rows 21-50 + round 2, 80)", "round 2 alone (50)"):
        ids = sets[key][0]
        y_all = {h: [int(manuel[s] == "prepared") for s in ids if stratum[s] == h] for h in STRATA}
        d_all = {h: [int(in_dom(s)) for s in ids if stratum[s] == h] for h in STRATA}
        print(f"Part B, {key}: n_h = {[len(y_all[h]) for h in STRATA]}; Manuel prepared = "
              f"{[sum(y_all[h]) for h in STRATA]}; v1 domain = {[sum(d_all[h]) for h in STRATA]}")

        def y_v1(yb, db):
            return {h: [y for y, d in zip(yb[h], db[h]) if d] for h in STRATA}

        def cells(yb, db, yv1_os=None):
            """All estimates for one (re)sample. yv1_os replaces the v1 other-spontaneous post-stratum."""
            yv1 = y_v1(yb, db)
            if yv1_os is not None:
                yv1["other_spontaneous"] = yv1_os
            out = {}
            for spec, sp in SPONT.items():
                a02 = sum(yb["prepared"]) / len(yb["prepared"])
                b02 = sum(N02[h] * sum(yb[h]) / len(yb[h]) for h in sp) / sum(N02[h] for h in sp)
                a1 = sum(yv1["prepared"]) / len(yv1["prepared"])
                b1 = sum(N1[h] * sum(yv1[h]) / len(yv1[h]) for h in sp) / sum(N1[h] for h in sp)
                num = sum(N02[h] / len(yb[h]) * sum(y for y, d in zip(yb[h], db[h]) if d) for h in sp)
                den = sum(N02[h] / len(yb[h]) * sum(db[h]) for h in sp)
                assert a1 == a02
                out[("v0.2", spec)] = (a02, b02)
                out[("v1", spec)] = (a1, b1)
                out[("v1, comparison: estimated domain size", spec)] = (a1, num / den)
            return out

        point = cells(y_all, d_all)
        # bootstrap
        rng = random.Random(SEED)
        draws = collections.defaultdict(list)
        os_dom = y_v1(y_all, d_all)["other_spontaneous"]
        for _ in range(B):
            yb, db = {}, {}
            for h in STRATA:
                n = len(y_all[h])
                idx = rng.choices(range(n), k=n)
                yb[h] = [y_all[h][i] for i in idx]
                db[h] = [d_all[h][i] for i in idx]
            idx = rng.choices(range(len(os_dom)), k=len(os_dom))
            for c, (a, b) in cells(yb, db, [os_dom[i] for i in idx]).items():
                draws[c].append((a, b))

        for (version, spec), (a, b) in point.items():
            sp = SPONT[spec]
            comp = version.startswith("v1, comparison")
            vkey = "v0.2" if version == "v0.2" else "v1"
            F = FR[(key, vkey)]
            Fa = FR[(key, "v0.2")]
            ya = {"prepared": y_all["prepared"]}
            _, va, _ = strat(ya, N02, Fa, ["prepared"])
            if version == "v0.2":
                _, vb, noest = strat(y_all, N02, F, sp)
                Nused = {h: N02[h] for h in sp}
            elif not comp:
                _, vb, noest = strat(y_v1(y_all, d_all), N1, F, sp)
                Nused = {h: N1[h] for h in sp}
            else:
                _, vb, size = domain_est(y_all, d_all, N02, FR[(key, "v0.2")], sp)
                noest = []
                Nused = {h: round(size[h], 1) for h in sp}
            se_a, se_b, se_d = math.sqrt(va), math.sqrt(vb), math.sqrt(va + vb)
            dr = draws[(version, spec)]
            bs_a = [x[0] for x in dr]
            bs_b = [x[1] for x in dr]
            bs_d = [x[0] - x[1] for x in dr]
            k_le0 = sum(d <= 0 for d in bs_d)
            role = {"v1": "used for the correction (amendment of 2 Dec 2026)",
                    "v0.2": "as pre-registered, reported next to v1"}.get(version, "comparison only, not used")
            ab_rows.append({
                "set": key, "label_version": version, "role": role, "spontaneous_strata": spec,
                "a": f4(a), "b": f4(b), "a_minus_b": f4(a - b),
                "se_a": f4(se_a), "se_b": f4(se_b), "se_a_minus_b": f4(se_d),
                "normal95_a_minus_b": f"{f3(a - b - Z * se_d)} to {f3(a - b + Z * se_d)}",
                "boot95_a": f"{f3(pctl(bs_a, .025))} to {f3(pctl(bs_a, .975))}",
                "boot95_b": f"{f3(pctl(bs_b, .025))} to {f3(pctl(bs_b, .975))}",
                "boot95_a_minus_b": f"{f3(pctl(bs_d, .025))} to {f3(pctl(bs_d, .975))}",
                "boot_draws": B, "boot_draws_a_minus_b_le_0": k_le0,
                "boot_share_le_0": f4(k_le0 / B),
                "correction_interval": "unbounded (> 2.5% of draws with a - b <= 0)" if k_le0 / B > UNBOUNDED_SHARE
                else "bounded (<= 2.5% of draws with a - b <= 0)",
                "N_b_strata": "; ".join(f"{h} {Nused[h]}" for h in sp),
                "variance_not_estimable": ", ".join(noest) if noest else "",
            })
            print(f"  {version:40s} {spec:16s} a {a:.4f} b {b:.4f} a-b {a - b:.4f} (SE {se_d:.4f}); "
                  f"boot a-b <= 0: {k_le0}/{B}" + (f"; variance not estimable: {noest}" if noest else ""))
            if comp:
                continue
            yy = y_all if version == "v0.2" else y_v1(y_all, d_all)
            NN = N02 if version == "v0.2" else N1
            for h in STRATA:
                if h != "prepared" and h not in sp:
                    continue
                n = len(yy[h])
                wt = NN[h] / sum(NN[g] for g in sp) if h != "prepared" else 1.0
                strata_rows.append({"set": key, "label_version": version, "spontaneous_strata": spec,
                                    "stratum": h, "enters": "a" if h == "prepared" else "b",
                                    "N_used": NN[h], "fpc_frame": (Fa if h == "prepared" else F)[h],
                                    "n_labelled": n, "n_manuel_prepared": sum(yy[h]),
                                    "share_manuel_prepared": f4(sum(yy[h]) / n), "weight_in_a_or_b": f4(wt)})
    write_csv(RESULTS / "07_ab.csv", ab_rows, list(ab_rows[0]))
    write_csv(RESULTS / "07_ab_strata.csv", strata_rows, list(strata_rows[0]))
    report(agree_rows, count_rows, ab_rows, strata_rows, N02, N1)
    print("Wrote results/07_v1_agreement.csv, 07_v1_agreement_counts.csv, 07_ab.csv, 07_ab_strata.csv, "
          "07_ab_report.md")
    return 0


def report(agree_rows, count_rows, ab_rows, strata_rows, N02, N1):
    L = [HEADER.replace("# ", "<!-- ", 1) + " -->", "",
         "# Codebook version 1: agreement on its domain, and a, b for the correction", "",
         "Sources: `results/07_v1_agreement.csv`, `results/07_v1_agreement_counts.csv`, `results/07_ab.csv`, "
         "`results/07_ab_strata.csv`, all written by `src/15_codebook_v1_ab.py`. We measure the rule's labels "
         "against Manuel's hand labels; nothing here says how any speech was written.", "",
         f"Strata. v0.2: pre-registered N_h {N02}. v1: post-stratification with the known v1 domain sizes "
         f"{N1} (the domain is a deterministic function of the rule; it is not estimated).", "",
         "## Part A. Agreement of v1 on its domain (speeches v1 labels prepared or spontaneous)", "",
         "Manuel's other.unclear counts as disagreement. A1 and A2 are never pooled.", ""]
    for part in ("A1", "A2"):
        rows = [r for r in agree_rows if r["part"] == part]
        L += [f"### {part}: {rows[0]['set']}", "", f"Flag: {rows[0]['flag']}.", "",
              "| level | group | n in domain | agree | agreement | 95% | method |", "|---|---|---|---|---|---|---|"]
        for r in rows:
            L.append(f"| {r['level']} | {r['group']} | {r['n_in_domain']} | {r['n_agree']} | {r['agreement']} | "
                     f"{r['ci95_low']}–{r['ci95_high']} | {r['ci_method']} |")
        L.append("")
    L += ["Inside the v1 domain the v1 and v0.2 rule labels are identical (asserted), so A1 equals the v0.2 "
          "agreement on the same speeches: v1 does not improve agreement inside its domain, it only drops speeches.",
          "", "### Whole sample: counts only (no rate, AGENTS.md rule 21)", "",
          "| set | v0.2 stratum | v1 rule label | Manuel label | n |", "|---|---|---|---|---|"]
    for c in count_rows:
        L.append(f"| {c['set']} | {c['v02_stratum']} | {c['v1_rule_label']} | {c['manuel_label']} | "
                 f"{c['n_speeches']} |")
    L += ["", "## Part B. a, b, a − b", "",
          "a = share Manuel labels prepared among speeches the rule calls prepared; b = the same among speeches the "
          "rule calls spontaneous. Bootstrap: 2,000 draws, seed 20595, percentile, hand labels resampled within "
          "stratum (label half of the pre-registered bootstrap only). Without row 2.7: follows from codebook.md "
          "point 3 (main test with and without row 2.7), added to the plan.md item 6 amendment.", "",
          "| set | version | spontaneous strata | a | b | a − b | SE(a − b) | normal 95% | bootstrap 95% a − b | "
          "draws a − b ≤ 0 | correction interval |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in ab_rows:
        L.append(f"| {r['set']} | {r['label_version']} | {r['spontaneous_strata']} | {r['a']} | {r['b']} | "
                 f"{r['a_minus_b']} | {r['se_a_minus_b']} | {r['normal95_a_minus_b']} | {r['boot95_a_minus_b']} | "
                 f"{r['boot_draws_a_minus_b_le_0']} / {r['boot_draws']} | {r['correction_interval']} |")
    L += ["", "Variance not estimable (n = 1 labelled speech; term set to 0): "
          + "; ".join(sorted({f"{r['label_version']}, {r['set']}: {r['variance_not_estimable']}"
                              for r in ab_rows if r["variance_not_estimable"]})) + ".",
          f"Weight of the v1 other-spontaneous post-stratum in b: {N1['other_spontaneous']} / "
          f"{sum(N1[h] for h in SPONT['all three'])} with all three strata, {N1['other_spontaneous']} / "
          f"{sum(N1[h] for h in SPONT['without row 2.7'])} without row 2.7.",
          "Comparison rows ('estimated domain size') use v0.2 N_h × the sample share in the domain; their "
          "domain sizes are in the N_b_strata column of `07_ab.csv`. Shown only to make the gap with the known "
          "size visible; not used.", "",
          "### Per stratum", "",
          "| set | version | strata | stratum | enters | N used | FPC frame | n | Manuel prepared | share | weight |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in strata_rows:
        L.append(f"| {r['set']} | {r['label_version']} | {r['spontaneous_strata']} | {r['stratum']} | "
                 f"{r['enters']} | {r['N_used']} | {r['fpc_frame']} | {r['n_labelled']} | "
                 f"{r['n_manuel_prepared']} | {r['share_manuel_prepared']} | {r['weight_in_a_or_b']} |")
    L.append("")
    (RESULTS / "07_ab_report.md").write_text("\n".join(L))


if __name__ == "__main__":
    sys.exit(main())
