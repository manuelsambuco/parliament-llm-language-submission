"""Agreement with the codebook rule by labelling order (drift check; docs/hand-labelling-notes.md, section 3).

Input:  labels/hand_labels_50.csv, labels/hand_labels_50_part2.csv  (Manuel's labels, never changed)
        data/derived/speeches.csv (via src/09_hand_label_sample.py: load(), draw())
        results/04_hand_label_agreement.csv (per-stratum agreement; recomputed values must equal it)
Output: results/04_label_drift.csv   cells and tests (see below)
        results/04_label_drift.md    tables from the CSV; the section after READING_MARKER is written by hand and
                                     kept when the script is re-run
        stdout: counts only (results/04_label_drift_stdout.txt)

Labelling order (confirmed by Manuel, 1 Dec 2026): file 1 rows 1-50 top to bottom, then file 2 rows 1-50; no
re-sorting, no labels changed afterwards. order = 1..100. Quarter of a file: rows 1-12, 13-25, 26-37, 38-50
(Manuel's split); block 1-4 = file 1, block 5-8 = file 2.
Agreement: Manuel's label equals the rule label; other.unclear and procedural count as disagreement (as src/10).
Cells (file, block; each also by stratum): n, agree, agreement with 95% Wilson interval; expected agreement =
mean over the cell's speeches of their stratum's agreement p_h over all 100 (indirect standardisation, so cells
with a different stratum mix are comparable); observed minus expected; Manuel's label counts; among rule-
spontaneous speeches, how many Manuel labelled prepared.
File level: agreement directly standardised to the stratum pool sizes N_h, stratified SE with finite population
correction (each file holds 12 / 12 / 13 / 13 per stratum by design), 95% normal interval.
Tests: permutation that keeps every position's stratum: the outcomes are shuffled among positions of the same
stratum (so each file keeps its stratum quotas, as in the draw). 10,000 permutations, random.Random(20595);
two-sided p = (1 + #{|T*| >= |T|}) / (1 + B). Statistics:
  (a) standardised agreement, file 2 minus file 1
  (b) OLS slope of (agree - p_h) on order, reported per 100 speeches
  (c) share labelled prepared by Manuel among rule-spontaneous speeches, file 2 minus file 1 (unweighted)
Three tests, not adjusted for multiplicity.

Never prints speech text, names, headings or titles. Changes no label.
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

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
HEADER = ("# tool: Claude Code on the web (CLI 2.1.333); model: claude-opus-5-5 "
          "(configured and last served, per get_session; effort high); script: src/12_label_drift.py")
SEED, B, Z = 20595, 10_000, 1.96
QUARTERS = [(1, 12), (13, 25), (26, 37), (38, 50)]
STRATA = [s for s, _, _ in h9.STRATA]
READING_MARKER = "<!-- reading: written by hand from results/04_label_drift.csv; kept when the script re-runs -->"
FIELDS = ["level", "file", "block", "rows", "stratum", "n", "n_agree", "agreement", "ci95_low", "ci95_high",
          "expected_agreement", "observed_minus_expected", "n_manuel_prepared", "n_manuel_spontaneous",
          "n_manuel_procedural_or_unclear", "n_rule_spontaneous", "n_rule_spontaneous_manuel_prepared",
          "standardised_agreement", "standardised_se", "standardised_ci95_low", "standardised_ci95_high",
          "test", "statistic", "perm_p_two_sided", "n_permutations"]


def wilson(x, n, z=Z):
    p = x / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return c - h, c + h


def f3(x):
    return f"{x:.3f}"


def quarter(row):
    return next(q for q, (a, b) in enumerate(QUARTERS, 1) if a <= row <= b)


def std_agree(recs, sizes, agree):
    """Agreement directly standardised to N_h; returns (estimate, se)."""
    N = sum(sizes.values())
    est = var = 0.0
    for h in STRATA:
        idx = [i for i, r in enumerate(recs) if r["stratum"] == h]
        n, Nh = len(idx), sizes[h]
        p = sum(agree[i] for i in idx) / n
        W = Nh / N
        est += W * p
        var += W ** 2 * (1 - n / Nh) * p * (1 - p) / (n - 1)
    return est, math.sqrt(var)


def main():
    print(HEADER + " (stdout)")
    pool, rule = h9.load()
    part1, part2, info, sizes = h9.draw(pool, rule)

    recs = []
    for f, path, ids in ((1, h9.OUT1, part1), (2, h9.OUT2, part2)):
        rows = h9.read_file(path)
        assert [r["speech_id"] for r in rows] == ids
        for i, r in enumerate(rows, 1):
            s = r["speech_id"]
            ml = r["label"].strip()
            q = quarter(i)
            recs.append({"speech_id": s, "file": f, "row": i, "order": (f - 1) * 50 + i, "block": (f - 1) * 4 + q,
                         "stratum": info[s][0], "rule": info[s][2], "manuel": ml, "agree": int(ml == info[s][2])})
    assert [r["order"] for r in recs] == list(range(1, 101))
    print(f"Records: {len(recs)} in labelling order; agree: {sum(r['agree'] for r in recs)}")

    # ---- per-stratum agreement over all 100, checked against src/10 ----
    p_h = {h: sum(r["agree"] for r in recs if r["stratum"] == h) / sum(r["stratum"] == h for r in recs)
           for h in STRATA}
    with open(RESULTS / "04_hand_label_agreement.csv", newline="") as f:
        next(f)
        committed = {r["group"]: r["agreement"] for r in csv.DictReader(f) if r["level"] == "stratum"}
    print(f"Per-stratum agreement equals results/04_hand_label_agreement.csv: "
          f"{committed == {h: f3(p) for h, p in p_h.items()}}")
    assert committed == {h: f3(p) for h, p in p_h.items()}

    # ---- cells ----
    def cell(level, sel, **keys):
        c = [r for r in recs if sel(r)]
        n = len(c)
        x = sum(r["agree"] for r in c)
        lo, hi = wilson(x, n)
        e = sum(p_h[r["stratum"]] for r in c) / n
        ml = collections.Counter(r["manuel"] for r in c)
        rs = [r for r in c if r["rule"] == "spontaneous"]
        d = {k: "" for k in FIELDS}
        d.update(level=level, n=n, n_agree=x, agreement=f3(x / n), ci95_low=f3(lo), ci95_high=f3(hi),
                 expected_agreement=f3(e), observed_minus_expected=f"{x / n - e:+.3f}",
                 n_manuel_prepared=ml["prepared"], n_manuel_spontaneous=ml["spontaneous"],
                 n_manuel_procedural_or_unclear=ml["procedural"] + ml["other.unclear"],
                 n_rule_spontaneous=len(rs), n_rule_spontaneous_manuel_prepared=sum(r["manuel"] == "prepared"
                                                                                     for r in rs), **keys)
        return d

    out = [cell("all", lambda r: True, rows="all 100")]
    for f in (1, 2):
        d = cell("file", lambda r, f=f: r["file"] == f, file=f, rows="1-50")
        fr = [r for r in recs if r["file"] == f]
        est, se = std_agree(fr, sizes, [r["agree"] for r in fr])
        d.update(standardised_agreement=f3(est), standardised_se=f"{se:.4f}", standardised_ci95_low=f3(est - Z * se),
                 standardised_ci95_high=f3(est + Z * se))
        out.append(d)
    for b in range(1, 9):
        f, q = (b - 1) // 4 + 1, (b - 1) % 4
        out.append(cell("block", lambda r, b=b: r["block"] == b, file=f, block=b,
                        rows=f"{QUARTERS[q][0]}-{QUARTERS[q][1]}"))
    for h in STRATA:
        for f in (1, 2):
            out.append(cell("file x stratum", lambda r, f=f, h=h: r["file"] == f and r["stratum"] == h,
                            file=f, rows="1-50", stratum=h))
    for h in STRATA:
        for b in range(1, 9):
            f, q = (b - 1) // 4 + 1, (b - 1) % 4
            if any(r["block"] == b and r["stratum"] == h for r in recs):
                out.append(cell("block x stratum", lambda r, b=b, h=h: r["block"] == b and r["stratum"] == h,
                                file=f, block=b, rows=f"{QUARTERS[q][0]}-{QUARTERS[q][1]}", stratum=h))
            else:
                print(f"  block {b} x {h}: no speech (cell left out)")
    for lvl in ("file", "block", "file x stratum", "block x stratum"):
        assert sum(d["n"] for d in out if d["level"] == lvl) == 100
        assert sum(d["n_agree"] for d in out if d["level"] == lvl) == sum(r["agree"] for r in recs)
    print("Cells: counts sum to 100 and agreements to the total at every level: True")
    print("Manuel 'prepared' by file: " + ", ".join(
        f"file {d['file']}: {d['n_manuel_prepared']}" for d in out if d["level"] == "file"))

    # ---- statistics and permutation ----
    strat = [r["stratum"] for r in recs]
    order = [r["order"] for r in recs]
    is_f2 = [r["file"] == 2 for r in recs]
    rule_sp = [r["rule"] == "spontaneous" for r in recs]
    ph_pos = [p_h[h] for h in strat]
    mo = sum(order) / 100
    sxx = sum((o - mo) ** 2 for o in order)

    def stats(agree, prep):
        f1 = [i for i in range(100) if not is_f2[i]]
        f2 = [i for i in range(100) if is_f2[i]]
        a1 = std_agree([recs[i] for i in f1], sizes, [agree[i] for i in f1])[0]
        a2 = std_agree([recs[i] for i in f2], sizes, [agree[i] for i in f2])[0]
        resid = [agree[i] - ph_pos[i] for i in range(100)]
        slope = sum((order[i] - mo) * resid[i] for i in range(100)) / sxx * 100
        s1 = [i for i in f1 if rule_sp[i]]
        s2 = [i for i in f2 if rule_sp[i]]
        c = sum(prep[i] for i in s2) / len(s2) - sum(prep[i] for i in s1) / len(s1)
        return a2 - a1, slope, c

    agree = [r["agree"] for r in recs]
    prep = [int(r["manuel"] == "prepared") for r in recs]
    obs = stats(agree, prep)
    pos_by = collections.defaultdict(list)
    for i, h in enumerate(strat):
        pos_by[h].append(i)
    rng = random.Random(SEED)
    hits = [0, 0, 0]
    for _ in range(B):
        a2, p2 = [0] * 100, [0] * 100
        for h in STRATA:
            pos = pos_by[h]
            perm = pos[:]
            rng.shuffle(perm)
            for src, dst in zip(pos, perm):
                a2[dst], p2[dst] = agree[src], prep[src]
        t = stats(a2, p2)
        for k in range(3):
            hits[k] += abs(t[k]) >= abs(obs[k]) - 1e-12
    names = ["(a) standardised agreement, file 2 minus file 1",
             "(b) slope of (agree - p_h) on labelling order, per 100 speeches",
             "(c) share Manuel 'prepared' among rule-spontaneous, file 2 minus file 1"]
    for k in range(3):
        d = {key: "" for key in FIELDS}
        d.update(level="test", test=names[k], statistic=f"{obs[k]:+.3f}",
                 perm_p_two_sided=f"{(1 + hits[k]) / (1 + B):.4f}", n_permutations=B, rows="all 100")
        out.append(d)
        print(f"  {names[k]}: {obs[k]:+.3f}, permutation p (two-sided) = {(1 + hits[k]) / (1 + B):.4f}")

    with open(RESULTS / "04_label_drift.csv", "w", newline="") as f:
        f.write(HEADER + "\n")
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(out)

    # ---- report (tables) ----
    def g(level, **kw):
        return [d for d in out if d["level"] == level and all(str(d[k]) == str(v) for k, v in kw.items())]
    L = [HEADER.replace("# ", "<!-- ", 1) + " -->", "",
         "# Agreement with the rule by labelling order", "",
         "Source: `results/04_label_drift.csv` (`src/12_label_drift.py`). Labels unchanged. Agreement = Manuel's "
         "label equals the rule label; other.unclear counts as disagreement. Order: file 1 rows 1–50, then file 2 "
         "rows 1–50 (confirmed by Manuel). Expected = agreement predicted by the cell's stratum mix "
         "(indirect standardisation with each stratum's agreement over all 100).", "",
         "## By file", "",
         "| file | n | agree | agreement (Wilson 95%) | standardised to N_h (95%) | expected | obs − exp | "
         "Manuel prepared | rule-spontaneous → Manuel prepared |", "|---|---|---|---|---|---|---|---|---|"]
    for d in g("file"):
        L.append(f"| {d['file']} | {d['n']} | {d['n_agree']} | {d['agreement']} ({d['ci95_low']}–{d['ci95_high']}) | "
                 f"{d['standardised_agreement']} ({d['standardised_ci95_low']}–{d['standardised_ci95_high']}) | "
                 f"{d['expected_agreement']} | {d['observed_minus_expected']} | {d['n_manuel_prepared']} | "
                 f"{d['n_rule_spontaneous_manuel_prepared']} of {d['n_rule_spontaneous']} |")
    L += ["", "## By quarter of each file (labelling order)", "",
          "| block | file | rows | n | agree | agreement (Wilson 95%) | expected | obs − exp | Manuel prepared | "
          "rule-spontaneous → Manuel prepared |", "|---|---|---|---|---|---|---|---|---|---|"]
    for d in g("block"):
        L.append(f"| {d['block']} | {d['file']} | {d['rows']} | {d['n']} | {d['n_agree']} | {d['agreement']} "
                 f"({d['ci95_low']}–{d['ci95_high']}) | {d['expected_agreement']} | {d['observed_minus_expected']} | "
                 f"{d['n_manuel_prepared']} | {d['n_rule_spontaneous_manuel_prepared']} of {d['n_rule_spontaneous']} |")
    L += ["", "## By file within stratum", "",
          "| stratum | file 1: agree / n | file 2: agree / n | file 1: Manuel prepared | file 2: Manuel prepared |",
          "|---|---|---|---|---|"]
    for h in STRATA:
        a, b = g("file x stratum", file=1, stratum=h)[0], g("file x stratum", file=2, stratum=h)[0]
        L.append(f"| {h} | {a['n_agree']} / {a['n']} | {b['n_agree']} / {b['n']} | {a['n_manuel_prepared']} | "
                 f"{b['n_manuel_prepared']} |")
    ns = [d["n"] for d in g("block x stratum")]
    L += ["", f"## By quarter within stratum (agree / n; descriptive only, {min(ns)}–{max(ns)} speeches per "
          f"non-empty cell; – = no speech)", "",
          "| stratum | " + " | ".join(f"block {b}" for b in range(1, 9)) + " |", "|---|" + "---|" * 8]
    for h in STRATA:
        cells = []
        for b in range(1, 9):
            c = g("block x stratum", block=b, stratum=h)
            cells.append(f"{c[0]['n_agree']} / {c[0]['n']}" if c else "–")
        L.append(f"| {h} | " + " | ".join(cells) + " |")
    L += ["", f"## Tests (permutation within stratum, {B:,} draws, seed {SEED}; not adjusted for multiplicity)", "",
          "| test | statistic | p (two-sided) |", "|---|---|---|"]
    for d in g("test"):
        L.append(f"| {d['test']} | {d['statistic']} | {d['perm_p_two_sided']} |")
    md = RESULTS / "04_label_drift.md"
    keep = ""
    if md.exists() and READING_MARKER in md.read_text():
        keep = md.read_text().split(READING_MARKER, 1)[1]
    md.write_text("\n".join(L) + "\n\n" + READING_MARKER + keep)
    print("Wrote results/04_label_drift.csv and results/04_label_drift.md (hand-written reading kept: "
          f"{bool(keep.strip())})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
