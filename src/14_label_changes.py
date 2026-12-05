"""Label changes from codebook v0.2 to the frozen version 1: compare two builds of speeches.csv.

This is the real check of the version 1 change (codebook.md, Step 1). src/09 rebuilds the v0.2 Step 1 label by
inverting the version 1 speech_type, so it cannot catch an error in src/07; this script compares two files built
independently by src/07 before and after the change.

Input:  --old PATH   speeches.csv built with codebook v0.2 (src/07 at commit da60422; SHA-256 c2eba8ec...).
                     Not committed (data/derived is gitignored): rebuild it with that commit's src/07 if needed.
        data/derived/speeches.csv   built with codebook version 1 (current src/07)
Output: results/06_label_changes.csv   old label, new label, agenda_type, period, half, n_speeches
                                       (one row per combination with at least one speech; also unchanged ones)
        results/06_label_changes_hand_label_sets.csv   for the hand-label pool and samples (strata of codebook
                                       v0.2, from src/09 and src/13 draws): speeches per stratum and how many of
                                       them version 1 labels other.unclear. Uses speech_ids only; Manuel's labels
                                       are not read.
        stdout: counts only (results/06_label_changes_stdout.txt)

Checks (assert): same speech_ids in the same order; every column except speech_type identical; every change is
spontaneous -> other.unclear on a question item.

Usage: uv run python src/14_label_changes.py --old /path/to/speeches_v02.csv

Prints counts and column names only. Never prints speech text, names, headings or question titles.
"""

import collections
import csv
import hashlib
import importlib
import sys
from pathlib import Path

csv.field_size_limit(10**9)
ROOT = Path(__file__).resolve().parents[1]
NEW = ROOT / "data" / "derived" / "speeches.csv"
RESULTS = ROOT / "results"
QUESTIONS = "questions (interpellanze / interrogazioni)"
OLD_SHA = "c2eba8ecac1801f84065df5a3479fed2ed7590770a4871b79e6ed198a31c490c"
HEADER = ("# tool: Claude Code on the web (CLI 2.1.334); model: claude-opus-5-5 "
          "(configured and last served, per get_session; effort high); script: src/14_label_changes.py")


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    print(HEADER + " (stdout)")
    old_path = Path(sys.argv[sys.argv.index("--old") + 1])
    print(f"Old file SHA-256 equals the v0.2 build of 30 Nov - 2 Dec 2026 (c2eba8ec...): {sha(old_path) == OLD_SHA}")
    assert sha(old_path) == OLD_SHA
    old = list(csv.DictReader(open(old_path, newline="")))
    new = list(csv.DictReader(open(NEW, newline="")))
    print(f"Rows: old {len(old)}, new {len(new)}; columns equal: {list(old[0]) == list(new[0])}")
    assert len(old) == len(new) and list(old[0]) == list(new[0])
    assert [r["speech_id"] for r in old] == [r["speech_id"] for r in new]
    other_cols = [c for c in new[0] if c != "speech_type"]
    diff_cols = collections.Counter(c for o, n in zip(old, new) for c in other_cols if o[c] != n[c])
    print(f"Speeches with any difference outside speech_type, by column: {dict(diff_cols) or 0}")
    assert not diff_cols

    cnt = collections.Counter((o["speech_type"], n["speech_type"], n["agenda_type"], n["period"], n["half"])
                              for o, n in zip(old, new))
    changed = {k: v for k, v in cnt.items() if k[0] != k[1]}
    pairs = collections.Counter()
    for (a, b, *_), v in changed.items():
        pairs[(a, b)] += v
    print(f"Speeches whose label changed: {sum(changed.values())} of {len(new)}; by (old -> new): "
          + "; ".join(f"{a} -> {b} {v}" for (a, b), v in sorted(pairs.items())))
    bad = sum(v for (a, b, at, *_), v in changed.items()
              if not (a == "spontaneous" and b == "other.unclear" and at == QUESTIONS))
    print(f"Changes other than spontaneous -> other.unclear on a question item: {bad}")
    assert bad == 0
    by_ph = collections.Counter()
    for (a, b, at, p, h), v in changed.items():
        by_ph[(p, h)] += v
    print("Changed speeches by (period, half): " + "; ".join(f"{p}, {h}: {v}" for (p, h), v in sorted(by_ph.items())))
    for lab in ("prepared", "spontaneous", "procedural", "other.unclear"):
        print(f"  {lab}: old {sum(o['speech_type'] == lab for o in old)}, new {sum(n['speech_type'] == lab for n in new)}")

    rows = [{"old_label_v02": a, "new_label_v1": b, "agenda_type": at, "period": p, "half": h, "n_speeches": v}
            for (a, b, at, p, h), v in sorted(cnt.items())]
    with open(RESULTS / "06_label_changes.csv", "w", newline="") as f:
        f.write(HEADER + "\n")
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"Wrote results/06_label_changes.csv: {len(rows)} rows")

    # ---- hand-label pool and samples (v0.2 strata from src/09 / src/13) ----
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    h13 = importlib.import_module("13_hand_label_round2")
    h9 = h13.h9
    pool, rule = h9.load(verbose=False)
    part1, part2, round2, *_ = h13.draw_round2(pool, rule)
    new_lab = {n["speech_id"]: n["speech_type"] for n in new}
    old_lab = {o["speech_id"]: o["speech_type"] for o in old}
    sets = [("pool (derivation, pre, >= 150 tokens, v0.2 prepared or spontaneous)", [r["speech_id"] for r in pool]),
            ("part 1 (speeches 1-50)", part1), ("part 2 rows 1-20 (speeches 51-70)", part2[:20]),
            ("part 2 rows 21-50 (speeches 71-100)", part2[20:]), ("round 2 (50)", round2)]
    hrows = []
    for name, ids in sets:
        for st, _, _ in h9.STRATA:
            sel = [i for i in ids if h9.stratum_of(*rule[i]) == st]
            assert all(rule[i][1] == old_lab[i] for i in sel)  # v0.2 strata agree with the old file
            hrows.append({"set": name, "stratum_v02": st, "n_speeches": len(sel),
                          "n_other_unclear_in_v1": sum(new_lab[i] == "other.unclear" for i in sel),
                          "n_step1_later_in_old_file": sum(old_lab[i] == "spontaneous" and new_lab[i] == "other.unclear"
                                                           for i in sel)})
    for r in hrows:
        print(f"  {r['set']} | {r['stratum_v02']}: {r['n_speeches']} speeches, {r['n_other_unclear_in_v1']} "
              f"other.unclear in version 1")
    with open(RESULTS / "06_label_changes_hand_label_sets.csv", "w", newline="") as f:
        f.write(HEADER + "\n")
        w = csv.DictWriter(f, fieldnames=list(hrows[0]))
        w.writeheader()
        w.writerows(hrows)
    print("Wrote results/06_label_changes_hand_label_sets.csv")
    return 0


if __name__ == "__main__":
    sys.exit(main())
