"""Review file for Manuel's reading of the hand-label disagreements (codebook.md, "Before freezing version 1", point 4).

Input:  labels/hand_labels_50.csv, labels/hand_labels_50_part2.csv  (Manuel's labels; ';', UTF-8 with BOM)
        data/derived/speeches.csv (via src/09_hand_label_sample.py: load(), draw())
        results/04_hand_label_disagreements.csv (committed; the recomputed list must equal it)
Output: labels/disagreements_review.csv  one row per disagreement, UTF-8 with BOM, ';' separator, all fields
                                         quoted, CRLF (same format as the label files). Columns:
          speech_id; file; row_in_file (data row 1-50, header not counted, Excel row = row_in_file + 1);
          codebook_row (codebook v0.2 row, as in src/10); rule_label; manuel_label;
          phase_heading (the `phase` column of speeches.csv as stored; empty under question items, where it is
          the question's title); text (as in Manuel's label file); decision; note (both empty, for Manuel:
          decision = rule_error / my_error / ambiguous).
          Sorted by codebook row in codebook order (step 1, rows 2.0-2.12, step 3, step 4), then Manuel label,
          then speech_id.
        stdout: counts only (results/04_disagreement_review_stdout.txt)

An existing review file is never overwritten: if it exists, the script compares it with what it would write and
stops if any column other than decision / note differs. Never prints speech text, names, headings or titles.
"""

import codecs
import collections
import csv
import importlib
import re
import sys
from pathlib import Path

csv.field_size_limit(10**9)
sys.path.insert(0, str(Path(__file__).resolve().parent))
h9 = importlib.import_module("09_hand_label_sample")
b7 = importlib.import_module("07_full_build")

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
OUT = ROOT / "labels" / "disagreements_review.csv"
HEADER = ("# tool: Claude Code on the web (CLI 2.1.333); model: claude-opus-5-5 "
          "(configured and last served, per get_session; effort high); script: src/11_disagreement_review.py")
FIELDS = ["speech_id", "file", "row_in_file", "codebook_row", "rule_label", "manuel_label", "phase_heading", "text",
          "decision", "note"]
FILL = ("decision", "note")


def row_key(row):
    """Codebook order: step 1, Step 2 rows numerically (2.0 ... 2.12), step 3, step 4."""
    if row.startswith("step 1"):
        return (1, 0, row)
    m = re.fullmatch(r"2\.(\d+)", row)
    if m:
        return (2, int(m.group(1)), row)
    if row.startswith("step 3"):
        return (3, 0, row)
    return (4, 0, row)


def main():
    print(HEADER + " (stdout)")
    pool, rule = h9.load()
    part1, part2, info, sizes = h9.draw(pool, rule)
    by_id = {r["speech_id"]: r for r in pool}

    # ---- Manuel's labels, file and row ----
    manuel, where, shown = {}, {}, {}
    for part, path, ids in ((1, h9.OUT1, part1), (2, h9.OUT2, part2)):
        rows = h9.read_file(path)
        assert [r["speech_id"] for r in rows] == ids
        for i, r in enumerate(rows, 1):
            manuel[r["speech_id"]] = r["label"].strip()
            where[r["speech_id"]] = (part, path.name, i)
            shown[r["speech_id"]] = r["text"]
    same = sum(shown[s] == by_id[s]["text"] for s in shown)
    print(f"Label files read: {len(manuel)} speeches; text in the label file equal to speeches.csv: {same} of "
          f"{len(shown)}")
    assert len(manuel) == 100 and same == 100

    # ---- disagreements, checked against the committed list ----
    dis = [s for s in sorted(part1 + part2) if manuel[s] != info[s][2]]
    with open(RESULTS / "04_hand_label_disagreements.csv", newline="") as f:
        next(f)
        committed = [(r["speech_id"], int(r["part"]), r["codebook_v02_row"], r["rule_label"], r["manuel_label"])
                     for r in csv.DictReader(f)]
    mine = [(s, where[s][0], info[s][1], info[s][2], manuel[s]) for s in dis]
    print(f"Disagreements recomputed: {len(dis)}; equal to results/04_hand_label_disagreements.csv (id, part, row, "
          f"rule label, Manuel label, order): {mine == committed}")
    assert mine == committed

    # ---- build rows ----
    out = []
    n_q = n_q_phase = 0
    for s in dis:
        r = by_id[s]
        is_q = r["agenda_type"] == b7.QUESTIONS
        n_q += is_q
        n_q_phase += is_q and bool(r["phase"])
        out.append({"speech_id": s, "file": where[s][1], "row_in_file": where[s][2], "codebook_row": info[s][1],
                    "rule_label": info[s][2], "manuel_label": manuel[s],
                    "phase_heading": "" if is_q else r["phase"], "text": shown[s], "decision": "", "note": ""})
    out.sort(key=lambda d: (row_key(d["codebook_row"]), d["manuel_label"], d["speech_id"]))
    assert all(len(d["text"]) <= h9.EXCEL_CELL_MAX for d in out)
    print(f"Rows: {len(out)}; under question items: {n_q} (question titles there: {n_q_phase}, all left empty); "
          f"other rows with an empty phase heading: {sum(1 for d in out if not d['phase_heading']) - n_q}")
    print("Rows per codebook row x Manuel label (in file order):")
    for (row, ml), k in collections.Counter((d["codebook_row"], d["manuel_label"]) for d in out).items():
        print(f"  {row} | rule {next(d['rule_label'] for d in out if d['codebook_row'] == row)} | Manuel {ml}: {k}")
    print("Rows per file: " + str(dict(collections.Counter(d["file"] for d in out))))

    # ---- write (never overwrite Manuel's decisions) ----
    def as_str(d):
        return {k: str(v) for k, v in d.items()}
    if OUT.exists():
        back = h9.read_file(OUT)
        same = [{k: v for k, v in b.items() if k not in FILL} for b in back] == \
               [{k: v for k, v in as_str(d).items() if k not in FILL} for d in out]
        print(f"{OUT.relative_to(ROOT)} exists, not rewritten; equal to the recomputed rows (decision / note "
              f"ignored): {same}")
        if not same:
            sys.exit("STOP: existing review file differs from the recomputed rows. Not rewritten. Ask Manuel.")
        return 0
    with open(OUT, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, delimiter=";", quoting=csv.QUOTE_ALL)
        w.writeheader()
        w.writerows(out)
    back = h9.read_file(OUT)
    raw = OUT.read_bytes()
    assert back == [as_str(d) for d in out] and list(back[0]) == FIELDS
    bom = raw.startswith(codecs.BOM_UTF8)
    assert bom
    print(f"Wrote {OUT.relative_to(ROOT)}: {len(back)} rows, columns {FIELDS}; BOM: {bom}; separator ';'; "
          f"read back equal: True; decision / note empty: "
          f"{all(not b['decision'] and not b['note'] for b in back)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
