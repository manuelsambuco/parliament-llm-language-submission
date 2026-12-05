"""Phase 1 feasibility: parse the 10 sample reports into turns.

Structure of the source (seen in the 10 reports, Nov 2026):
- p.titolo        agenda item heading
- p.sottotitolo   phase heading inside an agenda item, e.g. "(Discussione - ...)"
- p.intervento    first paragraph of a turn; starts with <a> linking to the
                  speaker's page (...&idLegislatura=NN&idPersona=NNNNN...)
- p.interventoVirtuale  further paragraphs of the same turn
- the speaker link is followed either by "(<span>LABEL</span>)" (bracket label),
  or by ", <em>Role</em>" (italic role, e.g. government members), or nothing.

Outputs
- data/derived/sample_turns.csv   one row per turn (not committed)
- data/derived/speaker_lookup.csv speaker_id, speaker_key, name (never printed, never committed)
- results/01_sitting_counts.csv   per-sitting counts used in the feasibility report

Prints counts, labels and headings only. Never prints names or speech text.
"""

import collections
import csv
import gzip
import hashlib
import os
import re
import sys
import unicodedata
import zipfile
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from bs4 import BeautifulSoup, NavigableString, Tag

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
DERIVED = ROOT / "data" / "derived"
RESULTS = ROOT / "results"
HEADER = ("# tool: Claude Code on the web (CLI 2.1.326); model: claude-opus-5-5 "
          "(configured and last served, per get_session); script: src/02_parse_sample.py")

TOKEN_RE = re.compile(r"\w+", re.UNICODE)
MONTHS = {m: i for i, m in enumerate(
    ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio",
     "agosto", "settembre", "ottobre", "novembre", "dicembre"], 1)}


def speaker_id(key):
    return "S" + hashlib.sha256(f"20595:{key}".encode()).hexdigest()[:10]


def norm_name(s):
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", s).strip().upper()


def norm_phase(s):
    """'(Discussione - Doc. LVII, n. 2-bis )' -> 'Discussione'."""
    s = s.strip().strip("()").strip()
    s = re.split(r"\s+-\s+|\s+–\s+", s, 1)[0]
    return re.sub(r"\s+", " ", s).strip(" .")


def text_of(nodes):
    return re.sub(r"\s+", " ", " ".join(
        n.get_text(" ", strip=False) if isinstance(n, Tag) else str(n) for n in nodes)).strip()


STAGE_WORD_RE = re.compile(r"\(\s*(applausi|commenti|proteste|segue|rumori|interruzione|ilarità)\b",
                           re.IGNORECASE)


