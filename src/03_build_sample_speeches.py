"""Phase 1 sample: build speeches from turns, and count what each step does.

Input:  data/derived/sample_turns.csv (from src/02_parse_sample.py), data/raw/leg*/sed*.html.gz
Output: data/derived/sample_speeches.csv (not committed)
        results/02_speech_build_counts.csv   per-sitting counts of every step
        results/02_heading_types.csv         (a) turns with no phase heading, by agenda-item type
                                             (b) turns under the phase "Discussione", by item type
        results/02_stage_direction_check.csv independent recount of stage-direction removal

Decisions by Manuel (17 Nov 2026):
- drop turns whose idPersona is not numeric, and count them;
- merge consecutive turns of the same deputy separated only by one PRESIDENTE turn of
  fewer than 30 tokens, within the same agenda heading; merge before the 150-token filter;
- exclude presiding turns, government turns and Segretario/Segretaria turns; keep relatori.

Prints counts only. Never prints names, headings or speech text. Agenda-heading text is
not available here: 02_parse_sample.py stores only agenda_id and agenda_type (AGENTS.md rule 19).
"""

import collections
import csv
import gzip
import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
DERIVED = ROOT / "data" / "derived"
RESULTS = ROOT / "results"
HEADER = ("# tool: Claude Code on the web (CLI 2.1.326); model: claude-opus-5-5 "
          "(configured and last served, per get_session); script: src/03_build_sample_speeches.py")
TOKEN_RE = re.compile(r"\w+", re.UNICODE)
SHORT_PRES = 30
MIN_TOKENS = 150
SECRETARY_LABELS = {"Segretario", "Segretaria"}

def norm_phase(s):
    s = s.strip().strip("()").strip()
    s = re.split(r"\s+-\s+|\s+–\s+", s, 1)[0]
    return re.sub(r"\s+", " ", s).strip(" .")


def role_of(t):
    if t["anchor_is_presidente"] == "True":
        return "presiding"
    if t["paren_type"] == "government":
        return "government"
    if t["label_kind"] == "italic" and t["label"] in SECRETARY_LABELS:
        return "secretary"
    return "deputy"


def build(turns):
    """Merge A, P(<30 tokens), A' (same speaker, same agenda_id) into one speech."""
    out, i, n = [], 0, len(turns)
    stats = collections.Counter()
    while i < n:
        t = dict(turns[i])
        t["n_tokens"] = int(t["n_tokens"])
        t["n_parts"], t["presiding_absorbed"] = 1, 0
        if role_of(t) != "presiding" and t["speaker_key_valid"] == "True":
            j = i
            while (j + 2 < n and role_of(turns[j + 1]) == "presiding"
                   and int(turns[j + 1]["n_tokens"]) < SHORT_PRES
                   and turns[j + 2]["speaker_id"] == t["speaker_id"]
                   and role_of(turns[j + 2]) != "presiding"
                   and turns[j + 1]["agenda_id"] == t["agenda_id"]
                   and turns[j + 2]["agenda_id"] == t["agenda_id"]):
                b = turns[j + 2]
                stats["merges"] += 1
                stats["merges_crossing_phase"] += b["phase_heading"] != t["phase_heading"]
                stats["merges_label_differs"] += (b["label"], b["label_kind"]) != (t["label"], t["label_kind"])
                t["text"] = (t["text"] + " " + b["text"]).strip()
                t["stage_directions"] = " | ".join(x for x in (t["stage_directions"], b["stage_directions"]) if x)
                t["n_tokens"] += int(b["n_tokens"])
                t["n_parts"] += 1
                t["presiding_absorbed"] += 1
                j += 2
            i = j + 1
        else:
            i += 1
        t["role"] = role_of(t)
        out.append(t)
    return out, stats


def flat_paragraphs(raw_html):
    """Turn paragraphs as strings: em opened as \\x01, closed as \\x02, other tags removed."""
    for m in re.finditer(r'<p[^>]*class="(?:intervento|interventoVirtuale)"[^>]*>(.*?)</p>', raw_html, re.S):
        s = re.sub(r"<em\b[^>]*>", "\x01", m.group(1))
        s = s.replace("</em>", "\x02")
        s = re.sub(r"<[^>]+>", "", s)
        yield html.unescape(s)


