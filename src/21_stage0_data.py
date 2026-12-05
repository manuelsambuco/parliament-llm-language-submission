"""Run 1, stage 0: the analysis file of the TEST half, main sample, and the counts of questions.md Q1.

Input:  data/derived/speeches.csv (offline rebuild 04 --offline, 05, 07; full SHA-256 printed; its first 16
        characters checked against 64b778d4d5a328af, recorded in docs/mde-learnings.md at commit c2f2edf, the
        longest value any commit holds; no commit holds the full hash, so the one printed here is the reference
        for later stages),
        data/derived/speaker_lookup.csv (speaker_id, speaker_key only: half recomputed independently; the name column
        is never read), plan.md at HEAD (frozen list), results/03_codebook_rows.csv AT COMMIT d17e904 (git show;
        AGENTS.md rule 22: src/07 rewrites the working-tree copy during the rebuild).
Output: results/12_analysis_test_half.csv   one row per speech, test half, main sample A (superset) with the 0/1
                                            column main_B (main sample B, plan.md Data amendment), all speech types and
                                            periods; no text, no speech_id, no speaker_id, no sitting_date (Manuel):
                                            row, dep, period, halfyear, placebo_post_2019, placebo_post_2020,
                                            speech_type, row27, to_verify, side, n_tokens, marker_count
        results/12_analysis_test_half.md    filter counts, checks, Q1 counts (no marker rate)
        data/derived/run1_index.csv         row -> speech_id, dep -> speaker_id (gitignored, never committed;
                                            rebuilt deterministically: row in speech_id order, dep in speaker_id order)
Rules: never prints text, names, headings or question titles (AGENTS.md 8, 10, 18, 19); counts only.
No randomness. Usage: uv run python src/21_stage0_data.py > results/12_analysis_test_half_stdout.txt
"""

import collections
import csv
import hashlib
import importlib
import io
import subprocess
import sys
from pathlib import Path

csv.field_size_limit(10**9)
sys.path.insert(0, str(Path(__file__).resolve().parent))
L = importlib.import_module("20_run1_lib")

ROOT = L.ROOT
SCRIPT = "src/21_stage0_data.py"
OUT_CSV = L.ANALYSIS
OUT_MD = L.RESULTS / "12_analysis_test_half.md"
INDEX = L.DERIVED / "run1_index.csv"
REF_COMMIT = "d17e904"
SHA_PREFIX = "64b778d4d5a328af"   # docs/mde-learnings.md at commit c2f2edf (AGENTS.md rule 22)
SHA_COMMIT = "c2f2edf"
COLS = ["row", "dep", "period", "halfyear", "placebo_post_2019", "placebo_post_2020", "speech_type", "row27",
        "to_verify", "side", "n_tokens", "marker_count", "main_B"]
REF_12B = "fe66e61"   # commit of results/12b_main_sample_options.md checked against (AGENTS.md rule 22)
XIX_START = "2022-10-13"
CSV_HEADER = (L.header(SCRIPT) + "; test half; rows = literal main sample A (plan.md Data, sensitivity superset); "
              "main_B = 1 for the main sample B (plan.md Data, amendment of 3 Dec 2026), used by every model; all "
              "speech types and periods; no speech_id, speaker_id "
              "or sitting_date (Manuel): dep = file-local deputy index (D001... in speaker_id order), row = 1..N in "
              "speech_id order, mapping in data/derived/run1_index.csv (not committed). NOT anonymised: row order "
              "follows speech_id, and halfyear + n_tokens + speech_type identify most speeches in the public record; "
              "R: read.csv(skip = 1)")

