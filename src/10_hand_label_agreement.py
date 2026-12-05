"""Agreement between Manuel's blind hand labels and the codebook rule (codebook.md, "Before freezing version 1", point 3).

Input:  labels/hand_labels_50.csv, labels/hand_labels_50_part2.csv  (Manuel's labels; ';', UTF-8 with BOM)
        data/derived/speeches.csv (via src/09_hand_label_sample.py: load(), draw())
        results/03_hand_label_strata.csv (pool sizes N_h, asserted equal to the recomputed ones)
Output: results/04_hand_label_agreement.csv      per stratum, per rule label, overall; k and outcome for rows 2.6 / 2.7
        results/04_hand_label_confusion.csv      rule label x Manuel label: sample counts and weighted estimates
        results/04_hand_label_disagreements.csv  speech_id, part, stratum, codebook row, rule label, Manuel label
        results/04_hand_label_report.md          short report, every number from the CSVs above
        stdout: counts only (results/04_hand_label_stdout.txt)

Strata and rule labels come from 09's draw() (codebook v0.2 rows, the rows that defined the strata).
Agreement: Manuel's label equals the rule label. Manuel's other.unclear counts as disagreement.
Overall agreement reweighted to the stratum sizes: sum N_h p_h / sum N_h. Standard error: stratified, with finite
population correction, Var = sum W_h^2 (1 - n_h/N_h) p_h (1 - p_h) / (n_h - 1), W_h = N_h / N; 95% normal interval,
not clipped. Per stratum: 95% Wilson interval (z = 1.96, no FPC). (Manuel, 30 Nov 2026.)
Decision rule for rows 2.6 and 2.7 (codebook.md point 3, Manuel 18-19 Nov 2026), thresholds copied as written:
k = speeches Manuel labelled spontaneous, out of all 24: k >= 18 keep spontaneous; k <= 10 change to prepared;
11-17 keep spontaneous, uncertain (main test reported with and without the row).

Never prints speech text, names, headings or question titles.
"""

import collections
import csv
import importlib
import math
import sys
from pathlib import Path

csv.field_size_limit(10**9)
sys.path.insert(0, str(Path(__file__).resolve().parent))
h9 = importlib.import_module("09_hand_label_sample")

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
HEADER = ("# tool: Claude Code on the web (CLI 2.1.332); model: claude-opus-5-5 "
          "(configured and last served, per get_session; effort high); script: src/10_hand_label_agreement.py")
LABELS4 = ["prepared", "spontaneous", "procedural", "other.unclear"]
Z = 1.96
DECISION_ROWS = {"row_2.6": "2.6", "row_2.7": "2.7"}
KEEP_MIN, CHANGE_MAX, N_ROW = 18, 10, 24  # codebook.md point 3, unchanged


def wilson(x, n, z=Z):
    p = x / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return c - h, c + h


def outcome(k):
    if k >= KEEP_MIN:
        return "keeps spontaneous"
    if k <= CHANGE_MAX:
        return "changed to prepared"
    return "keeps spontaneous, uncertain (main test with and without this row)"


def write_csv(path, rows, fields):
    with open(path, "w", newline="") as f:
        f.write(HEADER + "\n")
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def f3(x):
    return f"{x:.3f}"