def pull_stage_directions(p, diag):
    """Remove stage directions from paragraph p (in place) and return their texts.

    Rule (Manuel, 17 Nov 2026): a stage direction starts at an <em> whose text starts with '('
    and runs to the matching ')', wherever that bracket is (italic or plain text).
    Italic text without a bracket and brackets in plain text not opened in italics stay.
    Diagnostics on the source are collected in `diag` before anything is removed.
    """
    ems = [e for e in p.find_all("em") if e.get_text(" ", strip=True).startswith("(")]
    # diagnostics, on the untouched paragraph
    for e in ems:
        t = e.get_text(" ", strip=True)
        diag["first_words"][(t[1:].split() or [""])[0].strip(".,:;)…")] += 1
        if t.count("(") > t.count(")"):
            diag["open_not_closed_in_em"] += 1
    diag["lone_closing_em"] += sum(1 for e in p.find_all("em")
                                   if e.get_text(" ", strip=True).startswith(")"))
    open_sd = False
    for node in p.descendants:
        if isinstance(node, Tag) and node.name == "em":
            t = node.get_text(" ", strip=True)
            if t.startswith("(") and t.count("(") > t.count(")"):
                open_sd = True
            elif ")" in t:
                open_sd = False
        elif isinstance(node, NavigableString) and node.find_parent("em") is None:
            if open_sd:
                txt = str(node)
                if ")" in txt:  # bracket closes in plain text
                    txt, open_sd = txt.split(")", 1)[0], False
                diag["plain_tokens_inside_open_sd"] += len(TOKEN_RE.findall(txt))
            if node.find_parent(["a", "span"]) is None:
                for m in STAGE_WORD_RE.finditer(str(node)):
                    diag["plain_stage_word"].append(m.group(1))
    # Removal (Manuel, 17 Nov 2026, decision 3): the whole span from the '(' that opens an
    # italic segment to its matching ')', whatever the formatting of the closing bracket.
    # Inside a stage-direction italic segment, a later '(' at depth 0 opens a new span
    # (e.g. one <em> holding "(...) (...)").
    sd_strings = {id(x) for e in ems for x in e.strings}
    starts = set()
    for e in ems:
        first = next((x for x in e.strings if x.strip()), None)
        if first is not None:
            starts.add(id(first))
    out, buf, in_span, depth = [], [], False, 0
    for node in [x for x in p.descendants if isinstance(x, NavigableString)]:
        txt, keep, i = str(node), [], 0
        if not in_span and id(node) in starts:
            i = txt.index("(")
            keep.append(txt[:i])
            in_span, depth, buf = True, 0, []
        for ch in txt[i:]:
            if not in_span and ch == "(" and id(node) in sd_strings:
                in_span, depth, buf = True, 0, []
            if not in_span:
                keep.append(ch)
                continue
            buf.append(ch)
            if ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
                if depth == 0:
                    in_span = False
                    out.append(re.sub(r"\s+", " ", "".join(buf)).strip())
                    buf = []
        new = "".join(keep)
        if new != txt:
            node.replace_with(NavigableString(new))
    if in_span:  # no matching ')' before the end of the paragraph: removed to the end
        diag["unclosed_spans"] += 1
        diag["tokens_in_unclosed_spans"] += len(TOKEN_RE.findall("".join(buf)))
        out.append(re.sub(r"\s+", " ", "".join(buf)).strip())
    # leftovers on the cleaned paragraph
    diag["after_lone_closing_em"] += sum(1 for e in p.find_all("em")
                                         if e.get_text(" ", strip=True).startswith(")"))
    diag["after_italic_open"] += sum(1 for e in p.find_all("em")
                                     if e.get_text(" ", strip=True).startswith("("))
    return out


def split_opening(p):
    """Return (anchor, label_kind, label, body_nodes) for a p.intervento."""
    children = [c for c in p.children if not (isinstance(c, NavigableString) and not c.strip())]
    a = children[0] if children and isinstance(children[0], Tag) and children[0].name == "a" else None
    if a is None:
        return None, "no_link", "", children
    rest = list(a.next_siblings)
    # flatten leading text
    lead = ""
    i = 0
    while i < len(rest) and isinstance(rest[i], NavigableString) and not str(rest[i]).strip():
        i += 1
    first = rest[i] if i < len(rest) else None
    if isinstance(first, NavigableString) and str(first).lstrip().startswith("("):
        # bracket label: "(" <span>LABEL</span> ")" ... ; collect until ")"
        buf, j = "", i
        while j < len(rest):
            node = rest[j]
            t = node.get_text() if isinstance(node, Tag) else str(node)
            if ")" in t and isinstance(node, NavigableString):
                k = t.index(")")
                buf += t[:k]
                remainder = t[k + 1:]
                body = [NavigableString(remainder)] + rest[j + 1:]
                return a, "bracket", buf.strip().lstrip("(").strip(), body
            buf += t
            j += 1
        return a, "bracket_unclosed", buf.strip().lstrip("(").strip(), []
    # italic role: optional "," then <em>Role</em>
    j = i
    if isinstance(first, NavigableString) and str(first).strip() == ",":
        j = i + 1
    node = rest[j] if j < len(rest) else None
    if isinstance(node, Tag) and node.name == "em" and (j > i or isinstance(first, Tag)):
        role = node.get_text(" ", strip=True).strip(" ,.")
        return a, "italic", role, rest[j + 1:]
    return a, "none", "", rest[i:]


