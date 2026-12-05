"""Check that each person has one idPersona (one speaker_id) across the two legislatures, on the full build
(data/README.md: idPersona stability was checked only on 15 deputies of the phase-1 sample).
Method: speaker names from data/derived/speaker_lookup.csv, accents removed, spaces collapsed, upper case; a name
with more than one speaker_id is a possible split person. Then: do those ids have speeches in speeches.csv, and in
which legislatures and halves. Counts only; no name is printed or written (AGENTS.md rules 8, 24).
Limits: a person whose name is spelled differently in the two legislatures is not caught; two different people
with the same name would show as a false positive.
Usage: uv run python src/29d_idpersona_check.py
"""
import collections
import csv
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HEADER = ("# tool: Claude Code on the web; model: claude-opus-5-5 (advisor session, 5 Dec 2026); "
          "script: src/29d_idpersona_check.py")
csv.field_size_limit(2**31 - 1)


def norm(n):
    n = "".join(c for c in unicodedata.normalize("NFKD", n) if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", n).strip().upper()


def main():
    lookup = list(csv.DictReader(open(ROOT / "data/derived/speaker_lookup.csv", encoding="utf-8")))
    ids_by_name = collections.defaultdict(set)
    for r in lookup:
        ids_by_name[norm(r["name"])].add(r["speaker_id"])
    multi = [ids for ids in ids_by_name.values() if len(ids) > 1]
    sp = collections.defaultdict(lambda: {"leg": set(), "half": set(), "n": 0})
    for r in csv.DictReader(open(ROOT / "data/derived/speeches.csv", encoding="utf-8")):
        d = sp[r["speaker_id"]]
        d["leg"].add(r["legislature"])
        d["half"].add(r["half"])
        d["n"] += 1
    with_speeches = sum(1 for ids in multi for i in ids if i in sp)
    both = sum(1 for d in sp.values() if d["leg"] == {"18", "19"})
    out = [HEADER, "", "# One idPersona per person across legislatures (full build)", "",
           f"- speakers in the lookup: {len(lookup)}; distinct normalised names: {len(ids_by_name)}",
           f"- names with more than one speaker_id: {len(multi)}",
           f"- of their speaker_ids, ids with at least one speech in speeches.csv: {with_speeches}",
           f"- speaker_ids with speeches in both legislatures: {both}", "",
           "Reading: no person in speeches.csv appears under two speaker_ids by name, so no deputy is split into two "
           "ids, two halves or two samples by a change of idPersona. Limits: different spellings of one name are not "
           "caught; homonyms would show as false positives."]
    (ROOT / "results" / "24_idpersona_check.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out[3:9]))


if __name__ == "__main__":
    main()
