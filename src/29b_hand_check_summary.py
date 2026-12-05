"""Summary of Manuel's hand check of 15 parsed speeches (labels/hand_check_15.csv) -> results/22_hand_check_result.md.
Counts only; the notes in the checklist contain no text of speeches and no names.
Usage: uv run python src/29b_hand_check_summary.py
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HEADER = ("# tool: Claude Code on the web; model: claude-opus-5-5 (advisor session, 5 Dec 2026); "
          "script: src/29b_hand_check_summary.py; checks done by Manuel by hand against the original pages")
COLS = ["speaker_ok", "start_ok", "end_ok", "nothing_missing_inside", "stage_directions_removed", "speech_type_plausible"]


def main():
    rows = list(csv.DictReader(open(ROOT / "labels" / "hand_check_15.csv", encoding="utf-8-sig"), delimiter=";"))
    sample = {r["speech_id"]: r for r in csv.DictReader(
        (l for i, l in enumerate(open(ROOT / "results" / "21_hand_check_sample.csv", encoding="utf-8")) if i > 0))}
    assert len(rows) == 15 and all(r[c] in ("yes", "no") for r in rows for c in COLS)
    out = [HEADER, "", "# Hand check of 15 parsed speeches against the original pages", "",
           "Sample: results/21_hand_check_sample.csv (src/29_hand_check_sample.py; 5 per period, seed 20595). "
           "Checklist filled in by Manuel: labels/hand_check_15.csv.", "",
           "| check | yes | no |", "|---|---|---|"]
    out += [f"| {c} | {sum(r[c] == 'yes' for r in rows)} | {sum(r[c] == 'no' for r in rows)} |" for c in COLS]
    out += ["", "## Speeches with a 'no'", "", "| check_no | speech_id | period | speech_type (rule) | failed checks | Manuel's note |",
            "|---|---|---|---|---|---|"]
    for r in rows:
        bad = [c for c in COLS if r[c] == "no"]
        if bad:
            s = sample[r["speech_id"]]
            out.append(f"| {r['check_no']} | {r['speech_id']} | {s['period']} | {s['speech_type']} | {', '.join(bad)} | {r['notes']} |")
    (ROOT / "results" / "22_hand_check_result.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("Wrote results/22_hand_check_result.md")


if __name__ == "__main__":
    main()