def parse(path, leg, sed):
    soup = BeautifulSoup(gzip.decompress(path.read_bytes()), "lxml")
    date_txt = ""
    for p in soup.find_all("p", class_="centerBold"):
        m = re.search(r"Seduta n\. *\d+ di \w+ (\d{1,2})[°º]? (\w+) (\d{4})", p.get_text(" ", strip=True))
        if m:
            date_txt = f"{m.group(3)}-{MONTHS[m.group(2).lower()]:02d}-{int(m.group(1)):02d}"
            break
    turns, cur = [], None
    agenda, phase = "", ""
    agenda_no, last_item, resumed, item_heading = 0, "", False, ""
    orphans = 0
    diag = {"first_words": collections.Counter(), "open_not_closed_in_em": 0, "lone_closing_em": 0,
            "plain_tokens_inside_open_sd": 0, "plain_stage_word": [],
            "unclosed_spans": 0, "tokens_in_unclosed_spans": 0,
            "after_lone_closing_em": 0, "after_italic_open": 0}
    for p in soup.find_all("p"):
        cls = set(p.get("class") or [])
        if "titolo" in cls:
            agenda, phase, cur = p.get_text(" ", strip=True), "", None
            agenda_no += 1
            resumed = bool(RESUMED_BARE.match(agenda))
            item_heading = last_item if resumed else agenda
            if not resumed and agenda_type(agenda) in ITEM_TYPES:
                last_item = agenda
        elif "sottotitolo" in cls:
            phase, cur = p.get_text(" ", strip=True), None
        elif "intervento" in cls:
            sd = pull_stage_directions(p, diag)
            a, kind, label, body = split_opening(p)
            href = a.get("href", "") if a else ""
            q = parse_qs(urlparse(href).query)
            cur = {
                "sitting_id": f"{leg}-{sed}", "legislature": leg,
                "turn_no": len(turns) + 1,
                "speaker_url": ("https:" + href) if href.startswith("//") else href,
                # non-numeric idPersona (e.g. 'xxx' placeholder) is treated as missing
                "speaker_key": (q.get("idPersona") or [""])[0] if (q.get("idPersona") or [""])[0].isdigit() else "",
                "raw_idpersona": (q.get("idPersona") or [""])[0],
                "link_legislature": (q.get("idLegislatura") or [""])[0],
                "anchor_is_presidente": bool(a) and a.get_text(" ", strip=True).upper() == "PRESIDENTE",
                "anchor_n_words": len(a.get_text(" ", strip=True).split()) if a else 0,
                "label_kind": kind, "label": label,
                "_agenda": agenda, "agenda_id": f"A{agenda_no:03d}", "agenda_type": agenda_type(agenda),
                "agenda_resumed": resumed, "agenda_item_kind": item_kind(item_heading) if item_heading else "",
                "phase_heading": phase,
                "_name": (a.get("title", "").split(":", 1)[-1].strip() if a else ""),
                "_parts": [text_of(body).lstrip(" .").strip()],
                "_sd": sd,
            }
            turns.append(cur)
        elif "interventoVirtuale" in cls:
            if cur is None:
                orphans += 1
            else:
                cur["_sd"] += pull_stage_directions(p, diag)
                cur["_parts"].append(p.get_text(" ", strip=False))
    for t in turns:
        t["text"] = re.sub(r"\s+", " ", " ".join(t.pop("_parts"))).strip()
        t["n_tokens"] = len(TOKEN_RE.findall(t["text"]))
        sd = t.pop("_sd")
        t["stage_directions"] = " | ".join(sd)
        t["n_stage_directions"] = len(sd)
        t["n_tokens_stage_directions"] = sum(len(TOKEN_RE.findall(x)) for x in sd)
    n_anchor_paras = len(soup.find_all("p", class_="intervento"))
    return turns, date_txt, orphans, n_anchor_paras, diag


# Agenda-item types, by keywords at the start of the agenda heading (first match wins).
AGENDA_TYPES = [
    ("end-of-sitting interventions", r"^Interventi di fine seduta"),
    ("order of business, points of order, minutes",
     r"^Sull'ordine dei lavori|^Sui lavori dell'Assemblea|^Sul processo verbale|richiami al Regolamento"),
    ("commemoration", r"^In ricordo"),
    ("questions (interpellanze / interrogazioni)", r"[Ii]nterpellanz|[Ii]nterrogazion"),
    ("government communications", r"^Comunicazioni del Governo"),
    ("election inside the Chamber", r"^Votazione per l'elezione|^Elezione"),
    ("debate on an item", r"^(Seguito della )?[Dd]iscussione|^Si riprende la discussione|^Esame|^Seguito dell'esame"),
    ("announcements and house business",
     r"^Missioni|^Ordine del giorno della prossima seduta|^Preavviso|^Annunzio|^Modific|^Nomina|"
     r"^Comunicazione|^Trasmissione|^Articolazione|^Nuova organizzazione|^Autorizzazione|^Invito|"
     r"^Integrazione|^Mancata|^Costituzione|^Saluto|^Insediamento"),
]
RESUMED_BARE = re.compile(r"^Si riprende la discussione\s*\.?\s*$")
ITEM_TYPES = {"debate on an item", "government communications", "questions (interpellanze / interrogazioni)"}