def independent_stage_check(raw_html):
    """Second implementation (string-based) of the removal rule; returns counts."""
    sd_tokens, spans, left_close, left_open, unclosed = 0, 0, 0, 0, 0
    for s in flat_paragraphs(raw_html):
        keep, buf = [], []
        in_em = em_is_sd = in_span = False
        em_seen_text = False
        depth = 0
        for ch in s:
            if ch == "\x01":
                in_em, em_is_sd, em_seen_text = True, False, False
                keep.append(ch)
                continue
            if ch == "\x02":
                in_em = False
                keep.append(ch)
                continue
            if in_em and not em_seen_text and not ch.isspace():
                em_seen_text = True
                em_is_sd = ch == "("
            if not in_span and ch == "(" and in_em and em_is_sd:
                in_span, depth, buf = True, 0, []
            if in_span:
                buf.append(ch)
                depth += ch == "("
                depth -= ch == ")"
                if depth == 0:
                    in_span = False
                    spans += 1
                    sd_tokens += len(TOKEN_RE.findall("".join(buf)))
                continue
            keep.append(ch)
        if in_span:
            unclosed += 1
            spans += 1
            sd_tokens += len(TOKEN_RE.findall("".join(buf)))
        cleaned = "".join(keep)
        for seg in re.findall(r"\x01([^\x02]*)\x02", cleaned):
            left_close += seg.strip().startswith(")")
            left_open += seg.strip().startswith("(")
    return {"spans": spans, "sd_tokens": sd_tokens, "unclosed_spans": unclosed,
            "leftover_italic_close": left_close, "leftover_italic_open": left_open}


