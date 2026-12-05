"""SUPERSEDED on 2 Dec 2026 by src/16_marker_candidates_v2.py (second amendments to plan.md steps 2-4). Kept so that
its committed results (results/08_marker_candidates*.md/.txt) can be reproduced: run with --v1. It overwrites
labels/marker_review.csv; restore that file from git afterwards.

Candidate marker words for Manuel's review (plan.md, Measure steps 2-4 and their amendments of 2 Dec 2026).

DERIVATION HALF ONLY. The test half is filtered out before any text is tokenised (AGENTS.md rule 11).
The list is NOT frozen: this script writes a review file; Manuel marks keep / reason by hand.

Input:  data/derived/speeches.csv, data/derived/speaker_lookup.csv (src/05, src/07)
Output: labels/marker_review.csv                    review file, blinded to speech type (Manuel, 2 Dec 2026):
                                                    rank; word; excess_avg_pp; share_late_mean_pct;
                                                    speakers_late_total; top_speaker_share_pct;
                                                    nb_all_1..3; nb_content_1..3; keep; reason.
                                                    UTF-8 with BOM, ';', all fields quoted, CRLF, decimal comma.
        data/derived/marker_candidates_by_type.csv  per-type columns of the same 150 ranks. Gitignored, never
                                                    printed; goes to results/ only after the list is frozen.
        results/08_marker_candidates.md             counts only.

Method (approved by Manuel on 2 Dec 2026, choices C0-C11 of the session plan):
- C2 speeches: half = derivation, speech_type prepared or spontaneous (codebook v1), period pre or late.
- C1 tokens: NFC text, regex \\w+ (as n_tokens), lower-cased; word types containing a digit are not scored.
- C3 yearly share per type: speeches containing the word / speeches of that type in that calendar year.
- C4 trend: unweighted OLS of the yearly share on the year, 2019-2022.
- C5 projection to 2025 and 2026, clipped to [0, 1]; excess_t = mean over 2025, 2026 of observed - projected.
- C6 excess_avg = (excess_prepared + excess_spontaneous) / 2; rank descending, ties alphabetical.
- C7 presence: mean of the late share in prepared and the late share in spontaneous >= 1%.
- C8a proper nouns: share of mid-sentence occurrences with an upper-case first letter >= 90% -> removed before
  ranking. Mid-sentence: not the first token of the text, and the characters since the previous token contain
  none of . ! ? ... and no line break.
- C8b names: a word equal (norm_tok) to a token of any name in the lookup (length >= 2, NAME_STOP and
  DI, DE, DEL, DA, LA, LO, LE, LI excluded) stays visible if its capitalisation share <= 10%, otherwise its
  ranked row is written as [masked: name] (also when the share is undefined).
- C9 neighbours: tokens just before and after each occurrence, both sides pooled, late speeches of the scored set;
  three with all tokens, three without the function words below; share = count / occurrences of the word.
  A neighbour with capitalisation share >= 90% is written [proper noun]; one caught by C8b, [masked: name].
- C0: the file has ranks 1-150; masked rows count as not kept (keep pre-filled 'no').

Prints counts only. Never prints speech text, names, headings, or any word of the list.
"""

import codecs
import collections
import csv
import importlib
import re
import statistics
import sys
import unicodedata
from pathlib import Path

csv.field_size_limit(10**9)
sys.path.insert(0, str(Path(__file__).resolve().parent))
b7 = importlib.import_module("07_full_build")

ROOT = Path(__file__).resolve().parents[1]
DERIVED = ROOT / "data" / "derived"
RESULTS = ROOT / "results"
LABELS = ROOT / "labels"
HEADER = ("# tool: Claude Code on the web (CLI 2.1.334); model: claude-opus-5-5 "
          "(configured and last served, per get_session; effort high); script: src/16_marker_candidates.py")

TYPES = ["prepared", "spontaneous"]
PRE_YEARS = [2019, 2020, 2021, 2022]
LATE_YEARS = [2025, 2026]
N_REVIEW = 150
MIN_PRESENCE = 0.01
CAP_PROPER = 0.90
CAP_COMMON = 0.10
NAME_STOP = set(b7.NAME_STOP) | {"DI", "DE", "DEL", "DA", "LA", "LO", "LE", "LI"}
SENT_END = re.compile(r"[.!?…\n\r]")
TOKEN = re.compile(r"\w+")
MASK_NAME = "[masked: name]"
PROPER = "[proper noun]"

