"""Hand-label round 2: 50 more stratified, blind speeches (plan.md Verification item 6; codebook.md
"Hand-label round 2"). Pre-registered in commit 7125774 before this script was written or run.

Input:  data/derived/speeches.csv (via src/09_hand_label_sample.py's load()), results/03_codebook_rows.csv
        (for 09's check), labels/hand_labels_50.csv and labels/hand_labels_50_part2.csv (speech_id only)
Output: labels/hand_labels_round2.csv        speech_id;text;label (label empty), UTF-8 with BOM, ';'
                                              separator, all fields quoted, rows in random order (09's
                                              write_file). Nothing else per speech.
        results/05_hand_label_round2_strata.csv  per stratum: full pool N_h, pool left after the 100,
                                              sampled in round 2, weight N_h / sampled for round 2 alone
                                              (N_h = full pool, as pre-registered in plan.md item 6)
        stdout: counts only (results/05_hand_label_round2_stdout.txt)
        A round-2 file that exists is never rewritten: its speech_id column is compared with the draw.

Pool: as in 09 (deputy speeches, derivation half, pre, n_tokens >= 150, labelled prepared or spontaneous),
minus the 100 speeches of parts 1 and 2.
Quotas (pre-registered): prepared 25; the 25 rule-spontaneous speeches split across row_2.6, row_2.7 and
other_spontaneous in proportion to the pool sizes left after the 100, by largest remainder. The script
computes the split and stops if it is not 14 / 9 / 2.
Draw: random.Random(20595). The calls of 09.draw() for parts 1 and 2 are repeated here unchanged, and the
result is asserted equal to 09.draw() and to both committed files; the same stream then continues: strata in
09's order (row_2.6, row_2.7, other_spontaneous, prepared), rng.sample over the sorted speech_ids not in
parts 1-2, then rng.shuffle of the 50. 09 was not modified when this script was written; on 2 Dec 2026 its
codebook_row() was pinned to codebook v0.2 (the strata) when the codebook was frozen as version 1, so this draw
is unchanged (checked with --check).

The stratum and rule label of each round-2 speech are never printed or written; draw_round2() rebuilds them
in memory for a later analysis script.

Usage: uv run python src/13_hand_label_round2.py            write the file if missing, check it if present
       uv run python src/13_hand_label_round2.py --check    check all three label files, counts only

Never prints speech text, names, headings or question titles.
"""

import collections
import csv
import importlib
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
h9 = importlib.import_module("09_hand_label_sample")

ROOT = h9.ROOT
RESULTS = h9.RESULTS
OUT3 = ROOT / "labels" / "hand_labels_round2.csv"
HEADER = ("# tool: Claude Code on the web (CLI 2.1.333); model: claude-opus-5-5 "
          "(configured and last served, per get_session; effort high); script: src/13_hand_label_round2.py")
N_PREPARED = 25
N_SPONTANEOUS = 25
SPONT_STRATA = ["row_2.6", "row_2.7", "other_spontaneous"]
PREREGISTERED = {"row_2.6": 14, "row_2.7": 9, "other_spontaneous": 2, "prepared": 25}


def largest_remainder(sizes, total):
    """Split `total` across the keys of `sizes` in proportion to the values (Hamilton method).

    Ties in the remainder are broken by the order of the keys (09's strata order)."""
    tot = sum(sizes.values())
    exact = {k: total * v / tot for k, v in sizes.items()}
    out = {k: int(e) for k, e in exact.items()}
    left = total - sum(out.values())
    order = sorted(sizes, key=lambda k: -(exact[k] - out[k]))  # stable sort keeps key order on ties
    for k in order[:left]:
        out[k] += 1
    return out, exact


def draw_round2(pool, rule):
    """Return (part1, part2, round2 ids in file order, {speech_id: (stratum, row, rule label)} for round 2,
    {stratum: full N_h}, {stratum: N_h left after the 100}, {stratum: quota}).

    Kept in memory only; never print or write the info dict."""
    by = collections.defaultdict(list)
    for r in pool:
        by[h9.stratum_of(*rule[r["speech_id"]])].append(r["speech_id"])
    rng = random.Random(h9.SEED)
    # Parts 1 and 2: the same calls as 09.draw(), in the same order (asserted equal in main()).
    part1 = []
    for name, quota, _ in h9.STRATA:
        part1 += rng.sample(sorted(by[name]), quota)
    rng.shuffle(part1)
    done = set(part1)
    part2 = []
    for name, quota, _ in h9.STRATA:
        part2 += rng.sample(sorted(s for s in by[name] if s not in done), quota)
    rng.shuffle(part2)
    done |= set(part2)
    # Round 2: same stream, continued.
    left = {name: [s for s in sorted(by[name]) if s not in done] for name, _, _ in h9.STRATA}
    sizes_left = {name: len(left[name]) for name, _, _ in h9.STRATA}
    quotas, _ = largest_remainder({k: sizes_left[k] for k in SPONT_STRATA}, N_SPONTANEOUS)
    quotas["prepared"] = N_PREPARED
    if quotas != PREREGISTERED:
        sys.exit(f"STOP: computed quotas {quotas} differ from the pre-registered {PREREGISTERED}. Ask Manuel.")
    round2 = []
    for name, _, _ in h9.STRATA:
        if sizes_left[name] < quotas[name]:
            sys.exit(f"STOP: stratum {name} has {sizes_left[name]} speeches left, fewer than {quotas[name]}.")
        round2 += rng.sample(left[name], quotas[name])
    rng.shuffle(round2)
    info = {s: (h9.stratum_of(*rule[s]), rule[s][0], rule[s][1]) for s in round2}
    sizes_full = {name: len(by[name]) for name, _, _ in h9.STRATA}
    return part1, part2, round2, info, sizes_full, sizes_left, quotas