def write_results(path, rows):
    with open(path, "w", newline="") as f:
        f.write(HEADER + "\n")
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def main():
    turns = list(csv.DictReader(open(DERIVED / "sample_turns.csv")))
    by_sitting = collections.defaultdict(list)
    for t in turns:
        by_sitting[t["sitting_id"]].append(t)
    print(f"Turns read: {len(turns)} in {len(by_sitting)} sittings")

    counts, speeches_all = [], []
    tot = collections.Counter()
    for sid in sorted(by_sitting):
        ts = sorted(by_sitting[sid], key=lambda t: int(t["turn_no"]))
        merged, st = build(ts)
        rows_after_merge = len(merged)
        bad = [s for s in merged if s["speaker_key_valid"] != "True"]
        kept = [s for s in merged if s["speaker_key_valid"] == "True"]
        excl = collections.Counter(s["role"] for s in kept if s["role"] != "deputy")
        deputies = [s for s in kept if s["role"] == "deputy"]
        long_ = [s for s in deputies if s["n_tokens"] >= MIN_TOKENS]
        r = {
            "sitting_id": sid, "turns": len(ts),
            "merges": st["merges"], "presiding_turns_absorbed_in_merges": st["merges"],
            "merges_crossing_phase_heading": st["merges_crossing_phase"],
            "merges_label_differs": st["merges_label_differs"],
            "rows_after_merge": rows_after_merge,
            "dropped_non_numeric_idpersona": len(bad),
            "excluded_presiding": excl["presiding"], "excluded_government": excl["government"],
            "excluded_secretary": excl["secretary"],
            "kept_relatore_speeches": sum(1 for s in deputies if s["label_kind"] == "italic"
                                          and s["label"].startswith("Relat")),
            "deputy_speeches_before_150_filter": len(deputies),
            "dropped_under_150_tokens": len(deputies) - len(long_),
            "speeches_final": len(long_),
        }
        assert r["rows_after_merge"] == r["turns"] - 2 * r["merges"]
        assert r["rows_after_merge"] == (r["dropped_non_numeric_idpersona"] + r["excluded_presiding"]
                                         + r["excluded_government"] + r["excluded_secretary"]
                                         + r["deputy_speeches_before_150_filter"])
        counts.append(r)
        tot.update({k: v for k, v in r.items() if k != "sitting_id"})
        speeches_all += long_

    print(f"Merge-count check (expected 149, the count under the previous heading-text rule): "
          f"{tot['merges']} -> {'same' if tot['merges'] == 149 else 'DIFFERENT'}")
    print("Steps (totals over the 10 sittings; per sitting in results/02_speech_build_counts.csv):")
    print(f"  turns: {tot['turns']}")
    print(f"  merge A + PRESIDENTE(<{SHORT_PRES} tokens) + A', same agenda_id: {tot['merges']} merges "
          f"({tot['merges_crossing_phase_heading']} cross a phase heading; "
          f"{tot['merges_label_differs']} join parts with different labels) -> rows {tot['turns']} -> "
          f"{tot['rows_after_merge']} (each merge removes the PRESIDENTE turn and the second part)")
    after = tot["rows_after_merge"] - tot["dropped_non_numeric_idpersona"]
    print(f"  drop non-numeric idPersona: {tot['dropped_non_numeric_idpersona']} -> rows {after}")
    after2 = after - tot["excluded_presiding"]
    print(f"  exclude presiding: {tot['excluded_presiding']} -> rows {after2}")
    after3 = after2 - tot["excluded_government"]
    print(f"  exclude government: {tot['excluded_government']} -> rows {after3}")
    after4 = after3 - tot["excluded_secretary"]
    print(f"  exclude Segretario/Segretaria: {tot['excluded_secretary']} -> rows {after4} "
          f"(of which relatore speeches kept: {tot['kept_relatore_speeches']})")
    print(f"  drop under {MIN_TOKENS} tokens: {tot['dropped_under_150_tokens']} -> speeches {tot['speeches_final']}")

    cols = ["sitting_id", "legislature", "turn_no", "speaker_id", "role", "label_kind", "label", "paren_type",
            "agenda_id", "agenda_type", "phase_heading", "n_parts", "presiding_absorbed", "n_tokens",
            "n_stage_directions", "stage_directions", "text"]
    with open(DERIVED / "sample_speeches.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(speeches_all)
    write_results(RESULTS / "02_speech_build_counts.csv", counts)

    # (a) and (b): turn-level, all 1046 turns (before merging and exclusions).
    heading_rows = []
    a = collections.defaultdict(lambda: collections.Counter())
    b = collections.defaultdict(lambda: collections.Counter())
    for t in turns:
        pres = t["anchor_is_presidente"] == "True"
        if not t["phase_heading"]:
            ty = t["agenda_type"]
            a[ty]["turns"] += 1
            a[ty]["presidente_turns"] += pres
            a[ty]["sittings:" + t["sitting_id"]] = 1
        if t["phase_heading"] and norm_phase(t["phase_heading"]) == "Discussione":
            ty = t["agenda_item_kind"] + (" (heading 'Si riprende la discussione.', resolved to the item before it)"
                                          if t["agenda_resumed"] == "True" else "")
            b[ty]["turns"] += 1
            b[ty]["presidente_turns"] += pres
            b[ty]["sittings:" + t["sitting_id"]] = 1
    for q, d in [("a: turns with no phase heading, by agenda-item type", a),
                 ("b: turns under phase 'Discussione', by kind of item", b)]:
        for ty, c in sorted(d.items(), key=lambda kv: -kv[1]["turns"]):
            heading_rows.append({"question": q, "type": ty, "turns": c["turns"],
                                 "presidente_turns": c["presidente_turns"],
                                 "non_presidente_turns": c["turns"] - c["presidente_turns"],
                                 "sittings": sum(1 for k in c if k.startswith("sittings:"))})
    write_results(RESULTS / "02_heading_types.csv", heading_rows)
    for q in ("a", "b"):
        rows = [r for r in heading_rows if r["question"].startswith(q)]
        print(f"\n({q}) {rows[0]['question']}: {sum(r['turns'] for r in rows)} turns")
        for r in rows:
            print(f"  {r['type']} | turns {r['turns']} | PRESIDENTE {r['presidente_turns']} | "
                  f"others {r['non_presidente_turns']} | sittings {r['sittings']}")

    # Independent recount of the stage-direction removal, from the raw HTML.
    sd_rows = []
    parsed = collections.Counter()
    parsed_spans = collections.Counter()
    for t in turns:
        parsed[t["sitting_id"]] += int(t["n_tokens_stage_directions"])
        parsed_spans[t["sitting_id"]] += int(t["n_stage_directions"])
    for sid in sorted(by_sitting):
        leg, sed = sid.split("-")
        raw = gzip.decompress((RAW / f"leg{leg}" / f"sed{sed}.html.gz").read_bytes()).decode("utf-8")
        c = independent_stage_check(raw)
        sd_rows.append({"sitting_id": sid, "spans_parser": parsed_spans[sid], "spans_independent": c["spans"],
                        "sd_tokens_parser": parsed[sid], "sd_tokens_independent": c["sd_tokens"],
                        "unclosed_spans_independent": c["unclosed_spans"],
                        "leftover_italic_close_independent": c["leftover_italic_close"],
                        "leftover_italic_open_independent": c["leftover_italic_open"]})
    write_results(RESULTS / "02_stage_direction_check.csv", sd_rows)
    print("\nStage-direction removal, independent recount from raw HTML (per sitting in "
          "results/02_stage_direction_check.csv):")
    print(f"  spans: parser {sum(r['spans_parser'] for r in sd_rows)}, independent "
          f"{sum(r['spans_independent'] for r in sd_rows)}; sittings where they differ: "
          f"{sum(r['spans_parser'] != r['spans_independent'] for r in sd_rows)}")
    print(f"  stage-direction tokens: parser {sum(r['sd_tokens_parser'] for r in sd_rows)}, independent "
          f"{sum(r['sd_tokens_independent'] for r in sd_rows)}; sittings where they differ: "
          f"{sum(r['sd_tokens_parser'] != r['sd_tokens_independent'] for r in sd_rows)}")
    print(f"  leftovers after removal: italic segments starting with ')': "
          f"{sum(r['leftover_italic_close_independent'] for r in sd_rows)}; starting with '(': "
          f"{sum(r['leftover_italic_open_independent'] for r in sd_rows)}; unclosed spans: "
          f"{sum(r['unclosed_spans_independent'] for r in sd_rows)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