# C9: Italian function words left out of the "content" neighbours only.
FUNCTION_WORDS = set("""
il lo la i gli le l un uno una d c
di a da in con su per tra fra
del dello della dei degli delle dell al allo alla ai agli alle all dal dallo dalla dai dagli dalle dall
nel nello nella nei negli nelle nell sul sullo sulla sui sugli sulle sull col coi
e ed o od ma che se perché come anche né ne non quando dove cui chi
mi ti si ci vi me te se noi voi lui lei loro
è sono sia siamo siete era erano essere stato stata stati state sarà
ha ho hai hanno abbiamo avete avere aveva avevano abbia
questo questa questi queste quello quella quelli quelle
""".split())

REVIEW_COLS = ["rank", "word", "excess_avg_pp", "share_late_mean_pct", "speakers_late_total",
               "top_speaker_share_pct", "nb_all_1", "nb_all_2", "nb_all_3", "nb_content_1", "nb_content_2",
               "nb_content_3", "keep", "reason"]
BYTYPE_COLS = ["rank", "word", "excess_prepared_pp", "excess_spontaneous_pp", "excess_avg_pp",
               "share_late_prepared_pct", "share_late_spontaneous_pct", "speakers_late_prepared",
               "speakers_late_spontaneous", "projection_clipped_prepared", "projection_clipped_spontaneous"]


def tokens_with_case(text):
    """Return [(lower token, first letter upper, mid-sentence)] for a speech text."""
    text = unicodedata.normalize("NFC", text)
    out, prev_end = [], None
    for m in TOKEN.finditer(text):
        tok = m.group()
        mid = prev_end is not None and not SENT_END.search(text[prev_end:m.start()])
        out.append((tok.lower(), tok[0].isupper(), mid))
        prev_end = m.end()
    return out


def ols_projection(ys):
    """Unweighted OLS of ys on PRE_YEARS; return the projections at LATE_YEARS."""
    xs = PRE_YEARS
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    return [my + slope * (x - mx) for x in LATE_YEARS]


def comma(x, nd=2):
    return f"{x:.{nd}f}".replace(".", ",")