def main():
    print(HEADER + " (stdout)")
    pool, rule = h9.load()
    part1, part2, round2, info, sizes_full, sizes_left, quotas = draw_round2(pool, rule)

    # Parts 1 and 2 reproduced exactly: equal to 09.draw() and to the committed files.
    p1, p2, _, _ = h9.draw(pool, rule)
    same = part1 == p1 and part2 == p2
    print(f"Parts 1 and 2 as reproduced here equal src/09 draw(): {same}")
    assert same
    ok12 = [h9.check_file(p, ids) for p, ids in ((h9.OUT1, part1), (h9.OUT2, part2))]
    assert all(ok12)

    # Round 2 checks: counts only.
    pool_by_id = {r["speech_id"]: r for r in pool}
    assert len(round2) == len(set(round2)) == N_PREPARED + N_SPONTANEOUS
    assert not set(round2) & (set(part1) | set(part2))
    got = collections.Counter(info[s][0] for s in round2)
    assert all(got[k] == v for k, v in quotas.items())
    assert all(pool_by_id[s]["role"] == "deputy" and pool_by_id[s]["half"] == "derivation"
               and pool_by_id[s]["period"] == "pre" and int(pool_by_id[s]["n_tokens"]) >= 150
               and pool_by_id[s]["sitting_date"] <= h9.CUTOFF for s in round2)
    print(f"Round 2 draw: {len(round2)} speeches, overlap with parts 1-2: 0; quotas met: True; "
          f"all deputy / derivation / pre / >= 150 tokens / dated <= {h9.CUTOFF}: True")

    if "--check" in sys.argv:
        ok3 = h9.check_file(OUT3, round2) if OUT3.exists() else False
        print(f"--check: all three label files equal the draw: {all(ok12) and ok3}")
        return 0 if ok3 else 1

    print("Pool left after the 100 (rows before -> after, reason):")
    n_pool = len(pool)
    print(f"  exclude the 100 speeches of parts 1 and 2 (already labelled): {n_pool} -> {sum(sizes_left.values())}")
    _, exact = largest_remainder({k: sizes_left[k] for k in SPONT_STRATA}, N_SPONTANEOUS)
    print("Strata (full pool N_h; left after the 100; exact proportional share of 25; quota):")
    out = []
    for name, _, defn in h9.STRATA:
        share = f"{exact[name]:.3f}" if name in exact else "-"
        print(f"  {name}: N_h = {sizes_full[name]}, left = {sizes_left[name]}, share = {share}, "
              f"quota = {quotas[name]}")
        out.append({"stratum": name, "definition": defn, "pool_size_N_h": sizes_full[name],
                    "pool_left_after_100": sizes_left[name], "proportional_share_of_25": share,
                    "sampled_round2": quotas[name],
                    "weight_round2_alone_N_h_over_sampled": round(sizes_full[name] / quotas[name], 4)})
    print(f"  pool total: {sum(sizes_full.values())}; left: {sum(sizes_left.values())}; "
          f"sampled in round 2: {len(round2)}")
    with open(RESULTS / "05_hand_label_round2_strata.csv", "w", newline="") as f:
        f.write(HEADER + "\n")
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)

    if OUT3.exists():
        if not h9.check_file(OUT3, round2):
            sys.exit(f"STOP: {OUT3.relative_to(ROOT)} differs from the draw. Not rewritten. Ask Manuel.")
    else:
        h9.write_file(OUT3, round2, {r["speech_id"]: r["text"] for r in pool})
    with open(ROOT / "labels" / "hand_labels_input.csv", newline="") as f:
        old = {r["speech_id"] for r in csv.DictReader(f)}
    print(f"Overlap with labels/hand_labels_input.csv (150, superseded, never labelled): "
          f"{len(old & set(round2))} speech_ids (not excluded, as in parts 1 and 2)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
