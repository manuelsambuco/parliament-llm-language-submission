"""Per-type values of the 50 frozen marker words (plan.md, Measure step 4 second amendment: the per-type values go to
results/ only after the list is FROZEN).

Run right after src/16_marker_candidates_v2.py has regenerated data/derived/ (and overwritten
labels/marker_review.csv and results/08_marker_candidates_v2.md, which are restored with git checkout afterwards and
never committed). Derivation half only; nothing from the test half is read.

Checks (stop on any failure, nothing written):
  1. (rule 22) rank and word of the regenerated labels/marker_review.csv and of
     data/derived/marker_candidates_by_type.csv equal, row by row, those of
     `git show 445b79a:labels/marker_review.csv` (all 201 rows).
  2. SHA-256 of data/derived/marker_v2_tested.csv starts with 6f7763ab (value recorded in mistakes.md, 2 Dec 2026).
  3. The frozen list is read from plan.md at HEAD (section "### Frozen marker list" up to "## Test"): it must hold
     the FROZEN line and exactly 50 rows; each (rank, word) must equal the by-type row of that rank.
Output: results/10_frozen_markers_by_type.csv: rule-15 header line, then the by-type columns as written by
src/16_marker_candidates_v2.py, for the 50 frozen words in rank order. Prints counts only, no values.
Usage: uv run python src/18_frozen_markers_by_type.py
"""

import csv
import hashlib
import io
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REVIEW = ROOT / "labels" / "marker_review.csv"
BYTYPE = ROOT / "data" / "derived" / "marker_candidates_by_type.csv"
TESTED = ROOT / "data" / "derived" / "marker_v2_tested.csv"
OUT = ROOT / "results" / "10_frozen_markers_by_type.csv"
REF_GENERATED = "445b79a"
TESTED_SHA_PREFIX = "6f7763ab"
N_FINAL = 50
HEADER = ("# tool: Claude Code on the web (CLI 2.1.335); model: claude-opus-5-5 "
          "(configured and last served, per get_session; effort medium); script: src/18_frozen_markers_by_type.py")


def fail(msg):
    print(f"STOP: {msg}")
    sys.exit(1)


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, check=True).stdout


def shown(word):
    return "[masked]" if word.startswith("[masked") else word


def compare(name, ref, rows):
    matches = sum(1 for x, y in zip(ref, rows) if x[:2] == y[:2])
    mism = [(i + 1, x[:2], y[:2]) for i, (x, y) in enumerate(zip(ref, rows)) if x[:2] != y[:2]]
    print(f"{name} vs {REF_GENERATED}: rows {len(ref)} vs {len(rows)}; matching (rank, word): {matches}; "
          f"mismatches: {len(mism) + abs(len(ref) - len(rows))}")
    for row, x, y in mism:
        print(f"  mismatch at row {row}: ({x[0]}, {shown(x[1])}) vs ({y[0]}, {shown(y[1])})")
    return not mism and len(ref) == len(rows)


def main():
    print(HEADER.replace(".py", ".py (stdout)"))
    ref = list(csv.reader(io.StringIO(git("cat-file", "blob", f"{REF_GENERATED}:labels/marker_review.csv")
                                      .decode("utf-8-sig"), newline=""), delimiter=";"))[1:]
    review = list(csv.reader(open(REVIEW, encoding="utf-8-sig", newline=""), delimiter=";"))[1:]
    bytype_all = list(csv.reader(open(BYTYPE, encoding="utf-8", newline="")))
    head, bytype = bytype_all[0], bytype_all[1:]
    if head[:2] != ["rank", "word"]:
        fail("by-type file does not start with rank, word")
    ok = compare("regenerated labels/marker_review.csv", ref, review)
    ok = compare("data/derived/marker_candidates_by_type.csv", ref, bytype) and ok
    if not ok:
        fail("rank/word check against 445b79a failed")

    h = hashlib.sha256(TESTED.read_bytes()).hexdigest()
    print(f"SHA-256 data/derived/marker_v2_tested.csv: {h}; starts with {TESTED_SHA_PREFIX}: "
          f"{h.startswith(TESTED_SHA_PREFIX)}")
    if not h.startswith(TESTED_SHA_PREFIX):
        fail("tested-words file differs from the recorded one")

    plan = git("show", "HEAD:plan.md").decode("utf-8")
    m = re.search(r"### Frozen marker list\n(.*?)\n## Test", plan, re.S)
    if not m:
        fail("no Frozen marker list section in plan.md at HEAD")
    sec = m.group(1)
    if "\nFROZEN\n" not in "\n" + sec + "\n" or "NOT FROZEN" in sec:
        fail("plan.md at HEAD is not marked FROZEN")
    frozen = [(int(a), int(b), w) for a, b, w in re.findall(r"^\| (\d+) \| (\d+) \| (\S+) \|$", sec, re.M)]
    if len(frozen) != N_FINAL or [f[0] for f in frozen] != list(range(1, N_FINAL + 1)):
        fail(f"frozen list in plan.md has {len(frozen)} rows, expected {N_FINAL} numbered 1..{N_FINAL}")
    by_rank = {int(r[0]): r for r in bytype}
    bad = [(rk, w) for _, rk, w in frozen if rk not in by_rank or by_rank[rk][1] != w]
    print(f"frozen words in plan.md at HEAD: {len(frozen)}; found in the by-type file at the same rank: "
          f"{len(frozen) - len(bad)}")
    if bad:
        fail(f"frozen (rank, word) not matching the by-type file: {bad}")

    with open(OUT, "w", encoding="utf-8", newline="") as f:
        f.write(HEADER + "\n")
        wr = csv.writer(f)
        wr.writerow(head)
        wr.writerows(by_rank[rk] for _, rk, _ in frozen)
    print(f"Wrote {OUT.relative_to(ROOT)}: {len(frozen)} rows, {len(head)} columns (values not printed)")


if __name__ == "__main__":
    main()
