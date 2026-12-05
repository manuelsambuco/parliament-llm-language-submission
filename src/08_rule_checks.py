"""Phase 3, step 5: run every rule of data/README.md as a check on the derived files.

Input:  data/derived/speeches.csv, sittings.csv, turns.csv, speaker_lookup.csv, label_classes.csv
Output: results/03_rule_checks.csv                 rule, check, result, n_violating, note
        results/03_sittings_without_speeches.csv   rule 11: sampled sittings with no speech, with a reason
Independent of src/07_full_build.py where possible: tokens and periods are recomputed from scratch.
Prints rule numbers, counts and IDs only. Never prints names or speech text.
"""

import collections
import csv
import re
import sys
import unicodedata
from pathlib import Path

csv.field_size_limit(10**9)
ROOT = Path(__file__).resolve().parents[1]
DERIVED = ROOT / "data" / "derived"
RESULTS = ROOT / "results"
HEADER = ("# tool: Claude Code on the web (CLI 2.1.334); model: claude-opus-5-5 "
          "(configured and last served, per get_session; effort high); script: src/08_rule_checks.py")
TOKEN_RE = re.compile(r"\w+", re.UNICODE)
LEG_DATES = {"18": ("2018-03-23", "2022-10-12"), "19": ("2022-10-13", "9999-12-31")}


# Italian function words that are also tokens of some surnames (e.g. a surname starting "Dell'"):
# never treated as name tokens, otherwise every "dell'articolo" heading is masked.
NAME_STOP = {"DELL", "DELLA", "DELLE", "DELLO", "DEGLI", "DALL", "DALLA", "DALLE", "DAGLI", "NELL", "NELLA",
             "NELLE", "NEGLI", "SULL", "SULLA", "SULLE", "SUGLI", "ALLA", "ALLE", "AGLI", "COME", "PER", "CON"}


def norm(s):
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", s).strip().upper()


