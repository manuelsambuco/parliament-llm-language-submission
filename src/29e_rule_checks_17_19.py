"""data/README.md rules 17-19 (added 5 Dec 2026), run on data/derived/speeches.csv -> results/25_rule_checks_17_19.md.
17: number of speeches with an empty `group` (a report, not a pass/fail rule).
18: `agenda_id` matches A followed by three digits.
19: `in_main_sample` is true exactly for speakers with at least one pre and one late speech.
Counts only (AGENTS.md rules 8, 10).
Usage: uv run python src/29e_rule_checks_17_19.py
"""
import collections
import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HEADER = ("# tool: Claude Code on the web; model: claude-opus-5-5 (advisor session, 5 Dec 2026); "
          "script: src/29e_rule_checks_17_19.py; input: data/derived/speeches.csv")
csv.field_size_limit(2**31 - 1)


def main():
    rows = list(csv.DictReader(open(ROOT / "data/derived/speeches.csv", encoding="utf-8")))
    n = len(rows)
    empty_group = [r for r in rows if not r["group"].strip()]
    eg_by = collections.Counter((r["legislature"], r["period"]) for r in empty_group)
    bad_agenda = [r for r in rows if not re.fullmatch(r"A\d{3}", r["agenda_id"])]
    periods = collections.defaultdict(set)
    for r in rows:
        periods[r["speaker_id"]].add(r["period"])
    expected = {s: ("pre" in p and "late" in p) for s, p in periods.items()}
    flag_values = collections.Counter(r["in_main_sample"] for r in rows)
    truthy = {"true", "True", "1"}
    bad_main = [r for r in rows if (r["in_main_sample"] in truthy) != expected[r["speaker_id"]]]
    spk_bad = len({r["speaker_id"] for r in bad_main})
    out = [HEADER, "", "# data/README.md rules 17-19 on the full build", "", f"Speeches: {n}; speakers: {len(periods)}.", "",
           "| rule | check | result |", "|---|---|---|",
           f"| 17 | speeches with an empty `group` (report) | {len(empty_group)} of {n} |",
           f"| 18 | `agenda_id` not matching A + three digits | {len(bad_agenda)} (pass if 0) |",
           f"| 19 | speeches whose `in_main_sample` differs from 'speaker has a pre and a late speech' | {len(bad_main)} speeches, {spk_bad} speakers (pass if 0) |",
           "", f"Values of `in_main_sample`: {dict(flag_values)}.",
           "", "Empty `group` by legislature and period: " + (", ".join(f"{k[0]}/{k[1]}: {v}" for k, v in sorted(eg_by.items())) or "none") + "."]
    (ROOT / "results" / "25_rule_checks_17_19.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out[3:]))


if __name__ == "__main__":
    main()
