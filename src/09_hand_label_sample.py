"""Stratified, blind hand-labelling files: 2 x 50 speeches (codebook.md, "Before freezing version 1").

Input:  data/derived/speeches.csv (from src/07_full_build.py), results/03_codebook_rows.csv (for a check),
        labels/hand_labels_input.csv (only its speech_id column, to count the overlap)
Output: labels/hand_labels_50.csv        part 1. speech_id;text;label (label empty), UTF-8 with BOM, ';'
                                          separator, all fields quoted, rows in random order. Nothing else
                                          per speech.
        labels/hand_labels_50_part2.csv  part 2 (added 19 Nov 2026 for 100 speeches in total), same format
        results/03_hand_label_strata.csv  per stratum: definition, pool size N_h, sampled per part and in
                                          total (n_h), weight N_h / n_h for the 100 speeches
        stdout: counts only (part 1 run: results/03_hand_label_stdout.txt, from the earlier version of this
                script; part 2 run: results/03_hand_label_part2_stdout.txt)
        A labels file that exists is never rewritten: its speech_id column is compared with the draw.

Pool: deputy speeches, derivation half, pre period, n_tokens >= 150, labelled prepared or spontaneous.
Strata, by the codebook v0.2 row that labelled the speech (recomputed here, speeches.csv does not store it).
The strata stay defined by v0.2 after the codebook was frozen as version 1 (2 Dec 2026): codebook_row() is the
pinned v0.2 rule, codebook_row_v1() the frozen rule. Version 1 differs only in Step 1 (later speeches on a question
item: other.unclear instead of spontaneous). speeches.csv stores no Step 1 rank, so codebook_row() rebuilds the
v0.2 Step 1 label by inverting the version 1 speech_type (other.unclear -> spontaneous on question items). This is
valid only if src/07 is right: Checks A and B below are circular for Step 1 (both take the Step 1 label from
speech_type). The real check of the change is src/14_label_changes.py, which compares speeches.csv with a copy of
the v0.2 build.
  row_2.6 (12), row_2.7 (12), other_spontaneous = spontaneous not from 2.6 / 2.7 (13), prepared (13).
Draw: one random.Random(20595). Part 1: strata in that order, rng.sample over sorted speech_ids; then
rng.shuffle. Part 2, same stream continued: same strata, order and quotas, rng.sample over the sorted
speech_ids not in part 1; then rng.shuffle. Part 1 is unchanged by part 2; together they are a simple random
sample of 24 / 24 / 26 / 26 within each stratum.

The stratum and rule label of the 100 speeches are never printed or written. draw() rebuilds them in memory
for the agreement script. Do not run this before the hand labels are done if you want to stay blind.

Usage: uv run python src/09_hand_label_sample.py            write missing files, check existing ones
       uv run python src/09_hand_label_sample.py --check    check both files against the draw, counts only

Never prints speech text, names, headings or question titles.
"""

import codecs
import collections
import csv
import importlib
import random
import sys
from pathlib import Path

csv.field_size_limit(10**9)
sys.path.insert(0, str(Path(__file__).resolve().parent))
b3 = importlib.import_module("03_build_sample_speeches")
b7 = importlib.import_module("07_full_build")

ROOT = Path(__file__).resolve().parents[1]
DERIVED = ROOT / "data" / "derived"
RESULTS = ROOT / "results"
OUT1 = ROOT / "labels" / "hand_labels_50.csv"
OUT2 = ROOT / "labels" / "hand_labels_50_part2.csv"
SEED = 20595
CUTOFF = "2022-11-29"
EXCEL_CELL_MAX = 32767
HEADER = ("# tool: Claude Code on the web (CLI 2.1.328); model: claude-opus-5-5 "
          "(configured and last served, per get_session; effort high); script: src/09_hand_label_sample.py")
STRATA = [  # (name, quota, definition); order fixes the draw
    ("row_2.6", 12, "spontaneous, labelled by codebook v0.2 Step 2 row 2.6 (articol / emendament)"),
    ("row_2.7", 12, "spontaneous, labelled by codebook v0.2 Step 2 row 2.7 (ordini del giorno)"),
    ("other_spontaneous", 13, "spontaneous, labelled by any other row (step 1 replies, rows 2.5, 2.8)"),
    ("prepared", 13, "prepared, labelled by any row (step 1, step 2 or step 3)"),
]