def main():
    if "--v1" not in sys.argv:
        sys.exit("Superseded by src/16_marker_candidates_v2.py; run with --v1 to reproduce version 1.")
    print("\n" + HEADER + " (stdout)")
    rows = list(csv.DictReader(open(DERIVED / "speeches.csv", encoding="utf-8")))
    n0 = len(rows)
    rows = [r for r in rows if r["half"] == "derivation"]
    print(f"Filter 1, half = derivation (rule 11, plan step 2): {n0} -> {len(rows)} speeches")
    n1 = len(rows)
    rows = [r for r in rows if r["speech_type"] in TYPES]
    print(f"Filter 2, speech_type prepared or spontaneous (amendment to step 2): {n1} -> {len(rows)} speeches")
    n2 = len(rows)
    rows = [r for r in rows if r["period"] in ("pre", "late")]
    print(f"Filter 3, period pre or late (ramp not used by steps 2-3): {n2} -> {len(rows)} speeches")
    assert all(r["half"] == "derivation" for r in rows)
    for r in rows:
        r["year"] = int(r["sitting_date"][:4])
        assert (r["period"] == "pre" and r["year"] in PRE_YEARS) or (r["period"] == "late" and r["year"] in LATE_YEARS)

    n_speeches = collections.Counter((r["speech_type"], r["year"]) for r in rows)
    late_speakers = {t: {r["speaker_id"] for r in rows if r["period"] == "late" and r["speech_type"] == t}
                     for t in TYPES}
    late_speakers_all = {r["speaker_id"] for r in rows if r["period"] == "late"}
    n_late = {t: sum(n_speeches[(t, y)] for y in LATE_YEARS) for t in TYPES}
    print("Speeches by type x year: " + "; ".join(f"{t} {y}: {n_speeches[(t, y)]}"
                                                for t in TYPES for y in PRE_YEARS + LATE_YEARS))
    assert all(n_speeches[(t, y)] > 0 for t in TYPES for y in PRE_YEARS + LATE_YEARS)

    # ---- one pass: presence by (type, year), capitalisation, late speakers and occurrences ----
    present = collections.Counter()          # (word, type, year) -> speeches
    late_present = collections.Counter()     # (word, type) -> late speeches
    cap_mid, n_mid = collections.Counter(), collections.Counter()
    spk_type = collections.defaultdict(set)  # (word, type) -> late speakers
    late_occ = collections.defaultdict(collections.Counter)  # word -> speaker -> late occurrences
    late_tokens = []
    for r in sorted(rows, key=lambda r: r["speech_id"]):
        toks = tokens_with_case(r["text"])
        t, y = r["speech_type"], r["year"]
        for w, up, mid in toks:
            if mid:
                n_mid[w] += 1
                cap_mid[w] += up
        words = {w for w, _, _ in toks}
        for w in words:
            present[(w, t, y)] += 1
        if r["period"] == "late":
            late_tokens.append([w for w, _, _ in toks])
            for w in words:
                late_present[(w, t)] += 1
                spk_type[(w, t)].add(r["speaker_id"])
            for w, _, _ in toks:
                late_occ[w][r["speaker_id"]] += 1

    all_types = sorted({w for (w, _, _) in present})
    digit = [w for w in all_types if any(c.isdigit() for c in w)]
    scored = [w for w in all_types if not any(c.isdigit() for c in w)]
    print(f"Word types in the scored speeches: {len(all_types)}; containing a digit, not scored (C1): {len(digit)}; "
          f"scored: {len(scored)}")

    def cap_share(w):
        return cap_mid[w] / n_mid[w] if n_mid[w] else None

    # ---- excess (C3-C6) ----
    res = {}
    for w in scored:
        e, sl, clip = {}, {}, {}
        for t in TYPES:
            ys = [present[(w, t, y)] / n_speeches[(t, y)] for y in PRE_YEARS]
            proj_raw = ols_projection(ys)
            proj = [min(1.0, max(0.0, p)) for p in proj_raw]
            clip[t] = any(p != q for p, q in zip(proj, proj_raw))
            obs = [present[(w, t, y)] / n_speeches[(t, y)] for y in LATE_YEARS]
            e[t] = sum(o - p for o, p in zip(obs, proj)) / len(LATE_YEARS)
            sl[t] = late_present[(w, t)] / n_late[t]
        res[w] = {"e": e, "avg": (e["prepared"] + e["spontaneous"]) / 2, "sl": sl,
                  "sl_mean": (sl["prepared"] + sl["spontaneous"]) / 2, "clip": clip}

    # ---- C8a proper nouns, C7 presence ----
    proper = {w for w in scored if cap_share(w) is not None and cap_share(w) >= CAP_PROPER}
    no_mid = [w for w in scored if cap_share(w) is None]
    proper_pres = [w for w in proper if res[w]["sl_mean"] >= MIN_PRESENCE]
    print(f"C8a: removed as proper nouns (capitalised mid-sentence >= 90%): {len(proper)} of {len(scored)} scored "
          f"({len(proper_pres)} of them would have passed the presence filter); scored words with no mid-sentence "
          f"occurrence, kept: {len(no_mid)}")
    kept = [w for w in scored if w not in proper]
    passed = [w for w in kept if res[w]["sl_mean"] >= MIN_PRESENCE]
    print(f"C7: presence filter (mean of the two late shares >= 1%): {len(kept)} -> {len(passed)} words")

    # ---- C8b names ----
    lookup = list(csv.DictReader(open(DERIVED / "speaker_lookup.csv", encoding="utf-8")))
    name_tokens = {b7.norm_tok(t) for r in lookup for t in TOKEN.findall(r["name"])
                   if len(t) >= 2 and b7.norm_tok(t) not in NAME_STOP}
    del lookup

    def name_status(w):
        """None if not a lookup token; 'visible' if an ordinary word (<= 10%); 'masked' otherwise."""
        if b7.norm_tok(w) not in name_tokens:
            return None
        c = cap_share(w)
        return "visible" if c is not None and c <= CAP_COMMON else "masked"

    ranked = sorted(passed, key=lambda w: (-res[w]["avg"], w))
    st = {w: name_status(w) for w in passed}
    n_masked_all = sum(s == "masked" for s in st.values())
    n_visible_all = sum(s == "visible" for s in st.values())
    top = ranked[:N_REVIEW]
    assert len(top) == N_REVIEW
    n_masked_top = sum(st[w] == "masked" for w in top)
    n_visible_top = sum(st[w] == "visible" for w in top)
    print(f"C8b: lookup name tokens (len >= 2, stop list excluded): {len(name_tokens)}; among the {len(passed)} words "
          f"passing presence: {n_masked_all} masked, {n_visible_all} visible as ordinary words (<= 10%); "
          f"in ranks 1-{N_REVIEW}: {n_masked_top} masked, {n_visible_top} visible")

    # ---- C9 neighbours, late speeches of the scored set ----
    topset = set(top)
    nb = {w: collections.Counter() for w in top}
    occ = collections.Counter()
    for toks in late_tokens:
        for i, w in enumerate(toks):
            if w in topset and st[w] != "masked":
                occ[w] += 1
                if i > 0:
                    nb[w][toks[i - 1]] += 1
                if i + 1 < len(toks):
                    nb[w][toks[i + 1]] += 1
    nb_masked = collections.Counter()

    def show_nb(w2):
        c = cap_share(w2)
        if c is not None and c >= CAP_PROPER:
            nb_masked["proper"] += 1
            return PROPER
        if name_status(w2) == "masked":
            nb_masked["name"] += 1
            return MASK_NAME
        return w2

    def top3(w, content):
        items = sorted(((n, w2) for w2, n in nb[w].items() if not content or w2 not in FUNCTION_WORDS),
                       key=lambda x: (-x[0], x[1]))[:3]
        cells = [f"{show_nb(w2)} ({comma(100 * n / occ[w], 1)}%)" for n, w2 in items]
        return cells + [""] * (3 - len(cells))

    review, bytype = [], []
    n_clip = 0
    for rank, w in enumerate(top, 1):
        if st[w] == "masked":
            review.append([rank, MASK_NAME, "", "", "", "", "", "", "", "", "", "", "no",
                           "masked: token of a deputy's name (step 4: proper noun / person)"])
            bytype.append([rank, MASK_NAME] + [""] * (len(BYTYPE_COLS) - 2))
            continue
        x = res[w]
        n_clip += any(x["clip"].values())
        tot = sum(late_occ[w].values())
        top_spk = max(late_occ[w].values()) / tot
        spk_total = spk_type[(w, "prepared")] | spk_type[(w, "spontaneous")]
        review.append([rank, w, comma(100 * x["avg"]), comma(100 * x["sl_mean"]), len(spk_total),
                       comma(100 * top_spk, 1)] + top3(w, False) + top3(w, True) + ["", ""])
        bytype.append([rank, w, 100 * x["e"]["prepared"], 100 * x["e"]["spontaneous"], 100 * x["avg"],
                       100 * x["sl"]["prepared"], 100 * x["sl"]["spontaneous"],
                       len(spk_type[(w, "prepared")]), len(spk_type[(w, "spontaneous")]),
                       x["clip"]["prepared"], x["clip"]["spontaneous"]])
        # checks
        assert not any(c.isdigit() for c in w) and st[w] != "masked" and x["sl_mean"] >= MIN_PRESENCE
        assert abs(x["avg"] - (x["e"]["prepared"] + x["e"]["spontaneous"]) / 2) < 1e-15
        assert len(spk_total) <= len(late_speakers_all)
    assert [r[0] for r in review] == list(range(1, N_REVIEW + 1))
    print(f"C5: visible words in ranks 1-{N_REVIEW} with a projection clipped to [0, 1] in at least one type: {n_clip}")
    print(f"C9: neighbour cells written as [proper noun]: {nb_masked['proper']}; as [masked: name]: {nb_masked['name']}")

    # ---- write ----
    path = LABELS / "marker_review.csv"
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        wr = csv.writer(f, delimiter=";", quoting=csv.QUOTE_ALL)
        wr.writerow(REVIEW_COLS)
        wr.writerows(review)
    back = list(csv.reader(open(path, encoding="utf-8-sig", newline=""), delimiter=";"))
    assert back[0] == REVIEW_COLS and len(back) == N_REVIEW + 1 and path.read_bytes().startswith(codecs.BOM_UTF8)
    nb_cells = [c for r in back[1:] for c in r[6:12] if c]
    assert all(c.rsplit(" (", 1)[0] not in {w for w in passed if st[w] == "masked"} for c in nb_cells)
    print(f"Wrote {path.relative_to(ROOT)}: {len(back) - 1} rows, {len(back[0])} columns, BOM True, ';', CRLF")

    with open(DERIVED / "marker_candidates_by_type.csv", "w", encoding="utf-8", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(BYTYPE_COLS)
        wr.writerows(bytype)
    print("Wrote data/derived/marker_candidates_by_type.csv (gitignored, not printed)")

    md = [HEADER, "", "# Marker candidates for review (derivation half only, NOT frozen)", "",
          "Method: plan.md, Measure, amendments of 2 Dec 2026 to steps 2-4. Review file: `labels/marker_review.csv` "
          "(blinded to speech type). Per-type columns: `data/derived/marker_candidates_by_type.csv`, gitignored, "
          "moved to results/ only after the freeze.", "",
          "## Speeches used (derivation half, prepared or spontaneous, pre or late)", "",
          f"Filters: all speeches {n0} -> derivation half {n1} -> prepared or spontaneous {n2} -> pre or late "
          f"{len(rows)}.", "",
          "| type | " + " | ".join(str(y) for y in PRE_YEARS + LATE_YEARS) + " |",
          "|---|" + "---|" * len(PRE_YEARS + LATE_YEARS)]
    for t in TYPES:
        md.append(f"| {t} | " + " | ".join(str(n_speeches[(t, y)]) for y in PRE_YEARS + LATE_YEARS) + " |")
    md += ["", "Median speech length (n_tokens), same speeches:", "",
           "| type | " + " | ".join(str(y) for y in PRE_YEARS + LATE_YEARS) + " |",
           "|---|" + "---|" * len(PRE_YEARS + LATE_YEARS)]
    for t in TYPES:
        md.append(f"| {t} | " + " | ".join(
            f"{statistics.median(int(r['n_tokens']) for r in rows if r['speech_type'] == t and r['year'] == y):g}"
            for y in PRE_YEARS + LATE_YEARS) + " |")
    md += ["", "The yearly share counts speeches containing a word at least once, so it rises with speech length for "
               "any common word (flag for the review; plan.md step 2 does not adjust for length).", ""]
    md += ["", f"Distinct speakers in late: {len(late_speakers['prepared'])} with a prepared speech, "
               f"{len(late_speakers['spontaneous'])} with a spontaneous speech, {len(late_speakers_all)} in total "
               "(denominator of speakers_late_total).", "",
           "## Words", "",
           "| step | count |", "|---|---|",
           f"| word types in the scored speeches | {len(all_types)} |",
           f"| containing a digit, not scored (C1) | {len(digit)} |",
           f"| **words scored** | **{len(scored)}** |",
           f"| removed as proper nouns, capitalised mid-sentence >= 90% (C8a) | {len(proper)} |",
           f"| of which would have passed the presence filter | {len(proper_pres)} |",
           f"| scored words with no mid-sentence occurrence (kept) | {len(no_mid)} |",
           f"| **passed the presence filter** (mean late share >= 1%, C7) | **{len(passed)}** |",
           f"| **masked as a deputy-name token** (C8b), among words passing presence | **{n_masked_all}** |",
           f"| masked, within ranks 1-{N_REVIEW} (rows `[masked: name]`) | {n_masked_top} |",
           f"| lookup-name tokens left visible as ordinary words (<= 10% capitalised), passing presence | {n_visible_all} |",
           f"| of which within ranks 1-{N_REVIEW} | {n_visible_top} |",
           f"| visible words in ranks 1-{N_REVIEW} with a projection clipped in at least one type (C5) | {n_clip} |",
           f"| neighbour cells written `[proper noun]` / `[masked: name]` (C9) | {nb_masked['proper']} / {nb_masked['name']} |",
           "", "No per-type number for any word is reported here (blinding of the review, Manuel, 2 Dec 2026)."]
    (RESULTS / "08_marker_candidates.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("Wrote results/08_marker_candidates.md")


if __name__ == "__main__":
    main()