def agenda_type(h):
    if not h.strip():
        return "opening (before the first agenda item)"
    for name, pat in AGENDA_TYPES:
        if re.search(pat, h.strip()):
            return name
    return "other.unclear"


def item_kind(h):
    """Kind of a debated item, from its agenda heading."""
    if re.search(r"^Comunicazioni del Governo", h):
        return "government communications"
    if re.search(r"[Mm]ozion", h):
        return "motion(s)"
    if re.search(r"Regolamento", h) and re.search(r"modificazion|[Mm]odifich", h):
        return "amendment to the Chamber's Rules"
    if re.search(r"disegno di legge|proposta di legge|proposte di legge|decreto-legge", h):
        return "bill"
    if re.search(r"Doc\.|Documento di economia|Nota di aggiornamento", h):
        return "parliamentary document (Doc.)"
    return "other.unclear"



def classify(kind, label):
    low = label.lower()
    if kind == "italic":
        if re.search(r"sottosegretari|ministr|vice ?ministr|viceministr", low):
            return "government"
        return "role"
    if re.search(r"ministr|sottosegretari", low):
        return "government"
    if re.search(r"questor|segretari|president", low):
        return "role"
    if label and label == label.upper():  # all-caps abbreviation, no role keyword
        return "group"
    return "other.unclear"



SHORT_PRES = 30


def resume_count(turns):
    """Triples A, P, A' of consecutive turns: A not PRESIDENTE with a valid idPersona,
    P a PRESIDENTE turn with fewer than SHORT_PRES tokens (after stage-direction removal),
    A' the same idPersona as A; all three under the same agenda_id and phase heading.
    Overlapping chains count each triple."""
    n = 0
    for a, p, b in zip(turns, turns[1:], turns[2:]):
        if (not a["anchor_is_presidente"] and a["speaker_key"] and p["anchor_is_presidente"]
                and p["n_tokens"] < SHORT_PRES and b["speaker_key"] == a["speaker_key"]
                and not b["anchor_is_presidente"]
                and a["agenda_id"] == p["agenda_id"] == b["agenda_id"]
                and a["phase_heading"] == p["phase_heading"] == b["phase_heading"]):
            n += 1
    return n