def codebook_row(r):
    """(row, label) of codebook v0.2 (pinned: it defines the strata) for one speech of speeches.csv."""
    if r["agenda_type"] == b7.QUESTIONS:
        # Step 1 depends on the deputy's rank on the question, which speeches.csv does not store: the v0.2 label
        # is rebuilt from the version 1 speech_type (rank 1 prepared; later other.unclear in v1, spontaneous in
        # v0.2). Circular: checks A and B are not informative for step 1 (see the module docstring).
        assert r["speech_type"] in ("prepared", "other.unclear"), "Step 1 under codebook version 1"
        lab = "prepared" if r["speech_type"] == "prepared" else "spontaneous"
        return "step 1 (" + lab + ")", lab
    if r["phase"]:
        m = b7.step2_row(b3.norm_phase(r["phase"]))
        return m if m else ("step 4 (phase heading matched no row)", "other.unclear")
    if r["agenda_type"] in b7.STEP3:
        return "step 3 (" + r["agenda_type"] + ")", b7.STEP3[r["agenda_type"]]
    return "step 4 (no phase heading, agenda type not in table)", "other.unclear"


def codebook_row_v1(r):
    """(row, label) of the frozen codebook version 1: v0.2 with Step 1 later speeches -> other.unclear."""
    row, lab = codebook_row(r)
    if row == "step 1 (spontaneous)":
        return "step 1 (other.unclear)", "other.unclear"
    return row, lab


def stratum_of(row, label):
    if label == "prepared":
        return "prepared"
    if label == "spontaneous":
        return {"2.6": "row_2.6", "2.7": "row_2.7"}.get(row, "other_spontaneous")
    return None


def load(verbose=True):
    say = print if verbose else (lambda *a, **k: None)
    rows = list(csv.DictReader(open(DERIVED / "speeches.csv", newline="")))
    rule = {}
    rule_v1 = {}
    for r in rows:
        rule[r["speech_id"]] = codebook_row(r)  # v0.2, defines the strata
        rule_v1[r["speech_id"]] = codebook_row_v1(r)
    # Check A: recomputed version 1 label equals speech_type for every speech (circular for step 1)
    bad = sum(rule_v1[r["speech_id"]][1] != r["speech_type"] for r in rows)
    say(f"Check A. Recomputed codebook label differs from speech_type: {bad} of {len(rows)} speeches")
    assert bad == 0
    # Check B: per-row counts equal results/03_codebook_rows.csv (n_final_speeches)
    with open(RESULTS / "03_codebook_rows.csv", newline="") as f:
        next(f)
        committed = {c["row"]: int(c["n_final_speeches"]) for c in csv.DictReader(f)}
    mine = collections.Counter(v[0] for v in rule_v1.values())
    diff = {k for k in set(committed) | set(mine) if committed.get(k, 0) != mine.get(k, 0)}
    say(f"Check B. Codebook rows whose speech count differs from results/03_codebook_rows.csv: {len(diff)} "
        f"(rows compared: {len(set(committed) | set(mine))})")
    assert not diff

    say("Pool (rows before -> after, reason):")
    pool = rows
    for reason, keep in [("role = deputy", lambda r: r["role"] == "deputy"),
                         ("half = derivation", lambda r: r["half"] == "derivation"),
                         ("period = pre", lambda r: r["period"] == "pre"),
                         ("n_tokens >= 150", lambda r: int(r["n_tokens"]) >= 150),
                         ("labelled prepared or spontaneous (procedural and other.unclear are in no stratum)",
                          lambda r: stratum_of(*rule[r["speech_id"]]) is not None)]:
        n0 = len(pool)
        pool = [r for r in pool if keep(r)]
        say(f"  {reason}: {n0} -> {len(pool)}")
    assert all(r["sitting_date"] <= CUTOFF for r in pool)
    return pool, rule


def draw(pool, rule):
    """Return ([part 1 ids], [part 2 ids], {speech_id: (stratum, codebook row, rule label)}, {stratum: N_h}).

    Each part is in file order. Kept in memory only; never print or write the info dict.
    """
    by = collections.defaultdict(list)
    for r in pool:
        by[stratum_of(*rule[r["speech_id"]])].append(r["speech_id"])
    rng = random.Random(SEED)
    part1 = []
    for name, quota, _ in STRATA:  # part 1: these calls are unchanged since 18 Nov 2026
        ids = sorted(by[name])
        if len(ids) < quota:
            sys.exit(f"STOP: stratum {name} has {len(ids)} speeches, fewer than its quota {quota}. Ask Manuel.")
        part1 += rng.sample(ids, quota)
    rng.shuffle(part1)
    done = set(part1)
    part2 = []
    for name, quota, _ in STRATA:  # part 2: same stream, continued after part 1
        ids = sorted(s for s in by[name] if s not in done)
        if len(ids) < quota:
            sys.exit(f"STOP: stratum {name} has {len(ids)} speeches left, fewer than its quota {quota}. Ask Manuel.")
        part2 += rng.sample(ids, quota)
    rng.shuffle(part2)
    info = {s: (stratum_of(*rule[s]), rule[s][0], rule[s][1]) for s in part1 + part2}
    return part1, part2, info, {name: len(by[name]) for name, _, _ in STRATA}