def main():
    print(HEADER + " (stdout)")
    pool, rule = h9.load()
    part1, part2, info, sizes = h9.draw(pool, rule)
    text = {r["speech_id"]: r["text"] for r in pool}

    # ---- read Manuel's labels ----
    manuel, part_of = {}, {}
    for part, path, ids in ((1, h9.OUT1, part1), (2, h9.OUT2, part2)):
        rows = h9.read_file(path)
        have = [r["speech_id"] for r in rows]
        same_text = sum(r["text"] == text.get(r["speech_id"]) for r in rows)
        print(f"Read {path.relative_to(ROOT)}: {len(rows)} rows; columns {list(rows[0])}; speech_id column (in order) "
              f"equals the draw: {have == ids}; text equal to speeches.csv: {same_text} of {len(rows)}")
        assert have == ids
        for r in rows:
            manuel[r["speech_id"]] = r["label"].strip()
            part_of[r["speech_id"]] = part
    bad = [s for s, l in manuel.items() if l not in LABELS4]
    print(f"Labels: {len(manuel)} speeches; labels outside the four codebook values or empty: {len(bad)}; "
          f"Manuel's labels: {dict(collections.Counter(manuel.values()))}")
    assert len(manuel) == 100 and not bad

    # ---- strata sizes: recomputed vs committed ----
    with open(RESULTS / "03_hand_label_strata.csv", newline="") as f:
        next(f)
        committed = {r["stratum"]: int(r["pool_size_N_h"]) for r in csv.DictReader(f)}
    print(f"Stratum sizes N_h equal results/03_hand_label_strata.csv: {committed == sizes}")
    assert committed == sizes
    N = sum(sizes.values())

    # ---- per stratum ----
    by = collections.defaultdict(list)
    for s in part1 + part2:
        by[info[s][0]].append(s)
    out, est, var = [], 0.0, 0.0
    p_of = {}
    for name, _, defn in h9.STRATA:
        ids = by[name]
        n, Nh = len(ids), sizes[name]
        x = sum(manuel[s] == info[s][2] for s in ids)
        p = x / n
        p_of[name] = (x, n, p)
        lo, hi = wilson(x, n)
        Wh = Nh / N
        est += Wh * p
        var += Wh ** 2 * (1 - n / Nh) * p * (1 - p) / (n - 1)
        rl = {info[s][2] for s in ids}
        assert len(rl) == 1
        row = {"level": "stratum", "group": name, "rule_label": rl.pop(), "n_sampled": n, "n_agree": x,
               "agreement": f3(p), "ci95_low": f3(lo), "ci95_high": f3(hi), "ci_method": "Wilson",
               "pool_size_N_h": Nh, "weight_N_h_over_n_h": round(Nh / n, 4),
               "n_manuel_spontaneous": sum(manuel[s] == "spontaneous" for s in ids),
               "decision_outcome": ""}
        if name in DECISION_ROWS:
            assert n == N_ROW
            row["decision_outcome"] = outcome(row["n_manuel_spontaneous"])
        out.append(row)
        print(f"  {name}: n = {n}, agree = {x}, agreement = {f3(p)} (Wilson 95% {f3(lo)}-{f3(hi)}), N_h = {Nh}, "
              f"Manuel spontaneous = {row['n_manuel_spontaneous']}"
              + (f"; decision: {row['decision_outcome']}" if row["decision_outcome"] else ""))

    # ---- per rule label (reweighted within label) ----
    for lab, strata in (("prepared", ["prepared"]),
                        ("spontaneous", ["row_2.6", "row_2.7", "other_spontaneous"])):
        Nl = sum(sizes[h] for h in strata)
        pl = sum(sizes[h] * p_of[h][2] for h in strata) / Nl
        vl = sum((sizes[h] / Nl) ** 2 * (1 - p_of[h][1] / sizes[h]) * p_of[h][2] * (1 - p_of[h][2]) / (p_of[h][1] - 1)
                 for h in strata)
        sl = math.sqrt(vl)
        out.append({"level": "rule label, reweighted", "group": lab, "rule_label": lab,
                    "n_sampled": sum(p_of[h][1] for h in strata), "n_agree": sum(p_of[h][0] for h in strata),
                    "agreement": f3(pl), "ci95_low": f3(pl - Z * sl), "ci95_high": f3(pl + Z * sl),
                    "ci_method": "stratified normal, FPC", "pool_size_N_h": Nl, "weight_N_h_over_n_h": "",
                    "n_manuel_spontaneous": "", "decision_outcome": ""})
        print(f"  rule label {lab}: reweighted agreement = {f3(pl)} (95% {f3(pl - Z * sl)}-{f3(pl + Z * sl)})")

    # ---- overall ----
    x_all = sum(p_of[h][0] for h in p_of)
    se = math.sqrt(var)
    out.append({"level": "overall, unweighted", "group": "all 100", "rule_label": "", "n_sampled": 100,
                "n_agree": x_all, "agreement": f3(x_all / 100), "ci95_low": "", "ci95_high": "", "ci_method": "",
                "pool_size_N_h": N, "weight_N_h_over_n_h": "", "n_manuel_spontaneous": "", "decision_outcome": ""})
    out.append({"level": "overall, reweighted to stratum sizes", "group": "all 100", "rule_label": "",
                "n_sampled": 100, "n_agree": x_all, "agreement": f3(est), "ci95_low": f3(est - Z * se),
                "ci95_high": f3(est + Z * se), "ci_method": f"stratified normal, FPC; SE = {se:.4f}",
                "pool_size_N_h": N, "weight_N_h_over_n_h": "", "n_manuel_spontaneous": "", "decision_outcome": ""})
    print(f"Overall: unweighted {x_all}/100 = {f3(x_all / 100)}; reweighted {f3(est)} (SE {se:.4f}, 95% "
          f"{f3(est - Z * se)}-{f3(est + Z * se)}; inside [0, 1]: {0 <= est - Z * se and est + Z * se <= 1})")
    write_csv(RESULTS / "04_hand_label_agreement.csv", out, list(out[0]))

    # ---- confusion matrix ----
    conf = []
    for rl in ("prepared", "spontaneous"):
        for ml in LABELS4:
            ids = [s for s in part1 + part2 if info[s][2] == rl and manuel[s] == ml]
            w = sum(sizes[info[s][0]] / p_of[info[s][0]][1] for s in ids)
            conf.append({"rule_label": rl, "manuel_label": ml, "n_sample": len(ids),
                         "weighted_estimate_speeches": round(w, 1), "weighted_share_of_pool": f3(w / N)})
    assert sum(c["n_sample"] for c in conf) == 100 and abs(sum(c["weighted_estimate_speeches"] for c in conf) - N) < 1
    write_csv(RESULTS / "04_hand_label_confusion.csv", conf, list(conf[0]))
    print("Confusion (rule label | Manuel label | n sample | weighted): "
          + "; ".join(f"{c['rule_label']} | {c['manuel_label']} | {c['n_sample']} | {c['weighted_estimate_speeches']}"
                      for c in conf))

    # ---- disagreements ----
    dis = [{"speech_id": s, "part": part_of[s], "stratum": info[s][0], "codebook_v02_row": info[s][1],
            "rule_label": info[s][2], "manuel_label": manuel[s]}
           for s in sorted(part1 + part2) if manuel[s] != info[s][2]]
    write_csv(RESULTS / "04_hand_label_disagreements.csv", dis, list(dis[0]))
    print(f"Disagreements: {len(dis)} speeches written to results/04_hand_label_disagreements.csv (no text)")
    assert len(dis) == 100 - x_all

    # ---- report ----
    st = {r["group"]: r for r in out if r["level"] == "stratum"}
    lab = {r["group"]: r for r in out if r["level"] == "rule label, reweighted"}
    ov = out[-1]
    L = [HEADER.replace("# ", "<!-- ", 1) + " -->", "",
         "# Hand-label agreement (100 speeches, codebook v0.2 rule)", "",
         "Sources: `results/04_hand_label_agreement.csv`, `results/04_hand_label_confusion.csv`, "
         "`results/04_hand_label_disagreements.csv`, all written by `src/10_hand_label_agreement.py`. "
         "Strata: `results/03_hand_label_strata.csv`. Manuel's `other.unclear` counts as disagreement.", "",
         "## Agreement per stratum", "",
         "| stratum | rule label | n | agree | agreement | Wilson 95% | N_h | Manuel: spontaneous |", "|---|---|---|---|---|---|---|---|"]
    for name, _, _ in h9.STRATA:
        r = st[name]
        L.append(f"| {name} | {r['rule_label']} | {r['n_sampled']} | {r['n_agree']} | {r['agreement']} | "
                 f"{r['ci95_low']}–{r['ci95_high']} | {r['pool_size_N_h']} | {r['n_manuel_spontaneous']} |")
    L += ["", "## Overall", "",
          f"- Unweighted: {x_all} of 100 agree ({f3(x_all / 100)}).",
          f"- Reweighted to the stratum sizes (N = {N}): {ov['agreement']}, 95% interval {ov['ci95_low']}–"
          f"{ov['ci95_high']} ({ov['ci_method']}).",
          f"- Per rule label, reweighted: prepared {lab['prepared']['agreement']} "
          f"({lab['prepared']['ci95_low']}–{lab['prepared']['ci95_high']}); spontaneous "
          f"{lab['spontaneous']['agreement']} ({lab['spontaneous']['ci95_low']}–{lab['spontaneous']['ci95_high']}).",
          f"- The prepared stratum carries weight {st['prepared']['pool_size_N_h']}/{N} of the reweighted figure."]
    zero = [n for n, (x, k, p) in p_of.items() if p in (0, 1)]
    if zero:
        L.append(f"- Strata with agreement 0 or 1 add nothing to the variance: {', '.join(zero)}.")
    L += ["", "## Confusion matrix (rule label × Manuel label)", "",
          "| rule label | " + " | ".join(LABELS4) + " |", "|---|" + "---|" * len(LABELS4)]
    for rl in ("prepared", "spontaneous"):
        cs = {c["manuel_label"]: c for c in conf if c["rule_label"] == rl}
        L.append(f"| {rl} (sample n) | " + " | ".join(str(cs[m]["n_sample"]) for m in LABELS4) + " |")
    for rl in ("prepared", "spontaneous"):
        cs = {c["manuel_label"]: c for c in conf if c["rule_label"] == rl}
        L.append(f"| {rl} (weighted, speeches in the pool) | "
                 + " | ".join(str(cs[m]["weighted_estimate_speeches"]) for m in LABELS4) + " |")
    L += ["", "## Decision rule, rows 2.6 and 2.7 (codebook.md, Before freezing version 1, point 3)", "",
          f"Spontaneous by Manuel, out of all {N_ROW}: ≥ {KEEP_MIN} keeps spontaneous; ≤ {CHANGE_MAX} changes to "
          f"prepared; {CHANGE_MAX + 1}–{KEEP_MIN - 1} keeps spontaneous, uncertain.", ""]
    for name, row in DECISION_ROWS.items():
        L.append(f"- Row {row}: {st[name]['n_manuel_spontaneous']} of {N_ROW} → **{st[name]['decision_outcome']}**.")
    L += ["", f"Disagreements: {len(dis)} speeches, listed by speech_id in `results/04_hand_label_disagreements.csv`. "
          "Codebook point 4 (Manuel reads every disagreement and records a decision) is pending.", ""]
    (RESULTS / "04_hand_label_report.md").write_text("\n".join(L))
    print("Wrote results/04_hand_label_agreement.csv, 04_hand_label_confusion.csv, 04_hand_label_disagreements.csv, "
          "04_hand_label_report.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
