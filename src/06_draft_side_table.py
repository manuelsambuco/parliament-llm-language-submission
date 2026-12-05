"""Phase 3, step 7: draft data/side_table.csv (group label x government -> majority / opposition).

Built from the government table in plan.md. Manuel checks every row. The script NEVER overwrites
an existing data/side_table.csv (his edits would be lost); delete it by hand to redraft.

Input:  data/derived/turns.csv (bracket labels of non-PRESIDENTE turns with a numeric idPersona)
Output: data/side_table.csv  group_label, government, side, basis, n_turns

Draft rules (agent's reading of plan.md; every row to be checked):
- government on the sitting date: Conte I until 4 Sep 2019; Conte II 5 Sep 2019 - 12 Feb 2021;
  Draghi 13 Feb 2021 - 12 Oct 2022 (XVIII); none 13 - 21 Oct 2022 (XIX); Meloni from 22 Oct 2022.
- a label recognised as a listed majority group -> majority;
- Conte I, Conte II, Meloni: a recognised non-Misto group not listed -> opposition;
- Draghi: FdI -> opposition, every other recognised non-Misto group -> majority;
- Misto components (label starting 'MISTO' or 'M-'), bare MISTO: empty (not sure), except the
  Noi Moderati component under Meloni, which plan.md names as majority;
- government 'none': empty;
- a label not recognised: empty.
Prints labels and counts only (group abbreviations, no names).
"""

import collections
import csv
import datetime as dt
import re
import sys
from pathlib import Path

csv.field_size_limit(10**9)
ROOT = Path(__file__).resolve().parents[1]
DERIVED = ROOT / "data" / "derived"
OUT = ROOT / "data" / "side_table.csv"

MAJORITY = {"Conte I": {"M5S", "Lega"}, "Conte II": {"M5S", "PD", "LeU", "IV"},
            "Meloni": {"FdI", "Lega", "FI", "Noi Moderati"}}


def government(date_iso, legislature):
    d = dt.date.fromisoformat(date_iso)
    if d <= dt.date(2019, 9, 4):
        return "Conte I"
    if d <= dt.date(2021, 2, 12):
        return "Conte II"
    if int(legislature) == 18:
        return "Draghi"
    if d <= dt.date(2022, 10, 21):
        return "none"
    return "Meloni"


def is_misto(label):
    return label.startswith("MISTO") or label.startswith("M-")


def party(label):
    """Party a bracket label belongs to, or '' when not recognised."""
    core = label
    if label.startswith("MISTO-"):
        core = label[len("MISTO-"):]
    elif label.startswith("M-"):
        core = label[2:]
    if core.startswith("NM(") or core.startswith("NM-") or core == "NM":
        return "Noi Moderati"
    if is_misto(label):
        return ""
    if label == "M5S":
        return "M5S"
    if label.startswith("LEGA"):
        return "Lega"
    if label == "PD" or label.startswith("PD-"):
        return "PD"
    if label == "LEU":
        return "LeU"
    if label == "IV" or re.match(r"IV-", label):
        return "IV"
    if label == "FDI":
        return "FdI"
    if label == "FI" or label.startswith("FI-"):
        return "FI"
    return "other:" + label


def side_for(label, gov):
    if gov == "none":
        return "", "no government in office (13-21 Oct 2022)"
    p = party(label)
    misto = is_misto(label)
    if misto and not (p == "Noi Moderati" and gov == "Meloni"):
        return "", "Misto component, not sure"
    if misto:
        return "majority", "Misto component of Noi Moderati; plan.md lists Noi Moderati as Meloni majority"
    if not p:
        return "", "label not recognised"
    name = p.split(":", 1)[-1]
    if gov == "Draghi":
        if p == "FdI":
            return "opposition", "plan.md: Draghi majority is all groups except FdI"
        return "majority", f"plan.md: Draghi majority is all groups except FdI ({name})"
    if p in MAJORITY[gov]:
        return "majority", f"plan.md: {name} listed in the {gov} majority"
    return "opposition", f"plan.md: {name} not listed in the {gov} majority (non-Misto group)"


def main():
    if OUT.exists():
        print(f"{OUT.relative_to(ROOT)} exists: not overwritten (delete it by hand to redraft)")
        return 0
    n = collections.Counter()
    for t in csv.DictReader(open(DERIVED / "turns.csv")):
        if (t["label_kind"] == "bracket" and t["paren_type"] == "group" and t["anchor_is_presidente"] == "False"
                and t["speaker_key_valid"] == "True"):
            n[(t["label"], government(t["sitting_date"], t["legislature"]))] += 1
    order = {"Conte I": 0, "Conte II": 1, "Draghi": 2, "none": 3, "Meloni": 4}
    rows = []
    for (label, gov), k in sorted(n.items(), key=lambda kv: (order[kv[0][1]], kv[0][0])):
        side, basis = side_for(label, gov)
        rows.append({"group_label": label, "government": gov, "side": side, "basis": basis, "n_turns": k})
    with open(OUT, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["group_label", "government", "side", "basis", "n_turns"])
        w.writeheader()
        w.writerows(rows)
    c = collections.Counter(r["side"] or "(empty)" for r in rows)
    print(f"Wrote {OUT.relative_to(ROOT)}: {len(rows)} rows (label x government); side: {dict(c)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