def read_file(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


def write_file(path, ids, text):
    assert all(len(text[s]) <= EXCEL_CELL_MAX for s in ids)
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";", quoting=csv.QUOTE_ALL)
        w.writerow(["speech_id", "text", "label"])
        for s in ids:
            w.writerow([s, text[s], ""])
    back = read_file(path)
    assert [r["speech_id"] for r in back] == ids and all(r["text"] == text[r["speech_id"]] for r in back)
    assert all(r["label"] == "" for r in back) and list(back[0]) == ["speech_id", "text", "label"]
    bom = path.read_bytes().startswith(codecs.BOM_UTF8)
    assert bom
    print(f"Wrote {path.relative_to(ROOT)}: {len(back)} rows, columns {list(back[0])}, BOM: "
          f"{bom}, separator ';', labels empty: True, longest text (chars): "
          f"{max(len(text[s]) for s in ids)} (Excel cell limit {EXCEL_CELL_MAX}); "
          f"latest sitting date <= {CUTOFF}: True")


def check_file(path, ids):
    have = [r["speech_id"] for r in read_file(path)]
    print(f"Check: {path.relative_to(ROOT)} exists, not rewritten; speech_id column (in order) equals the draw: "
          f"{have == ids}; ids in the file: {len(have)}")
    return have == ids


def main():
    print(HEADER + " (stdout)")
    pool, rule = load()
    part1, part2, info, sizes = draw(pool, rule)
    per = sum(q for _, q, _ in STRATA)
    assert len(set(part1)) == len(part1) == per and len(set(part2)) == len(part2) == per
    assert not set(part1) & set(part2)
    for part in (part1, part2):
        got = collections.Counter(info[s][0] for s in part)
        assert all(got[n] == q for n, q, _ in STRATA)
    print(f"Draw: part 1 {len(part1)} speeches, part 2 {len(part2)} speeches, overlap 0; "
          f"quotas met in each part: True")

    if "--check" in sys.argv:
        ok = [check_file(p, ids) if p.exists() else False for p, ids in ((OUT1, part1), (OUT2, part2))]
        print(f"--check: both files equal the draw: {all(ok)}")
        return 0 if all(ok) else 1

    print("Strata (pool size N_h; sampled in part 1, part 2, total n_h):")
    out = []
    for name, quota, defn in STRATA:
        n_h = 2 * quota
        print(f"  {name}: N_h = {sizes[name]}, part 1 = {quota}, part 2 = {quota}, n_h = {n_h}")
        out.append({"stratum": name, "definition": defn, "pool_size_N_h": sizes[name], "sampled_part1": quota,
                    "sampled_part2": quota, "sampled_n_h": n_h, "weight_N_h_over_n_h": round(sizes[name] / n_h, 4)})
    print(f"  pool total: {sum(sizes.values())}; sampled total: {len(part1) + len(part2)}")
    with open(RESULTS / "03_hand_label_strata.csv", "w", newline="") as f:
        f.write(HEADER + "\n")
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)

    text = {r["speech_id"]: r["text"] for r in pool}
    for path, ids in ((OUT1, part1), (OUT2, part2)):
        if path.exists():
            if not check_file(path, ids):
                sys.exit(f"STOP: {path.relative_to(ROOT)} differs from the draw. Not rewritten. Ask Manuel.")
        else:
            write_file(path, ids, text)
    with open(ROOT / "labels" / "hand_labels_input.csv", newline="") as f:
        old = {r["speech_id"] for r in csv.DictReader(f)}
    print(f"Overlap with labels/hand_labels_input.csv (150, superseded): part 1 {len(old & set(part1))}, "
          f"part 2 {len(old & set(part2))} speech_ids")
    return 0


if __name__ == "__main__":
    sys.exit(main())