def main():
    print("\n" + HEADER + " (stdout)")
    sp = list(csv.DictReader(open(DERIVED / "speeches.csv")))
    sit = {r["sitting_id"]: r for r in csv.DictReader(open(DERIVED / "sittings.csv"))}
    turns = list(csv.DictReader(open(DERIVED / "turns.csv")))
    lookup = list(csv.DictReader(open(DERIVED / "speaker_lookup.csv")))
    classes = list(csv.DictReader(open(DERIVED / "label_classes.csv")))
    out = []

    def add(rule, check, bad, note=""):
        out.append({"rule": rule, "check": check, "result": "pass" if bad == 0 else "fail",
                    "n_violating": bad, "note": note})
        print(f"  rule {rule}: {'pass' if bad == 0 else 'FAIL'} ({bad} violating) {note}")

    print(f"Step 5. Rule checks on {len(sp)} speeches")
    ids = collections.Counter(r["speech_id"] for r in sp)
    add("1", "speech_id is unique", sum(n - 1 for n in ids.values() if n > 1))

    nonnum = sum(t["speaker_key_valid"] != "True" for t in turns)
    add("2", "speaker_id and sitting_id non-empty",
        sum(not r["speaker_id"] or not r["sitting_id"] for r in sp),
        f"turns with non-numeric idPersona dropped before building: {nonnum} "
        f"(per sitting: results/03_parse_counts.csv, column n_turns_non_numeric_idpersona)")

    add("3", "every sitting_id is in sittings.csv", sum(r["sitting_id"] not in sit for r in sp))

    out_leg = sum(not (LEG_DATES[r["legislature"]][0] <= r["sitting_date"] <= LEG_DATES[r["legislature"]][1]) for r in sp)
    neq = [r["sitting_id"] for r in sp if r["sitting_id"] in sit and r["sitting_date"] != sit[r["sitting_id"]]["sitting_date_list"]]
    add("4a", "sitting_date inside its legislature's dates", out_leg)
    add("4b", "sitting_date equals the list-page date", len(neq), f"sittings: {sorted(set(neq))}" if neq else "")

    def per(d):
        return "pre" if d <= "2022-11-29" else ("ramp" if d <= "2024-12-31" else "late")
    add("5", "period matches sitting_date", sum(r["period"] != per(r["sitting_date"]) for r in sp))

    add("6", "n_tokens >= 150", sum(int(r["n_tokens"]) < 150 for r in sp))
    add("6b", "n_tokens equals a recount of \\w+ tokens in text (extra check)",
        sum(int(r["n_tokens"]) != len(TOKEN_RE.findall(r["text"])) for r in sp))

    rel = sum(r["role_label"].startswith("Relat") for r in sp)
    add("7", "role = deputy for every speech", sum(r["role"] != "deputy" for r in sp),
        f"relatore speeches kept with role deputy: {rel}")

    halves = collections.defaultdict(set)
    for r in sp:
        halves[r["speaker_id"]].add(r["half"])
    add("8", "each speaker_id has exactly one half",
        sum(len(h) != 1 or not h <= {"derivation", "test"} for h in halves.values()))

    add("9", "speech_type is one of the four labels",
        sum(r["speech_type"] not in {"prepared", "spontaneous", "procedural", "other.unclear"} for r in sp))

    def bad_rate(v):
        if v == "":
            return False
        try:
            return float(v) < 0
        except ValueError:
            return True
    add("10", "marker_rate empty or >= 0", sum(bad_rate(r["marker_rate"]) for r in sp))

    # rule 11
    have = {r["sitting_id"] for r in sp}
    sampled = [s for s, r in sit.items() if r["sampled"] == "True"]
    by_s = collections.defaultdict(list)
    for t in turns:
        by_s[t["sitting_id"]].append(t)
    rows11 = []
    for s in sorted(set(sampled) - have):
        ts = by_s.get(s, [])
        dep = [t for t in ts if t["anchor_is_presidente"] == "False" and t["speaker_key_valid"] == "True"
               and t["paren_type"] != "government" and t["label"] not in {"Segretario", "Segretaria"}]
        if sit[s]["report_status"] not in {"cached", "downloaded"}:
            reason = f"report not available ({sit[s]['report_status']})"
        elif not ts:
            reason = "report has no speaker turns"
        elif not dep:
            reason = "only presiding / government / secretary turns"
        else:
            reason = (f"{len(dep)} deputy turns, all speeches under 150 tokens after merging "
                      f"(longest deputy turn {max(int(t['n_tokens']) for t in dep)} tokens)")
        rows11.append({"sitting_id": s, "sitting_date": sit[s]["sitting_date_list"], "n_turns": len(ts),
                       "reason": reason})
    with open(RESULTS / "03_sittings_without_speeches.csv", "w", newline="") as f:
        f.write(HEADER + "\n")
        w = csv.DictWriter(f, fieldnames=["sitting_id", "sitting_date", "n_turns", "reason"])
        w.writeheader()
        w.writerows(rows11)
    out.append({"rule": "11", "check": "every sampled sitting has >= 1 speech, else listed with a reason",
                "result": "pass (all listed with a reason)" if rows11 else "pass",
                "n_violating": len(rows11),
                "note": "sampled sittings without a speech, listed in results/03_sittings_without_speeches.csv"})
    print(f"  rule 11: {len(rows11)} sampled sittings without a speech, each listed with a reason")

    # rule 12: names in columns other than text, stage_directions and phase (data/README.md, Manuel 18 Nov 2026:
    # those two hold names by construction and stay in gitignored derived files). Two tests: the full name as in
    # the link title, and the surname alone (the all-caps words of the link title, 4+ letters, function words
    # excluded). The surname test is an upper bound: a surname that is also a common word is counted too.
    # Hits in the two excluded columns are still counted and reported in the note; they do not fail the rule.
    full = {norm(r["name"]) for r in lookup if r["name"].strip()}
    sur = {norm(w) for r in lookup for w in r["name"].split()
           if w.isupper() and len(w) >= 4 and norm(w) not in NAME_STOP}
    exempt = {"text", "stage_directions", "phase"}
    full_hits, sur_hits, bad12 = collections.Counter(), collections.Counter(), set()
    for r in sp:
        for c in [c for c in sp[0] if c != "text"]:
            nv = norm(r[c])
            if not nv:
                continue
            if any(n in nv for n in full):
                full_hits[c] += 1
                if c not in exempt:
                    bad12.add(r["speech_id"])
            if {norm(w) for w in re.findall(r"\w+", r[c])} & sur:
                sur_hits[c] += 1
                if c not in exempt:
                    bad12.add(r["speech_id"])
    add("12", "no speaker name (full name or surname from the lookup) in any column other than text, "
        "stage_directions and phase", len(bad12),
        f"speeches with a full name, by column: {dict(full_hits)}; speeches with a surname token "
        f"(upper bound, includes surnames that are common words), by column: {dict(sur_hits)}; "
        f"stage_directions and phase are exempt (names by construction; gitignored derived file)")

    add("13a", "paren_type is one of group / role / government / other.unclear",
        sum(r["paren_type"] not in {"group", "role", "government", "other.unclear"} for r in sp))
    known = {(c["label_kind"], c["label"]) for c in classes}
    miss = sum(1 for r in sp if (r["paren_label"] and ("bracket", r["paren_label"]) not in known)
               or (r["role_label"] and ("italic", r["role_label"]) not in known))
    add("13b", "every paren_label and role_label is in data/derived/label_classes.csv", miss)

    k2i = collections.defaultdict(set)
    i2k = collections.defaultdict(set)
    for r in lookup:
        k2i[r["speaker_key"]].add(r["speaker_id"])
        i2k[r["speaker_id"]].add(r["speaker_key"])
    add("14", "speaker_id <-> speaker_key one-to-one in the lookup",
        sum(len(v) != 1 for v in k2i.values()) + sum(len(v) != 1 for v in i2k.values()),
        f"speech speaker_ids missing from the lookup: {len({r['speaker_id'] for r in sp} - set(i2k))}")
    add("15", "speaker_key is numeric", sum(not r["speaker_key"].isdigit() for r in lookup))

    add("side", "side is majority / opposition / unknown (extra check, data/README.md)",
        sum(r["side"] not in {"majority", "opposition", "unknown"} for r in sp))

    with open(RESULTS / "03_rule_checks.csv", "w", newline="") as f:
        f.write(HEADER + "\n")
        w = csv.DictWriter(f, fieldnames=["rule", "check", "result", "n_violating", "note"])
        w.writeheader()
        w.writerows(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