CHOICES = [
    "The file keeps all speech types and the ramp period; the models filter to prepared and spontaneous "
    "(plan.md Test), so R can reproduce every filter.",
    "No speech_id, speaker_id or sitting_date in the committed file (Manuel, run 1 plan). This is NOT "
    "anonymisation: row follows speech_id order, and halfyear + n_tokens + speech_type identify most speeches in the "
    "public record (2,569 of 3,320 rows are unique on halfyear + n_tokens alone, counted in the stage-0 review); "
    "speaker_id, an unsalted truncated SHA-256 of the public idPersona, would be reversible. The two placebo stages "
    "need the "
    "date only through two cut-offs, so two 0/1 flags replace it (1 for every sitting on or after the fake launch "
    "date, also outside pre; stage 4 uses pre rows only).",
    "to_verify = codebook v1 rows 2.4, 2.10, 2.11 and Step 3 end-of-sitting interventions and commemoration "
    "(Manuel). Step 3 'government communications' is labelled prepared without '(to verify)' in codebook v1, the same "
    "situation as row 2.4: not flagged; a limit of the to-verify robustness check.",
    "halfyear: calendar half-year of the sitting date, except ramp sittings of 30 Nov - 31 Dec 2022, which go to "
    "2023H1 (plan.md Event study); 2026H2 holds Jul - Sep 2026 only.",
    "Q1 counts are given for all speeches (both halves), the test half, main sample A (sensitivity superset) and "
    "main sample B (the main sample), with prepared / spontaneous within A and B. Deputies 'in both pre and late' "
    "are counted with the literal definition (>= 1 final speech in pre and in late, as in_main_sample of src/07) "
    "and with the definition of B (>= 1 pre speech in the XVIII and >= 1 speech in late).",
    "One file for both samples: the rows are main sample A (needed for the stage-2 sensitivity line) and the 0/1 "
    "column main_B marks main sample B (plan.md Data amendment); every model filters main_B = 1 except the A "
    "sensitivity line. main_B is appended as the last column; every other column and row is unchanged from the "
    "file at commit fe66e61.",
    "main_B: the deputy has >= 1 pre speech with legislature = 18 (asserted equal to sitting date before 13 Oct "
    "2022) among the final speeches (>= 150 tokens, any type) and is in A (>= 1 speech in late). Option B counts are "
    "checked against results/12b_main_sample_options.md at commit fe66e61, written by src/21b in this session from "
    "the same definition and shared code: a cross-check between two scripts, not an independent test.",
]


def halfyear(date, period):
    if period == "ramp" and date <= "2022-12-31":
        return "2023H1"
    return f"{date[:4]}H{1 if int(date[5:7]) <= 6 else 2}"


def full_cells(rows):
    cells = collections.defaultdict(set)
    for o in rows:
        if o["speech_type"] in L.TYPES:
            cells[o["dep"]].add((o["period"], o["speech_type"]))
    return {d for d, v in cells.items() if {(p, t) for p in ("pre", "late") for t in L.TYPES} <= v}


def xviii_late(rows):
    """Deputies with >= 1 pre speech in the XVIII legislature and >= 1 speech in late (definition of B)."""
    a, b = set(), set()
    for r in rows:
        if r["period"] == "pre" and r["legislature"] == "18":
            a.add(r["speaker_id"])
        if r["period"] == "late":
            b.add(r["speaker_id"])
    return len(a & b)


def counts(say, out):
    say("| period | prepared | spontaneous | procedural | other.unclear | all |")
    say("|---|---|---|---|---|---|")
    for p in L.PERIODS:
        c = collections.Counter(o["speech_type"] for o in out if o["period"] == p)
        say(f"| {p} | {c['prepared']} | {c['spontaneous']} | {c['procedural']} | {c['other.unclear']} | "
            f"{sum(c.values())} |")
    c = collections.Counter(o["speech_type"] for o in out)
    say(f"| all | {c['prepared']} | {c['spontaneous']} | {c['procedural']} | {c['other.unclear']} | {len(out)} |")
    say()
    say("| period | side majority | side opposition | side unknown |")
    say("|---|---|---|---|")
    for p in L.PERIODS:
        c = collections.Counter(o["side"] for o in out if o["period"] == p and o["speech_type"] in L.TYPES)
        say(f"| {p} | {c['majority']} | {c['opposition']} | {c['unknown']} |")
    say("(prepared and spontaneous speeches only)")
    pt = [o for o in out if o["speech_type"] in L.TYPES]
    say(f"Codebook flags, prepared and spontaneous speeches: row27 = 1: {sum(o['row27'] for o in pt)} (all "
        f"spontaneous); to_verify = 1: {sum(o['to_verify'] for o in pt)} (all prepared); by period, row27 "
        + str(dict(collections.Counter(o['period'] for o in pt if o['row27'])))
        + ", to_verify " + str(dict(collections.Counter(o['period'] for o in pt if o['to_verify']))))
    say(f"Deputies: {len({o['dep'] for o in out})}; with a prepared or spontaneous speech: "
        f"{len({o['dep'] for o in pt})}; with both types in both pre and late: {len(full_cells(out))} (before the "
        f"zero-marker filter of the models)")