def main():
    sittings = list(csv.DictReader(open(DERIVED / "sample_sittings.csv")))
    all_turns, per_sitting, diags = [], [], {}
    for s in sittings:
        leg, sed = int(s["legislature"]), s["sitting"]
        turns, date_html, orphans, n_paras, diags[f"{leg}-{sed}"] = parse(
            RAW / f"leg{leg}" / f"sed{sed}.html.gz", leg, sed)
        assert date_html, f"no date found in report {leg}-{sed}"
        assert date_html <= "2022-11-29", "post-cutoff sitting"
        all_turns += turns
        speakers = {t["speaker_key"] for t in turns if t["speaker_key"]}
        speakers_np = {t["speaker_key"] for t in turns if t["speaker_key"] and not t["anchor_is_presidente"]}
        per_sitting.append({
            "sitting_id": f"{leg}-{sed}", "date_list_page": s["sitting_date"], "date_in_report": date_html,
            "n_turns": len(turns), "n_intervento_paragraphs": n_paras,
            "n_distinct_speakers_all": len(speakers),
            "n_distinct_speakers_excl_presidente": len(speakers_np),
            "n_presidente_turns": sum(t["anchor_is_presidente"] for t in turns),
            "n_turns_no_bracket_label": sum(t["label_kind"] != "bracket" for t in turns),
            "n_turns_no_bracket_label_excl_presidente": sum(
                t["label_kind"] != "bracket" and not t["anchor_is_presidente"] for t in turns),
            "n_turns_italic_role": sum(t["label_kind"] == "italic" for t in turns),
            "n_turns_no_link": sum(t["label_kind"] == "no_link" for t in turns),
            "n_turns_no_valid_idpersona": sum(not t["speaker_key"] for t in turns),
            "n_tokens": sum(t["n_tokens"] for t in turns),
            "n_stage_directions": sum(t["n_stage_directions"] for t in turns),
            "n_tokens_stage_directions": sum(t["n_tokens_stage_directions"] for t in turns),
            "n_resume_after_short_presidente": resume_count(turns),
            "n_orphan_continuation_paragraphs": orphans,
        })

    # Speaker lookup: one name per key (most frequent title, ties alphabetical).
    names = collections.defaultdict(collections.Counter)
    legs = collections.defaultdict(set)
    for t in all_turns:
        if t["speaker_key"]:
            names[t["speaker_key"]][t["_name"]] += 1
            legs[t["speaker_key"]].add(t["link_legislature"])
    lookup = []
    for key in sorted(names, key=lambda k: (not k.isdigit(), int(k) if k.isdigit() else 0, k)):
        name = sorted(names[key].items(), key=lambda kv: (-kv[1], kv[0]))[0][0]
        lookup.append({"speaker_id": speaker_id(key), "speaker_key": key, "name": name})
    DERIVED.mkdir(exist_ok=True)
    with open(DERIVED / "speaker_lookup.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["speaker_id", "speaker_key", "name"])
        w.writeheader()
        w.writerows(lookup)

    cols = ["sitting_id", "legislature", "turn_no", "speaker_id", "speaker_url", "link_legislature",
            "anchor_is_presidente", "label_kind", "label", "agenda_id", "agenda_type", "agenda_resumed",
            "agenda_item_kind", "phase_heading",
            "n_tokens", "text", "n_stage_directions", "n_tokens_stage_directions", "stage_directions",
            "speaker_key_valid", "paren_type"]
    with open(DERIVED / "sample_turns.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for t in all_turns:
            w.writerow({**t, "speaker_id": speaker_id(t["speaker_key"]) if t["speaker_key"] else "",
                        "speaker_key_valid": bool(t["speaker_key"]),
                        "paren_type": classify(t["label_kind"], t["label"]) if t["label"] else ""})

    RESULTS.mkdir(exist_ok=True)
    with open(RESULTS / "01_sitting_counts.csv", "w", newline="") as f:
        f.write(HEADER + "\n")
        w = csv.DictWriter(f, fieldnames=list(per_sitting[0]))
        w.writeheader()
        w.writerows(per_sitting)

    # ---- printed checks (counts only) ----
    # Stage-direction diagnostics on the source, before the removal rule (first words only).
    name_tokens = {w.upper() for k in names for n in names[k] for w in re.findall(r"\w+", n) if len(w) >= 3}
    fw, masked = collections.Counter(), 0
    for d in diags.values():
        for w, n in d["first_words"].items():
            if w.upper() in name_tokens:
                masked += n
                fw["<NAME-MASKED>"] += n
            else:
                fw[w] += n
    print("Stage directions, before removal (italic segments opening with '('):")
    print(f"  segments: {sum(fw.values())}; first words matching a speaker-name token, masked: {masked}")
    print("  first word | segments: " + "; ".join(f"{w} {n}" for w, n in sorted(fw.items(), key=lambda kv: (-kv[1], kv[0]))))
    print(f"  segments with '(' not closed inside the same italics: "
          f"{sum(d['open_not_closed_in_em'] for d in diags.values())}")
    print(f"  italic segments starting with ')', not removed by the rule: "
          f"{sum(d['lone_closing_em'] for d in diags.values())}")
    print(f"  plain-text tokens between an unclosed italic '(' and its closing italics, left in text: "
          f"{sum(d['plain_tokens_inside_open_sd'] for d in diags.values())}")
    print("Stage directions, after removal of the whole span '(' ... matching ')':")
    print(f"  spans with no matching ')' before the end of the paragraph (removed to the end): "
          f"{sum(d['unclosed_spans'] for d in diags.values())}, tokens removed in them: "
          f"{sum(d['tokens_in_unclosed_spans'] for d in diags.values())}")
    print(f"  leftovers: italic segments starting with ')' still in text: "
          f"{sum(d['after_lone_closing_em'] for d in diags.values())}; italic segments starting "
          f"with '(' still in text: {sum(d['after_italic_open'] for d in diags.values())}")
    pl = [(sid, w) for sid, d in diags.items() for w in d["plain_stage_word"]]
    print(f"  plain-text brackets starting with a stage word (kept in text): {len(pl)}: "
          + ", ".join(f"first word '{w}' in {sid}" for sid, w in pl))
    print(f"Sittings parsed: {len(per_sitting)}; turns: {len(all_turns)}")
    for r in per_sitting:
        print("  " + ", ".join(f"{k}={v}" for k, v in r.items()))
    mism = [r["sitting_id"] for r in per_sitting if r["date_list_page"] != r["date_in_report"]]
    print(f"Sittings whose list-page date differs from the date in the report: {len(mism)} {mism}")
    print(f"Turns whose link legislature differs from the sitting legislature: "
          f"{sum(str(t['link_legislature']) != str(t['legislature']) for t in all_turns)}")
    print(f"Turns with no idPersona in the link: {sum(not t['speaker_key'] for t in all_turns)}")
    bad = [t for t in all_turns if not t["raw_idpersona"].isdigit()]
    print(f"Turns whose idPersona is not numeric (set to missing): {len(bad)}; distinct values: "
          f"{sorted({t['raw_idpersona'] for t in bad})}; by sitting: "
          f"{dict(collections.Counter(t['sitting_id'] for t in bad))}; "
          f"of these PRESIDENTE: {sum(t['anchor_is_presidente'] for t in bad)}")
    one_word = collections.Counter(t["anchor_is_presidente"] for t in all_turns if t["anchor_n_words"] == 1)
    print(f"One-word speaker anchors: PRESIDENTE={one_word[True]}, other={one_word[False]}")
    print(f"PRESIDENTE turns with a bracket label: "
          f"{sum(t['anchor_is_presidente'] and t['label_kind'] == 'bracket' for t in all_turns)}")
    pres_keys = {t["speaker_key"] for t in all_turns if t["anchor_is_presidente"]}
    print(f"Distinct persons behind PRESIDENTE turns: {len(pres_keys)}; of these also speaking "
          f"as non-PRESIDENTE in the sample: "
          f"{len(pres_keys & {t['speaker_key'] for t in all_turns if not t['anchor_is_presidente']})}")
    print(f"Label kinds: {dict(collections.Counter(t['label_kind'] for t in all_turns))}")

    # Identity across legislatures
    by_name = collections.defaultdict(lambda: collections.defaultdict(set))
    for t in all_turns:
        if t["speaker_key"]:
            by_name[norm_name(t["_name"])][t["link_legislature"]].add(t["speaker_key"])
    both = {n: d for n, d in by_name.items() if "18" in d and "19" in d}
    same = sum(1 for d in both.values() if d["18"] == d["19"])
    keys_both = sum(1 for k, ls in legs.items() if {"18", "19"} <= ls)
    multi_name = sum(1 for k, c in names.items() if len({norm_name(n) for n in c}) > 1)
    multi_key = sum(1 for d in by_name.values() if len(set().union(*d.values())) > 1)
    print("Identity check:")
    print(f"  distinct speaker keys: {len(names)}; distinct normalised names: {len(by_name)}")
    print(f"  names seen in both legislatures: {len(both)}; of these with the same idPersona in both: {same}")
    print(f"  idPersona values seen in both legislatures: {keys_both}")
    print(f"  keys with >1 normalised name: {multi_name}; names with >1 key: {multi_key}")
    print("  link pattern: //documenti.camera.it/apps/commonServices/getDocumento.ashx?sezione=deputati"
          "&tipoDoc=schedaDeputato&idLegislatura=<NN>&idPersona=<ID>&webType=Normale")

    print("\nBracket labels (label | turns | proposed class):")
    c = collections.Counter(t["label"] for t in all_turns if t["label_kind"] == "bracket")
    for lab, n in sorted(c.items(), key=lambda kv: (-kv[1], kv[0])):
        print(f"  {lab} | {n} | {classify('bracket', lab)}")
    print("\nItalic role labels after a comma, not in brackets (label | turns | proposed class):")
    c = collections.Counter(t["label"] for t in all_turns if t["label_kind"] == "italic")
    for lab, n in sorted(c.items(), key=lambda kv: (-kv[1], kv[0])):
        print(f"  {lab} | {n} | {classify('italic', lab)}")

    print("\nPhase headings (p.sottotitolo), normalised: text before ' - ', brackets removed "
          "(heading | turns | sittings):")
    c, sit = collections.Counter(), collections.defaultdict(set)
    for t in all_turns:
        h = norm_phase(t["phase_heading"]) if t["phase_heading"] else "(no phase heading)"
        c[h] += 1
        sit[h].add(t["sitting_id"])
    for h, n in sorted(c.items(), key=lambda kv: (-kv[1], kv[0])):
        print(f"  {h} | {n} | {len(sit[h])}")
    raw_phase = {t["phase_heading"] for t in all_turns if t["phase_heading"]}
    print(f"Distinct raw phase headings: {len(raw_phase)}; "
          f"distinct agenda headings (p.titolo) with >=1 turn: {len({t['_agenda'] for t in all_turns})} "
          f"(distinct texts across sittings); agenda items (sitting, agenda_id) with >=1 turn: "
          f"{len({(t['sitting_id'], t['agenda_id']) for t in all_turns})}")
    print(f"Turns with no agenda heading: {sum(t['agenda_id'] == 'A000' for t in all_turns)}")
    same_text_diff_id = sum(1 for a, b in zip(all_turns, all_turns[1:]) if a["sitting_id"] == b["sitting_id"]
                            and a["_agenda"] == b["_agenda"] and a["agenda_id"] != b["agenda_id"])
    print(f"Adjacent turns with the same heading text but a different agenda_id: {same_text_diff_id}")
    print(f"Speaker turn -> PRESIDENTE turn under {SHORT_PRES} tokens -> same speaker "
          f"(same agenda and phase heading; not merged): "
          f"{sum(r['n_resume_after_short_presidente'] for r in per_sitting)}")

    rdf_zip = Path(os.environ["RDF_DIR"]) / "seduta-19.rdf.zip" if os.environ.get("RDF_DIR") else None
    if rdf_zip and rdf_zip.exists():
        inspect_rdf(rdf_zip)
    else:
        print("\nRDF dump: not inspected (set RDF_DIR to the folder holding seduta-19.rdf.zip)")
    return 0


def inspect_rdf(path):
    """Counts only: is there speech text in the dati.camera.it sitting dump?"""
    data = path.read_bytes()
    logged = [r for r in csv.DictReader(open(DERIVED / "download_log.csv"))
              if r["url"].endswith(path.name)] if (DERIVED / "download_log.csv").exists() else []
    print(f"\nRDF dump {path.name}: size {len(data)} bytes; SHA-256 {hashlib.sha256(data).hexdigest()}")
    print("  download (from data/derived/download_log.csv): "
          + ("; ".join(f"{r['time_utc']} UTC, HTTP {r['status']}, {r['bytes']} bytes, {r['url']}" for r in logged)
             or "no entry found"))
    z = zipfile.ZipFile(path)
    print(f"  {len(z.infolist())} file(s): "
          f"{[(i.filename, i.file_size) for i in z.infolist()]}")
    pred, litlen, objs, n_bad = collections.Counter(), collections.defaultdict(list), collections.Counter(), 0
    for name in z.namelist():
        for line in z.read(name).decode("utf-8", "replace").splitlines():
            m = re.match(r"<([^>]+)>\s+<([^>]+)>\s+(.*)\s\.\s*$", line)
            if not m:
                n_bad += int(bool(line.strip()))
                continue
            _, p, o = m.groups()
            pred[p] += 1
            if o.startswith('"'):
                litlen[p].append(len(re.match(r'"(.*)"', o).group(1)))
            else:
                objs[re.sub(r"\d+", "N", o)] += 1
    print(f"  format: N-Triples; triples: {sum(pred.values())}; unparsed non-empty lines: {n_bad}")
    for p, n in pred.most_common():
        L = litlen.get(p, [])
        print(f"  {p} | {n} | literal max chars: {max(L) if L else '-'}")
    all_l = [x for L in litlen.values() for x in L]
    print(f"  literals: {len(all_l)}; longest: {max(all_l)} chars; longer than 1,000 chars: "
          f"{sum(x > 1000 for x in all_l)}")
    print(f"  object resource types: {objs.most_common(8)}")
    print(f"  objects pointing to persona/deputato resources: "
          f"{sum(n for o, n in objs.items() if 'persona' in o or 'deputato' in o)}")


if __name__ == "__main__":
    sys.exit(main())
