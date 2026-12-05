"""Hand check of 15 parsed speeches against the original pages (plan.md Verification item 2;
docs/session-log.md: reduced to 15 speeches of the full sample).

Draw: 5 speeches per period (pre, ramp, late) from data/derived/speeches.csv, all speakers and both
halves, all speech types; random.Random(20595).sample over the speech_ids of each period sorted
alphabetically, periods in the order pre, ramp, late. 5 per period (instead of a simple random draw of
15) so that both legislatures and every period are covered.

Writes
  results/21_hand_check_sample.csv   committed: the 15 speeches, no text and no names
  labels/hand_check_15.csv           committed: the checklist Manuel fills in (no text, no names)
  data/derived/hand_check_local.csv  gitignored, for Manuel only, never printed: adds the speaker's
                                     name and the first and last 15 words, so the speech can be found
                                     on the original page (Ctrl+F)
Prints counts only (AGENTS.md rules 8, 10).

Usage: uv run python src/29_hand_check_sample.py
"""
import csv
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DERIVED = ROOT / "data" / "derived"
SEED = 20595
PER_PERIOD = 5
URL = "https://documenti.camera.it/leg{leg}/resoconti/assemblea/html/sed{sed}/stenografico.htm"
HEADER = ("# tool: Claude Code on the web; model: claude-opus-5-5 (advisor session, 5 Dec 2026); "
          "script: src/29_hand_check_sample.py")
TOKEN = re.compile(r"\w+")

csv.field_size_limit(min(sys.maxsize, 2**31 - 1))  # Windows: C long is 32-bit


def main():
    with open(DERIVED / "speeches.csv", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    print(f"speeches.csv: {len(rows)} rows")
    by_id = {r["speech_id"]: r for r in rows}
    assert len(by_id) == len(rows), "speech_id not unique"

    drawn = []
    rng = random.Random(SEED)
    for period in ("pre", "ramp", "late"):
        pool = sorted(r["speech_id"] for r in rows if r["period"] == period)
        pick = rng.sample(pool, PER_PERIOD)
        print(f"period {period}: pool {len(pool)}, drawn {len(pick)}")
        drawn += [(period, s) for s in pick]

    names = {}
    with open(DERIVED / "speaker_lookup.csv", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            names[r["speaker_id"]] = r["name"]

    sample, local, checklist = [], [], []
    for k, (period, sid) in enumerate(drawn, 1):
        r = by_id[sid]
        leg, sed = r["sitting_id"].split("-")
        url = URL.format(leg=leg, sed=sed)
        n_sd = len([x for x in r["stage_directions"].split(" | ") if x.strip()]) if r["stage_directions"] else 0
        sample.append([k, sid, r["sitting_id"], r["sitting_date"], period, r["agenda_id"], r["agenda_type"],
                       r["role"], r["speech_type"], r["n_tokens"], n_sd, url])
        toks = TOKEN.findall(r["text"])
        local.append([k, sid, url, names.get(r["speaker_id"], ""), r["group"],
                      " ".join(toks[:15]), " ".join(toks[-15:]), r["n_tokens"]])
        checklist.append([k, sid, url, "", "", "", "", "", "", ""])

    with open(ROOT / "results" / "21_hand_check_sample.csv", "w", encoding="utf-8", newline="") as f:
        f.write(HEADER + "; the 15 speeches drawn for the hand check, no text and no names\n")
        w = csv.writer(f)
        w.writerow(["check_no", "speech_id", "sitting_id", "sitting_date", "period", "agenda_id", "agenda_type",
                    "role", "speech_type", "n_tokens", "n_stage_directions", "url"])
        w.writerows(sample)

    with open(ROOT / "labels" / "hand_check_15.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["check_no", "speech_id", "url", "speaker_ok", "start_ok", "end_ok",
                    "nothing_missing_inside", "stage_directions_removed", "speech_type_plausible", "notes"])
        w.writerows(checklist)

    with open(DERIVED / "hand_check_local.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["check_no", "speech_id", "url", "speaker_name", "group", "first_15_words", "last_15_words",
                    "n_tokens"])
        w.writerows(local)

    print(f"Wrote results/21_hand_check_sample.csv ({len(sample)} rows), labels/hand_check_15.csv "
          f"({len(checklist)} rows), data/derived/hand_check_local.csv ({len(local)} rows, gitignored, "
          f"not printed)")


if __name__ == "__main__":
    main()