def main():
    say = L.Out(SCRIPT)
    say("Inputs")
    h = hashlib.sha256((L.DERIVED / "speeches.csv").read_bytes()).hexdigest()
    say(f"- data/derived/speeches.csv SHA-256 {h}")
    say(f"  first 16 characters equal {SHA_PREFIX} (docs/mde-learnings.md at commit {SHA_COMMIT}, the longest value "
        f"recorded in any commit; no commit holds the full hash): {h.startswith(SHA_PREFIX)}")
    assert h.startswith(SHA_PREFIX)
    words = L.frozen_words()
    say(f"- frozen marker words read from plan.md at HEAD: {len(words)} (FROZEN, numbered 1..50)")

    with open(L.DERIVED / "speeches.csv", encoding="utf-8", newline="") as f:
        allrows = list(csv.DictReader(f))
    keys = {}
    with open(L.DERIVED / "speaker_lookup.csv", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            keys[r["speaker_id"]] = r["speaker_key"]   # the name column is never used

    # ---- codebook v1 recomputed for every speech (heading used in memory only) ----
    rowid = {}
    bad = 0
    for r in allrows:
        row, lab = L.codebook_row_v1(r)
        rowid[r["speech_id"]] = row
        bad += lab != r["speech_type"]
    say(f"- consistency check (run), not a correctness check: codebook v1 label recomputed by src/09's function "
        f"differs from speech_type (built by src/07 with the same rules): {bad} of {len(allrows)} speeches "
        f"(circular for Step 1, as noted in src/09)")
    assert bad == 0
    ref = subprocess.run(["git", "show", f"{REF_COMMIT}:results/03_codebook_rows.csv"], cwd=ROOT,
                         capture_output=True, check=True).stdout.decode()
    ref_rows = list(csv.DictReader(io.StringIO(ref.split("\n", 1)[1])))
    committed = {c["row"]: int(c["n_final_speeches"]) for c in ref_rows}
    mine = collections.Counter(rowid.values())
    diff = {k for k in set(committed) | set(mine) if committed.get(k, 0) != mine.get(k, 0)}
    say(f"- reproducibility check (run), not a correctness check: codebook rows whose speech count differs from "
        f"results/03_codebook_rows.csv at commit {REF_COMMIT} (src/07's own output from the same raw files): "
        f"{len(diff)} of {len(set(committed) | set(mine))} rows compared")
    assert not diff

    # ---- Q1 on all speeches (both halves), before any filter: counts only ----
    for r in allrows:
        r["_hy"] = halfyear(r["sitting_date"], r["period"])
    assert {r["_hy"] for r in allrows} <= set(L.HALFYEARS)
    assert all(r["_hy"] != "2022H2" or r["period"] == "pre" for r in allrows)
    q1_all = collections.Counter(r["_hy"] for r in allrows)
    q1_all_dep = collections.defaultdict(set)
    for r in allrows:
        q1_all_dep[r["_hy"]].add(r["speaker_id"])

    def pre_late(rows):
        has = collections.defaultdict(set)
        for r in rows:
            has[r["speaker_id"]].add(r["period"])
        return sum(1 for v in has.values() if {"pre", "late"} <= v), len(has)

    # ---- filters (rule 2) ----
    say()
    say("Filters (rows before -> after, reason)")
    n0 = len(allrows)
    test = [r for r in allrows if r["half"] == "test"]
    say(f"1. half = test: {n0} -> {len(test)} speeches")
    spk = {r["speaker_id"] for r in test}
    wrong = [s for s in spk if L.half_of(keys[s]) != "test"]
    say(f"   consistency check (run), circular: half recomputed from speaker_key with src/07's own half_of() for "
        f"{len(spk)} speakers; not in the test half: {len(wrong)} (shows the column was not altered, not that the "
        f"split is right)")
    assert not wrong
    q1_test = collections.Counter(r["_hy"] for r in test)
    q1_test_dep = collections.defaultdict(set)
    for r in test:
        q1_test_dep[r["_hy"]].add(r["speaker_id"])
    n1 = len(test)
    main_rows = [r for r in test if r["in_main_sample"] == "True"]
    say(f"2. in_main_sample (>= 1 speech in pre and >= 1 in late, any type; plan.md Data): {n1} -> {len(main_rows)} "
        f"speeches")
    pl, nspk = pre_late(test)
    main_spk = {r["speaker_id"] for r in main_rows}
    say(f"   consistency check (run), circular: deputies of the test half with a speech in pre and in late, "
        f"recomputed with src/07's definition: {pl}; distinct speakers in the main sample: {len(main_spk)}; equal: "
        f"{pl == len(main_spk)} (it does not test the definition: see results/12b_main_sample_options.md)")
    assert pl == len(main_spk)
    assert all(r["role"] == "deputy" and int(r["n_tokens"]) >= 150 for r in main_rows)

    # ---- main sample B (plan.md Data, amendment of 3 Dec 2026) ----
    assert all((r["legislature"] == "18") == (r["sitting_date"] < XIX_START) for r in test)
    spk_B = {s for s in main_spk if any(r["speaker_id"] == s and r["period"] == "pre" and r["legislature"] == "18"
                                        for r in main_rows)}
    rows_B = [r for r in main_rows if r["speaker_id"] in spk_B]
    say(f"3. main sample B (>= 1 pre speech in the XVIII legislature, before {XIX_START}, and >= 1 in late; plan.md "
        f"Data amendment): {len(main_rows)} -> {len(rows_B)} speeches; deputies {len(main_spk)} -> {len(spk_B)}. "
        f"Not a filter of the file: rows of A are kept and flagged main_B = 0 or 1 (A is the sensitivity superset).")
    xix_B = [r for r in rows_B if r["period"] == "pre" and r["legislature"] == "19"]
    cx = collections.Counter(r["speech_type"] for r in xix_B)
    say(f"   XIX pre speeches (13 Oct - 29 Nov 2022) of B deputies, kept in pre (plan.md amendment, limit): {len(xix_B)}; "
        f"prepared {cx['prepared']}, spontaneous {cx['spontaneous']}, procedural {cx['procedural']}, other.unclear "
        f"{cx['other.unclear']}; expected from the amendment text 27 = 24 prepared, 0 spontaneous, 3 other: "
        f"{(len(xix_B), cx['prepared'], cx['spontaneous']) == (27, 24, 0)}")

    # ---- analysis rows ----
    main_rows.sort(key=lambda r: r["speech_id"])
    assert len({r["speech_id"] for r in main_rows}) == len(main_rows)
    width = max(3, len(str(len(main_spk))))
    dep_of = {s: f"D{j + 1:0{width}d}" for j, s in enumerate(sorted(main_spk))}
    out, index = [], []
    mismatch = 0
    for i, r in enumerate(main_rows, 1):
        toks = L.tokens_with_case(r["text"])
        mismatch += len(toks) != int(r["n_tokens"])
        mc = sum(1 for w, _, _ in toks if w in words)
        row = rowid[r["speech_id"]]
        out.append({"row": i, "dep": dep_of[r["speaker_id"]], "period": r["period"], "halfyear": r["_hy"],
                    "placebo_post_2019": int(r["sitting_date"] >= "2019-11-30"),
                    "placebo_post_2020": int(r["sitting_date"] >= "2020-11-30"),
                    "speech_type": r["speech_type"], "row27": int(row == "2.7"),
                    "to_verify": int(row in L.TO_VERIFY_ROWS), "side": r["side"], "n_tokens": int(r["n_tokens"]),
                    "marker_count": mc, "main_B": int(r["speaker_id"] in spk_B)})
        index.append({"row": i, "dep": dep_of[r["speaker_id"]], "speech_id": r["speech_id"],
                      "speaker_id": r["speaker_id"]})
    say(f"   consistency check (run), circular: token count equal to n_tokens: {len(out) - mismatch} of {len(out)} "
        f"(same \\w+ tokeniser that built n_tokens in src/02; it shows only that the text was read whole)")
    assert mismatch == 0
    assert all(o["period"] in L.PERIODS and o["side"] in ("majority", "opposition", "unknown") for o in out)
    assert all(not o["row27"] or o["speech_type"] == "spontaneous" for o in out)
    assert all(not o["to_verify"] or o["speech_type"] == "prepared" for o in out)

    with open(OUT_CSV, "w", encoding="utf-8", newline="") as f:
        f.write(CSV_HEADER + "\n")
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        w.writerows(out)
    with open(INDEX, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["row", "dep", "speech_id", "speaker_id"])
        w.writeheader()
        w.writerows(index)
    say(f"Wrote {OUT_CSV.relative_to(ROOT)} ({len(out)} rows, {len(dep_of)} deputies) and "
        f"{INDEX.relative_to(ROOT)} (not committed)")

    # ---- check: unchanged columns vs the file at fe66e61 ----
    old = subprocess.run(["git", "show", f"{REF_12B}:results/12_analysis_test_half.csv"], cwd=ROOT,
                         capture_output=True, check=True).stdout.decode()
    old_rows = list(csv.DictReader(io.StringIO(old.split("\n", 1)[1])))
    same = len(old_rows) == len(out) and all(
        all(str(o[k]) == ol[k] for k in COLS if k != "main_B") for o, ol in zip(out, old_rows))
    say(f"   check (run): every row and every column except main_B equal to results/12_analysis_test_half.csv at "
        f"commit {REF_12B}: {same}")
    assert same

    # ---- structure of the analysis file: counts only ----
    say()
    say("Analysis file, counts. No marker rate is printed in stage 0, but the file holds marker_count and n_tokens "
        "for every speech: the test-half outcome is computable from the commit that added this file (9c5e6c9) on.")
    for lab, sub in (("main sample B (main_B = 1), the main sample", [o for o in out if o["main_B"]]),
                     ("main sample A (all rows), sensitivity superset", out)):
        say()
        say(f"### {lab}")
        counts(say, sub)
    fullA, fullB = full_cells(out), full_cells([o for o in out if o["main_B"]])
    say()
    say(f"Deputies with both types in both pre and late: A {len(fullA)}, B {len(fullB)}; same set: {fullA == fullB}")

    # ---- check: B counts vs results/12b at fe66e61 (cross-check, same definition and shared code) ----
    t12b = subprocess.run(["git", "show", f"{REF_12B}:results/12b_main_sample_options.md"], cwd=ROOT,
                          capture_output=True, check=True).stdout.decode()
    sec = t12b.split("## test half", 1)[1].split("## derivation half", 1)[0]
    ref_B = [int(x) for x in [ln for ln in sec.splitlines() if ln.startswith("| B |")][0].strip("|").split("|")[1:]]
    pB = [o for o in out if o["main_B"] and o["speech_type"] in L.TYPES]
    cB = collections.Counter((o["period"], o["speech_type"]) for o in pB)
    mine_B = [len(spk_B), sum(o["main_B"] for o in out), len(pB)] + [cB[(p, t)] for p in L.PERIODS
                                                                      for t in L.TYPES] + [len(fullB)]
    say(f"Cross-check (run) of main_B against option B of results/12b_main_sample_options.md at commit {REF_12B} "
        f"(deputies, speeches all types, prepared or spontaneous, six period x type cells, deputies with both types "
        f"in pre and late): equal: {mine_B == ref_B} ({mine_B[0]} deputies, {mine_B[2]} prepared or spontaneous, "
        f"{mine_B[-1]} with both types in pre and late). Not independent: same definition, src/20 and src/16.")
    assert mine_B == ref_B

    # ---- Q1 ----
    say()
    say("questions.md Q1: speeches and deputies per half-year (counts only)")
    q1_main = collections.Counter(o["halfyear"] for o in out)
    q1_main_dep = collections.defaultdict(set)
    by_type = collections.Counter((o["halfyear"], o["speech_type"]) for o in out)
    dep_type = collections.defaultdict(set)
    for o in out:
        q1_main_dep[o["halfyear"]].add(o["dep"])
        dep_type[(o["halfyear"], o["speech_type"])].add(o["dep"])
    say("| half-year | all: speeches | all: deputies | test half: speeches | test half: deputies | main A: "
        "speeches | main A: deputies | main A prepared: speeches / deputies | main A spontaneous: speeches "
        "/ deputies |")
    say("|---|---|---|---|---|---|---|---|---|")
    for hy in L.HALFYEARS:
        say(f"| {hy}{' (ref.)' if hy == '2022H1' else ''} | {q1_all[hy]} | {len(q1_all_dep[hy])} | {q1_test[hy]} | "
            f"{len(q1_test_dep[hy])} | {q1_main[hy]} | {len(q1_main_dep[hy])} | {by_type[(hy, 'prepared')]} / "
            f"{len(dep_type[(hy, 'prepared')])} | {by_type[(hy, 'spontaneous')]} / "
            f"{len(dep_type[(hy, 'spontaneous')])} |")
    say(f"| total | {len(allrows)} | {len({r['speaker_id'] for r in allrows})} | {len(test)} | {len(spk)} | {len(out)} "
        f"| {len(dep_of)} | {sum(by_type[(h, 'prepared')] for h in L.HALFYEARS)} | "
        f"{sum(by_type[(h, 'spontaneous')] for h in L.HALFYEARS)} |")
    say("Deputies counted once per half-year; the total row counts distinct deputies over the whole window. "
        "Main A = literal main sample (sensitivity superset).")
    say()
    say("Main sample B (the main sample), test half:")
    say("| half-year | speeches | deputies | prepared: speeches / deputies | spontaneous: speeches / deputies |")
    say("|---|---|---|---|---|")
    oB = [o for o in out if o["main_B"]]
    for hy in L.HALFYEARS:
        sel = [o for o in oB if o["halfyear"] == hy]
        pr = [o for o in sel if o["speech_type"] == "prepared"]
        sp = [o for o in sel if o["speech_type"] == "spontaneous"]
        say(f"| {hy}{' (ref.)' if hy == '2022H1' else ''} | {len(sel)} | {len({o['dep'] for o in sel})} | "
            f"{len(pr)} / {len({o['dep'] for o in pr})} | {len(sp)} / {len({o['dep'] for o in sp})} |")
    say(f"| total | {len(oB)} | {len({o['dep'] for o in oB})} | "
        f"{sum(o['speech_type'] == 'prepared' for o in oB)} | {sum(o['speech_type'] == 'spontaneous' for o in oB)} |")
    pa, na = pre_late(allrows)
    pd_ = pre_late([r for r in allrows if r["half"] == "derivation"])
    ba = xviii_late(allrows)
    bd = xviii_late([r for r in allrows if r["half"] == "derivation"])
    bt = xviii_late(test)
    say()
    say(f"Deputies with >= 1 speech in pre and >= 1 in late (literal, A): all speeches {pa} of {na} speakers; test "
        f"half {pl} of {nspk}; derivation half {pd_[0]} of {pd_[1]}.")
    say(f"Deputies with >= 1 pre speech in the XVIII and >= 1 speech in late (B): all speeches {ba}; test half {bt}; "
        f"derivation half {bd}.")
    assert bt == len(spk_B)

    say()
    say("Choices plan.md does not cover (listed for Manuel)")
    for c in CHOICES:
        say(f"- {c}")
    say.write(OUT_MD)


if __name__ == "__main__":
    main()
