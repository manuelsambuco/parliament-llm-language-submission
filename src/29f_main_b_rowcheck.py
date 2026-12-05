"""Row-by-row check of main sample B in results/12_analysis_test_half.csv (critic finding 1: B was verified only
through counts). Independent of src/20-28: rebuilds the test-half A rows from data/derived/speeches.csv, aligns them
with the rows of results/12 by speech_id order (checked on period, speech_type and n_tokens of every row), recomputes
B from its definition in plan.md (Data, amendment of 3 Dec 2026: at least one pre speech in the XVIII legislature,
i.e. legislature 18, and at least one late speech) and compares it with main_B row by row. Also checks that the
file-local deputy index `dep` follows sorted speaker_id. Counts only (AGENTS.md rules 8, 10).
Usage: uv run python src/29f_main_b_rowcheck.py
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HEADER = ("# tool: Claude Code on the web; model: claude-opus-5-5 (advisor session, 5 Dec 2026); "
          "script: src/29f_main_b_rowcheck.py; inputs: data/derived/speeches.csv, results/12_analysis_test_half.csv")
csv.field_size_limit(2**31 - 1)


def main():
    sp = [r for r in csv.DictReader(open(ROOT / "data/derived/speeches.csv", encoding="utf-8"))
          if r["half"] == "test" and r["in_main_sample"] in ("True", "true", "1")]
    sp.sort(key=lambda r: r["speech_id"])
    with open(ROOT / "results/12_analysis_test_half.csv", encoding="utf-8") as f:
        next(f)
        res = list(csv.DictReader(f))
    assert len(sp) == len(res), (len(sp), len(res))
    mism = sum(1 for a, b in zip(sp, res) if (a["period"], a["speech_type"], a["n_tokens"]) != (b["period"], b["speech_type"], b["n_tokens"]))
    pre18, late = set(), set()
    for r in sp:
        if r["period"] == "pre" and r["legislature"] == "18":
            pre18.add(r["speaker_id"])
        if r["period"] == "late":
            late.add(r["speaker_id"])
    b_ids = pre18 & late
    diff_b = sum(1 for a, b in zip(sp, res) if (a["speaker_id"] in b_ids) != (b["main_B"] == "1"))
    deps = sorted({r["speaker_id"] for r in sp})
    dep_of = {s: f"D{i:03d}" for i, s in enumerate(deps, 1)}
    diff_dep = sum(1 for a, b in zip(sp, res) if dep_of[a["speaker_id"]] != b["dep"])
    n_b_rows = sum(1 for b in res if b["main_B"] == "1")
    out = [HEADER, "", "# Main sample B checked row by row", "",
           f"- test-half rows of sample A rebuilt from speeches.csv: {len(sp)}; rows in results/12: {len(res)}",
           f"- rows whose period, speech_type or n_tokens differ after alignment by speech_id order: {mism} (pass if 0)",
           f"- deputies in B by definition (pre speech in legislature 18 and a late speech): {len(b_ids)}; rows with main_B = 1 in results/12: {n_b_rows}",
           f"- rows whose main_B differs from B recomputed by definition: {diff_b} (pass if 0)",
           f"- rows whose `dep` differs from the index of sorted speaker_id: {diff_dep} (pass if 0)",
           "", "Run, not traced (AGENTS.md rule 20). Independent of the run-1 code; it shares data/derived/speeches.csv "
           "with run 1, so an error in the build itself would not show here."]
    (ROOT / "results/26_main_b_rowcheck.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out[3:9]))


if __name__ == "__main__":
    main()
