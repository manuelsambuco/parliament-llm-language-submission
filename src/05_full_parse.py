"""Phase 3, step 4a: parse every sampled report into turns.

Reuses parse(), classify() and speaker_id() from src/02_parse_sample.py unchanged.
Input:  data/derived/sittings.csv (from src/04_full_download.py), data/raw/leg*/sed*.html.gz
Output: data/derived/turns.csv           one row per turn (gitignored; no agenda-heading text)
        data/derived/speaker_lookup.csv  speaker_id, speaker_key, name (never printed, never committed)
        results/03_parse_counts.csv      per-sitting counts
Prints counts only. Never prints names, headings or speech text.
"""

import collections
import csv
import importlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
p2 = importlib.import_module("02_parse_sample")

ROOT, RAW, DERIVED, RESULTS = p2.ROOT, p2.RAW, p2.DERIVED, p2.RESULTS
HEADER = ("# tool: Claude Code on the web (CLI 2.1.327); model: claude-opus-5-5 "
          "(configured and last served, per get_session; effort high); script: src/05_full_parse.py")
TURN_COLS = ["sitting_id", "legislature", "sitting_date", "turn_no", "speaker_id", "speaker_key",
             "raw_idpersona_numeric", "link_legislature", "anchor_is_presidente", "label_kind", "label",
             "paren_type", "agenda_id", "agenda_type", "agenda_resumed", "agenda_item_kind",
             "phase_heading", "n_tokens", "text", "n_stage_directions", "n_tokens_stage_directions",
             "stage_directions", "speaker_key_valid"]


def main():
    print(HEADER + " (stdout)")
    sittings = [r for r in csv.DictReader(open(DERIVED / "sittings.csv"))]
    sampled = [r for r in sittings if r["sampled"] == "True"]
    have = [r for r in sampled if (RAW / f"leg{r['legislature']}" / f"sed{r['sitting']}.html.gz").exists()]
    print(f"Step 4a. Parse. Frame sittings: {len(sittings)}; sampled: {len(sampled)}; "
          f"sampled with a report on disk: {len(have)} (missing: {len(sampled) - len(have)})")

    all_turns, rows = [], []
    names = collections.defaultdict(collections.Counter)
    diag_tot = collections.Counter()
    for s in have:
        leg, sed = int(s["legislature"]), s["sitting"]
        turns, date_html, orphans, n_paras, diag = p2.parse(
            RAW / f"leg{leg}" / f"sed{sed}.html.gz", leg, sed)
        for k in ("unclosed_spans", "tokens_in_unclosed_spans", "after_lone_closing_em", "after_italic_open",
                  "lone_closing_em", "plain_tokens_inside_open_sd"):
            diag_tot[k] += diag[k]
        for t in turns:
            t["sitting_date"] = date_html
            t["raw_idpersona_numeric"] = t["raw_idpersona"].isdigit()
            if t["speaker_key"]:
                names[t["speaker_key"]][t["_name"]] += 1
            t.pop("_name")
            t.pop("_agenda")  # agenda-heading text is never stored (AGENTS.md rule 19)
        all_turns += turns
        rows.append({
            "sitting_id": f"{leg}-{sed}", "date_list_page": s["sitting_date_list"], "date_in_report": date_html,
            "date_matches": date_html == s["sitting_date_list"],
            "n_turns": len(turns), "n_intervento_paragraphs": n_paras,
            "n_presidente_turns": sum(t["anchor_is_presidente"] for t in turns),
            "n_turns_no_link": sum(t["label_kind"] == "no_link" for t in turns),
            "n_turns_non_numeric_idpersona": sum(not t["speaker_key"] for t in turns),
            "n_turns_link_legislature_differs": sum(str(t["link_legislature"]) != str(leg) for t in turns),
            "n_orphan_continuation_paragraphs": orphans,
            "n_tokens": sum(t["n_tokens"] for t in turns),
            "n_stage_directions": sum(t["n_stage_directions"] for t in turns),
        })

    lookup = []
    for key in sorted(names, key=int):
        name = sorted(names[key].items(), key=lambda kv: (-kv[1], kv[0]))[0][0]
        lookup.append({"speaker_id": p2.speaker_id(key), "speaker_key": key, "name": name})
    with open(DERIVED / "speaker_lookup.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["speaker_id", "speaker_key", "name"])
        w.writeheader()
        w.writerows(lookup)

    with open(DERIVED / "turns.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=TURN_COLS, extrasaction="ignore")
        w.writeheader()
        for t in all_turns:
            w.writerow({**t, "speaker_id": p2.speaker_id(t["speaker_key"]) if t["speaker_key"] else "",
                        "speaker_key_valid": bool(t["speaker_key"]),
                        "paren_type": (p2.classify(t["label_kind"], t["label"]) if t["label"]
                                       else "other.unclear")})

    with open(RESULTS / "03_parse_counts.csv", "w", newline="") as f:
        f.write(HEADER + "\n")
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    tot = collections.Counter()
    for r in rows:
        tot.update({k: v for k, v in r.items() if isinstance(v, (int, bool)) and k != "date_matches"})
    print(f"  sittings parsed: {len(rows)}; turns: {len(all_turns)}")
    print(f"  sittings with no date found in the report header: {sum(not r['date_in_report'] for r in rows)} "
          f"{[r['sitting_id'] for r in rows if not r['date_in_report']]}")
    print(f"  sittings whose report date differs from the list-page date: "
          f"{sum(not r['date_matches'] for r in rows)} {[r['sitting_id'] for r in rows if not r['date_matches']]}")
    print(f"  sittings with 0 turns: {sum(r['n_turns'] == 0 for r in rows)} "
          f"{[r['sitting_id'] for r in rows if r['n_turns'] == 0]}")
    for k in ("n_presidente_turns", "n_turns_no_link", "n_turns_non_numeric_idpersona",
              "n_turns_link_legislature_differs", "n_orphan_continuation_paragraphs", "n_stage_directions"):
        print(f"  {k}: {tot[k]}")
    print(f"  turns: {len(all_turns)} = intervento paragraphs: {tot['n_intervento_paragraphs']} "
          f"-> {'equal' if len(all_turns) == tot['n_intervento_paragraphs'] else 'DIFFERENT'}")
    print(f"  stage directions: spans with no matching ')' (removed to end of paragraph): "
          f"{diag_tot['unclosed_spans']} ({diag_tot['tokens_in_unclosed_spans']} tokens); leftover italic "
          f"segments starting with ')': {diag_tot['after_lone_closing_em']}, with '(': {diag_tot['after_italic_open']}")
    print(f"  label kinds: {dict(collections.Counter(t['label_kind'] for t in all_turns))}")
    print(f"  distinct speaker keys (numeric idPersona): {len(lookup)}; written to data/derived/speaker_lookup.csv "
          f"(not printed)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
