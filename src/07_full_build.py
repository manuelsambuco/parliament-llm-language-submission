"""Phase 3, steps 4b, 6, 8, 9: build speeches, label them, and write the inputs for Manuel's checks.

Input:  data/derived/turns.csv, data/derived/speaker_lookup.csv (from src/05_full_parse.py),
        data/side_table.csv (draft from src/06_draft_side_table.py)
Output: data/derived/speeches.csv          one row per speech, columns as in data/README.md
        data/derived/label_classes.csv     every paren_label / role_label with its class (rule 13)
        results/03_label_classes.csv       same table, for Manuel's check
        results/03_unmapped_headings.csv   phase headings / agenda types the codebook rule does not cover
        results/03_unclear_agenda_items.csv  sitting_id, agenda_id of agenda items typed other.unclear
        results/03_power_check.csv         derivation half: speeches by period x speech_type
        results/03_codebook_rows.csv       speeches labelled by each codebook row (step 1, 2.0-2.12, 3, 4)
        labels/hand_labels_input.csv       150 derivation-half pre-period speeches: speech_id, text, label.
                                           Written only if the file does not exist; otherwise its speech_id
                                           column is compared with the draw and the file is left unchanged
                                           (Manuel may be labelling it, 18 Nov 2026).

Rules applied (plan.md, data/README.md, codebook.md version 1 FROZEN 2 Dec 2026, Manuel's decisions of 17-18 Nov
and 2 Dec 2026):
- build() from src/03_build_sample_speeches.py: merge A + PRESIDENTE(<30 tokens) + A' within the same
  agenda_id; drop non-numeric idPersona; exclude presiding, government, secretary turns; then >= 150 tokens.
- group: bracket label when paren_type is group; otherwise (relatori and other deputy turns with no
  bracket label) the same deputy's nearest turn in the same legislature with a bracket group label
  (smallest date distance, then smallest turn distance in the same sitting; ties -> the earlier turn).
- side: data/side_table.csv by (group, government on the sitting date); majority / opposition / unknown.
- speech_type: codebook.md version 1, steps 1-4. Step 1 item = one question = (agenda_id, phase heading); the
  deputy's rank on it is computed after merging and before the 150-token filter. Rank 1 -> prepared; later
  speeches -> other.unclear (version 1, 2 Dec 2026; spontaneous in v0.2, whose label is kept in memory only to
  count the changes v0.2 -> v1). Step 2: the normalised
  phase heading (b3.norm_phase) is lower-cased and searched for the keywords of rows 2.0-2.12 in order;
  the first row that matches decides; no match -> step 4 other.unclear (no fall-through to step 3).
- half: derivation if sha256('20595:half:' + idPersona) is even, else test (Manuel, 17 Nov 2026).
- in_main_sample: the speaker has >= 1 final speech in pre and >= 1 in late.

Prints counts only. Never prints names, headings, question titles or speech text.
"""

import collections
import csv
import datetime as dt
import hashlib
import importlib
import random
import re
import sys
import unicodedata
from pathlib import Path

csv.field_size_limit(10**9)
sys.path.insert(0, str(Path(__file__).resolve().parent))
b3 = importlib.import_module("03_build_sample_speeches")
st = importlib.import_module("06_draft_side_table")

ROOT = Path(__file__).resolve().parents[1]
DERIVED = ROOT / "data" / "derived"
RESULTS = ROOT / "results"
LABELS = ROOT / "labels"
SEED = 20595
N_HAND = 150
MIN_TOKENS = 150
CUTOFF = "2022-11-29"
HEADER = ("# tool: Claude Code on the web (CLI 2.1.334); model: claude-opus-5-5 "
          "(configured and last served, per get_session; effort high); script: src/07_full_build.py")
QUESTIONS = "questions (interpellanze / interrogazioni)"

# codebook.md v0.2, Step 2 (row 2.0 added by Manuel on 18 Nov 2026), unchanged in version 1. Order matters: first
# match wins.
STEP2_ROWS = [
    ("2.0", ["annunzio"], "procedural"),
    ("2.1", ["dichiarazioni di voto"], "prepared"),
    ("2.2", ["linee generali"], "prepared"),
    ("2.3", ["pregiudizial"], "prepared"),
    ("2.4", ["comunicazioni del governo", "informativa"], "prepared"),
    ("2.5", ["replic"], "spontaneous"),
    ("2.6", ["articol", "emendament"], "spontaneous"),
    ("2.7", ["ordini del giorno"], "spontaneous"),
    ("2.8", ["fatto personale"], "spontaneous"),
    ("2.9", ["votazion", "scrutini", "coordinamento formale", "ordine dei lavori", "richiamo al regolamento",
             "processo verbale", "fiducia"], "procedural"),
    ("2.10", ["fine seduta"], "prepared"),
    ("2.11", ["commemora", "lutto"], "prepared"),
    ("2.12", ["discussione"], "prepared"),
]


def step2_row(heading):
    """Return (row, label) of the first codebook v0.2 Step 2 row whose keyword is in the heading, else None."""
    h = heading.lower()
    for row, kws, label in STEP2_ROWS:
        if any(k in h for k in kws):
            return row, label
    return None


# codebook v0.1 Step 2 (exact match), kept only to count label changes from v0.1 to v0.2. Not used to label.
STEP2_V01 = {
    "Discussione sulle linee generali": "prepared",
    "Ripresa discussione sulle linee generali": "prepared",
    "Discussione": "prepared",
    "Dichiarazioni di voto": "prepared",
    "Esame di questioni pregiudiziali di costituzionalità": "prepared",
    "Repliche": "spontaneous",
    "Replica e parere del Governo": "spontaneous",
    "Esame degli articoli": "spontaneous",
    "Votazioni": "procedural", "Votazione": "procedural",
    "Primo scrutinio": "procedural", "Secondo scrutinio": "procedural",
    "Terzo scrutinio": "procedural", "Quarto scrutinio": "procedural",
    "Annunzio di questioni pregiudiziali": "procedural", "Annunzio di risoluzioni": "procedural",
}
STEP2_ROW_IDS = [r[0] for r in STEP2_ROWS]
STEP3 = {
    "order of business, points of order, minutes": "procedural",
    "announcements and house business": "procedural",
    "opening (before the first agenda item)": "procedural",
    "government communications": "prepared",
    "end-of-sitting interventions": "prepared",
    "commemoration": "prepared",
}
SPEECH_TYPES = ["prepared", "spontaneous", "procedural", "other.unclear"]
PERIODS = ["pre", "ramp", "late"]
COLS = ["speech_id", "sitting_id", "legislature", "sitting_date", "period", "speaker_id", "paren_label",
        "role_label", "paren_type", "group", "side", "role", "agenda_id", "agenda_type", "phase",
        "speech_type", "n_tokens", "half", "in_main_sample", "text", "stage_directions", "marker_rate"]
# Capitalised words that are not proper names of persons, allowed in a printed phase heading.
CAP_OK = {"Governo", "Presidente", "Consiglio", "Ministri", "Ministro", "Camera", "Senato", "Regolamento",
          "Doc", "Parlamento", "Repubblica", "Stato", "Commissione", "Assemblea", "Presidenza", "Costituzione",
          "Unione", "Europea", "Europeo", "Comitato", "Giunta", "Corte", "Ufficio", "Esame", "Seguito",
          "Discussione", "Dichiarazioni", "Votazione", "Votazioni", "Replica", "Repliche", "Annunzio", "Intervento",
          "Posizione", "Ripresa", "Primo", "Secondo", "Terzo", "Quarto", "Quinto", "Sesto", "Settimo", "Ottavo",
          "Nono", "Decimo", "Interventi", "Parere", "Relazione"}


# Italian function words that are also tokens of some surnames (e.g. a surname starting "Dell'"):
# never treated as name tokens, otherwise every "dell'articolo" heading is masked.
NAME_STOP = {"DELL", "DELLA", "DELLE", "DELLO", "DEGLI", "DALL", "DALLA", "DALLE", "DAGLI", "NELL", "NELLA",
             "NELLE", "NEGLI", "SULL", "SULLA", "SULLE", "SUGLI", "ALLA", "ALLE", "AGLI", "COME", "PER", "CON"}


def period_of(d):
    if d <= CUTOFF:
        return "pre"
    if d <= "2024-12-31":
        return "ramp"
    return "late"


def half_of(key):
    return "derivation" if int(hashlib.sha256(f"{SEED}:half:{key}".encode()).hexdigest(), 16) % 2 == 0 else "test"


def norm_tok(s):
    s = unicodedata.normalize("NFKD", s)
    return "".join(c for c in s if not unicodedata.combining(c)).upper()


def write_results(path, rows, fields):
    with open(path, "w", newline="") as f:
        f.write(HEADER + "\n")
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def main():
    print("\n" + HEADER + " (stdout)")
    turns = list(csv.DictReader(open(DERIVED / "turns.csv")))
    lookup = list(csv.DictReader(open(DERIVED / "speaker_lookup.csv")))
    key_of = {r["speaker_id"]: r["speaker_key"] for r in lookup}
    by_sitting = collections.defaultdict(list)
    for t in turns:
        by_sitting[t["sitting_id"]].append(t)
    print(f"Step 4b. Build speeches. Turns read: {len(turns)} in {len(by_sitting)} sittings")

    # ---- build (merge, drop, exclude) per sitting, reusing 03.build ----
    tot = collections.Counter()
    deputies = []  # deputy speeches before the 150-token filter
    for sid in sorted(by_sitting):
        ts = sorted(by_sitting[sid], key=lambda t: int(t["turn_no"]))
        merged, s = b3.build(ts)
        kept = [x for x in merged if x["speaker_key_valid"] == "True"]
        excl = collections.Counter(x["role"] for x in kept if x["role"] != "deputy")
        dep = [x for x in kept if x["role"] == "deputy"]
        tot["turns"] += len(ts)
        tot["merges"] += s["merges"]
        tot["merges_crossing_phase"] += s["merges_crossing_phase"]
        tot["merges_label_differs"] += s["merges_label_differs"]
        tot["rows_after_merge"] += len(merged)
        tot["dropped_non_numeric"] += len(merged) - len(kept)
        for r in ("presiding", "government", "secretary"):
            tot["excluded_" + r] += excl[r]
        tot["deputy"] += len(dep)
        assert len(merged) == len(ts) - 2 * s["merges"]
        assert len(merged) == len(merged) - len(kept) + sum(excl.values()) + len(dep)
        deputies += dep
    print(f"  turns: {tot['turns']}")
    print(f"  merge A + PRESIDENTE(<30 tokens) + A', same agenda_id: {tot['merges']} merges "
          f"({tot['merges_crossing_phase']} cross a phase heading; {tot['merges_label_differs']} join parts with "
          f"different labels) -> rows {tot['turns']} -> {tot['rows_after_merge']}")
    r1 = tot["rows_after_merge"] - tot["dropped_non_numeric"]
    print(f"  drop non-numeric idPersona: {tot['dropped_non_numeric']} -> rows {r1}")
    r2 = r1 - tot["excluded_presiding"]
    print(f"  exclude presiding (link text PRESIDENTE): {tot['excluded_presiding']} -> rows {r2}")
    r3 = r2 - tot["excluded_government"]
    print(f"  exclude government (italic role classed government): {tot['excluded_government']} -> rows {r3}")
    r4 = r3 - tot["excluded_secretary"]
    print(f"  exclude Segretario/Segretaria: {tot['excluded_secretary']} -> rows {r4}")
    assert r4 == len(deputies)
    print(f"  of these, relatore speeches kept (italic role starting 'Relat'): "
          f"{sum(1 for x in deputies if x['label_kind'] == 'italic' and x['label'].startswith('Relat'))}")

    # ---- group: bracket label, else the deputy's nearest bracket-labelled turn (Manuel, 17 Nov 2026) ----
    labelled = collections.defaultdict(list)
    for t in turns:
        if (t["speaker_key_valid"] == "True" and t["anchor_is_presidente"] == "False"
                and t["label_kind"] == "bracket" and t["paren_type"] == "group"):
            labelled[(t["speaker_id"], t["legislature"])].append(t)
    src = collections.Counter()
    for x in deputies:
        if x["label_kind"] == "bracket" and x["paren_type"] == "group":
            x["group"] = x["label"]
            src["own bracket label"] += 1
            continue
        d0 = dt.date.fromisoformat(x["sitting_date"])
        best = None
        for c in labelled.get((x["speaker_id"], x["legislature"]), []):
            days = abs((dt.date.fromisoformat(c["sitting_date"]) - d0).days)
            dist = abs(int(c["turn_no"]) - int(x["turn_no"])) if c["sitting_id"] == x["sitting_id"] else 0
            k = (days, dist, c["sitting_date"], int(c["turn_no"]))
            if best is None or k < best[0]:
                best = (k, c)
        if best is None:
            x["group"] = ""
            src["no bracket-labelled turn of the same deputy in the same legislature: group empty"] += 1
        else:
            x["group"] = best[1]["label"]
            src["nearest turn in the same sitting" if best[1]["sitting_id"] == x["sitting_id"]
                else "nearest turn in another sitting"] += 1
    print(f"  group assignment (deputy speeches before the 150-token filter): {dict(src)}")

    # ---- side ----
    table = {(r["group_label"], r["government"]): r["side"] for r in csv.DictReader(open(ROOT / "data" / "side_table.csv"))}
    sc = collections.Counter()
    for x in deputies:
        gov = st.government(x["sitting_date"], x["legislature"])
        if not x["group"]:
            x["side"], why = "unknown", "no group"
        elif (x["group"], gov) not in table:
            x["side"], why = "unknown", "group x government not in side table"
        elif not table[(x["group"], gov)]:
            x["side"], why = "unknown", "side empty in side table"
        else:
            x["side"], why = table[(x["group"], gov)], "side table"
        sc[(x["side"], why)] += 1
    print(f"  side (draft side table, provisional): " + "; ".join(f"{a} [{b}] {n}" for (a, b), n in sorted(sc.items())))

    # ---- speech_type (codebook version 1; v0.2 and v0.1 labels kept in memory to count changes) ----
    rank = collections.Counter()
    raw_differs = 0
    for x in sorted(deputies, key=lambda x: (x["sitting_id"], int(x["turn_no"]))):
        x["phase"] = b3.norm_phase(x["phase_heading"]) if x["phase_heading"] else ""
        x["_v01"] = None
        x["_v02"] = None
        if x["agenda_type"] == QUESTIONS:
            item = (x["sitting_id"], x["agenda_id"], x["phase_heading"], x["speaker_id"])
            rank[item] += 1
            x["speech_type"] = "prepared" if rank[item] == 1 else "other.unclear"  # version 1
            x["_v02"] = "prepared" if rank[item] == 1 else "spontaneous"
            x["_step"], x["_row"] = "step 1", "step 1 (" + x["speech_type"] + ")"
        elif x["phase"]:
            m = step2_row(x["phase"])
            if m:
                x["_row"], x["speech_type"] = m
                x["_step"] = "step 2"
            else:
                x["speech_type"], x["_step"] = "other.unclear", "step 4"
                x["_row"] = "step 4 (phase heading matched no row)"
            if m != step2_row(x["phase_heading"]):
                raw_differs += 1
            x["_v01"] = STEP2_V01.get(x["phase"], "other.unclear")
        elif x["agenda_type"] in STEP3:
            x["speech_type"], x["_step"] = STEP3[x["agenda_type"]], "step 3"
            x["_row"] = "step 3 (" + x["agenda_type"] + ")"
        else:
            x["speech_type"], x["_step"] = "other.unclear", "step 4"
            x["_row"] = "step 4 (no phase heading, agenda type not in table)"
        if x["_v02"] is None:  # only step 1 changed from v0.2 to version 1
            x["_v02"] = x["speech_type"]
        if x["_v01"] is None:  # steps 1, 3 and 4 without a phase heading are unchanged from v0.1 to v0.2
            x["_v01"] = x["_v02"]
    print("  speech_type, deputy speeches before the 150-token filter (deciding step | label | n): "
          + "; ".join(f"{a} | {b} | {n}" for (a, b), n in
                      sorted(collections.Counter((x['_step'], x['speech_type']) for x in deputies).items())))
    print(f"  check: deputy speeches with a phase heading (not question items) whose step 2 row would differ if "
          f"the raw heading were searched instead of the normalised one: {raw_differs}")
    via_part = sum(1 for x in deputies if x["_row"] == "2.6" and "emendament" not in x["phase"].lower()
                   and "articol" not in x["phase"].lower().replace("particol", ""))
    print(f"  check: speeches labelled by row 2.6 only because 'articol' occurs inside 'particol...': {via_part}")

    # ---- 150-token filter ----
    final = [x for x in deputies if int(x["n_tokens"]) >= MIN_TOKENS]
    print(f"  drop deputy speeches under {MIN_TOKENS} tokens: {len(deputies) - len(final)} -> speeches {len(final)}")

    # ---- period, half, main sample, columns ----
    for x in final:
        x["period"] = period_of(x["sitting_date"])
        x["half"] = half_of(x["speaker_key"])
    has = collections.defaultdict(set)
    for x in final:
        has[x["speaker_id"]].add(x["period"])
    rows = []
    for x in final:
        bracket = x["label_kind"] == "bracket"
        rows.append({
            "speech_id": f"{x['sitting_id']}-{int(x['turn_no']):04d}", "sitting_id": x["sitting_id"],
            "legislature": x["legislature"], "sitting_date": x["sitting_date"], "period": x["period"],
            "speaker_id": x["speaker_id"], "paren_label": x["label"] if bracket else "",
            "role_label": x["label"] if x["label_kind"] == "italic" else "", "paren_type": x["paren_type"],
            "group": x["group"], "side": x["side"], "role": x["role"], "agenda_id": x["agenda_id"],
            "agenda_type": x["agenda_type"], "phase": x["phase_heading"], "speech_type": x["speech_type"],
            "n_tokens": x["n_tokens"], "half": x["half"],
            "in_main_sample": {"pre", "late"} <= has[x["speaker_id"]],
            "text": x["text"], "stage_directions": x["stage_directions"], "marker_rate": ""})
    with open(DERIVED / "speeches.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        w.writerows(rows)
    spk = {r["speaker_id"] for r in rows}
    halves = collections.Counter(half_of(key_of[s]) for s in spk)
    main_spk = {r["speaker_id"] for r in rows if r["in_main_sample"]}
    print(f"  speeches.csv: {len(rows)} speeches, {len(spk)} speakers; halves (speakers): {dict(halves)}")
    print(f"  speeches by period: {dict(collections.Counter(r['period'] for r in rows))}")
    print(f"  speeches by speech_type: {dict(collections.Counter(r['speech_type'] for r in rows))}")
    print(f"  speeches by side: {dict(collections.Counter(r['side'] for r in rows))}")
    print(f"  main sample (>=1 speech in pre and in late): {len(main_spk)} speakers, "
          f"{sum(r['in_main_sample'] for r in rows)} speeches; by half (speakers): "
          f"{dict(collections.Counter(half_of(key_of[s]) for s in main_spk))}")
    print(f"  sampled sittings with no final speech: "
          f"{len(set(by_sitting) - {r['sitting_id'] for r in rows})} (listed with reasons in results/03_rule_checks.csv)")

    # ---- codebook version 1: speeches labelled by each row ----
    def row_order(r):
        if r.startswith("step 1"):
            return (1, 0, r)
        if r in STEP2_ROW_IDS:
            return (2, STEP2_ROW_IDS.index(r), r)
        return (3 if r.startswith("step 3") else 4, 0, r)
    lab_of = {r: l for r, _, l in STEP2_ROWS}
    n_before = collections.Counter(x["_row"] for x in deputies)
    n_final = collections.Counter(x["_row"] for x in final)
    cr_rows = []
    for r in STEP2_ROW_IDS:  # every step 2 row is listed, also with 0 speeches
        n_before.setdefault(r, 0)
    for r in sorted(n_before, key=row_order):
        if r.startswith("step 1"):
            step, label = "1", r[len("step 1 ("):-1]
        elif r in STEP2_ROW_IDS:
            step, label = "2", lab_of[r]
        elif r.startswith("step 3"):
            step, label = "3", STEP3[r[len("step 3 ("):-1]]
        else:
            step, label = "4", "other.unclear"
        cr_rows.append({"step": step, "row": r, "label": label,
                        "n_speeches_before_150_filter": n_before[r], "n_final_speeches": n_final[r]})
    assert sum(r["n_speeches_before_150_filter"] for r in cr_rows) == len(deputies)
    assert sum(r["n_final_speeches"] for r in cr_rows) == len(final)
    write_results(RESULTS / "03_codebook_rows.csv", cr_rows,
                  ["step", "row", "label", "n_speeches_before_150_filter", "n_final_speeches"])
    print("Codebook version 1 rows (row | label | final speeches | before the 150-token filter): "
          + "; ".join(f"{r['row']} | {r['label']} | {r['n_final_speeches']} | {r['n_speeches_before_150_filter']}"
                      for r in cr_rows))
    unc = [x for x in final if x["speech_type"] == "other.unclear"]
    NOROW = "step 4 (phase heading matched no row)"
    unc_ph = {x["phase"] for x in unc if x["_row"] == NOROW}
    unc_s4 = [x for x in unc if x["_row"] != NOROW and x["_step"] == "step 4"]
    unc_at = {x["agenda_type"] for x in unc_s4}
    print(f"  final speeches other.unclear: {len(unc)}; of which by step 1 (later speeches on a question item, "
          f"version 1): {sum(x['_step'] == 'step 1' for x in unc)}; by step 4 under a phase heading that matched no "
          f"row: {sum(x['_row'] == NOROW for x in unc)} speeches under {len(unc_ph)} distinct normalised phase "
          f"headings; by step 4 with no phase heading: {len(unc_s4)} speeches under {len(unc_at)} distinct agenda types")
    ch = collections.Counter((x["_v01"], x["_v02"]) for x in final if x["_v01"] != x["_v02"])
    print(f"  final speeches whose label changed from codebook v0.1 to v0.2: {sum(ch.values())}; by (v0.1 -> v0.2): "
          + "; ".join(f"{a} -> {b} {n}" for (a, b), n in sorted(ch.items())))
    ch2 = collections.Counter((x["_v02"], x["speech_type"]) for x in final if x["_v02"] != x["speech_type"])
    print(f"  final speeches whose label changed from codebook v0.2 to version 1: {sum(ch2.values())}; "
          f"by (v0.2 -> v1): " + "; ".join(f"{a} -> {b} {n}" for (a, b), n in sorted(ch2.items())))
    ch2p = collections.Counter((x["_v02"], x["speech_type"], x["period"], x["half"]) for x in final
                               if x["_v02"] != x["speech_type"])
    print("    by (v0.2 -> v1, period, half): " + "; ".join(f"{a} -> {b}, {p}, {h}: {n}"
                                                          for (a, b, p, h), n in sorted(ch2p.items())))

    # ---- label classes (rule 13) ----
    lc = collections.Counter((t["label_kind"], t["label"], t["paren_type"]) for t in turns if t["label"])
    lc_rows = [{"label_kind": k, "label": l, "paren_type": p, "n_turns": n}
               for (k, l, p), n in sorted(lc.items(), key=lambda kv: (kv[0][0], kv[0][2], -kv[1], kv[0][1]))]
    with open(DERIVED / "label_classes.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["label_kind", "label", "paren_type", "n_turns"])
        w.writeheader()
        w.writerows(lc_rows)
    # guard: no lookup name or surname token in a label before it goes to results/
    name_tokens = {norm_tok(w) for r in lookup for w in re.findall(r"\w+", r["name"]) if len(w) >= 4 and norm_tok(w) not in NAME_STOP}
    flagged = [r for r in lc_rows if {norm_tok(w) for w in re.findall(r"\w+", r["label"])} & name_tokens]
    for r in flagged:
        r["label"] = "[masked: contains a token of a speaker name]"
    write_results(RESULTS / "03_label_classes.csv", lc_rows, ["label_kind", "label", "paren_type", "n_turns"])
    print(f"Label classes: {len(lc_rows)} distinct (kind, label, class); masked in results for a name token: "
          f"{len(flagged)}; by class: {dict(collections.Counter((r['label_kind'], r['paren_type']) for r in lc_rows))}")

    # ---- step 6: unmapped headings and agenda types (final speeches) ----
    um = collections.defaultdict(lambda: {"n": 0, "sittings": set()})
    q_cnt = collections.Counter()
    masked = 0
    for x in final:
        if x["agenda_type"] == QUESTIONS:
            q_cnt["speeches"] += 1
            q_cnt["has_phase"] += bool(x["phase"])
            continue
        if x["_row"] == "step 4 (phase heading matched no row)":
            words = re.findall(r"\w+", x["phase"])
            caps = [w for w in words[1:] if w[:1].isupper() and w not in CAP_OK]
            if caps or {norm_tok(w) for w in words} & name_tokens:
                key = ("phase heading", "[masked: possible proper noun or name token]")
            else:
                key = ("phase heading", x["phase"])
        elif not x["phase"] and x["agenda_type"] not in STEP3:
            key = ("agenda type (no phase heading)", x["agenda_type"])
        else:
            continue
        um[key]["n"] += 1
        um[key]["sittings"].add(x["sitting_id"])
    masked = um.get(("phase heading", "[masked: possible proper noun or name token]"), {"n": 0})["n"]
    um_rows = [{"kind": k, "value": v, "n_speeches": d["n"], "n_sittings": len(d["sittings"]),
                "label_given": "other.unclear"} for (k, v), d in sorted(um.items(), key=lambda kv: -kv[1]["n"])]
    um_rows.append({"kind": "phase headings under question items (question titles, not shown)",
                    "value": "[question titles not shown]", "n_speeches": q_cnt["speeches"],
                    "n_sittings": len({x['sitting_id'] for x in final if x['agenda_type'] == QUESTIONS}),
                    "label_given": "covered by step 1 (prepared / other.unclear)"})
    write_results(RESULTS / "03_unmapped_headings.csv", um_rows,
                  ["kind", "value", "n_speeches", "n_sittings", "label_given"])
    print(f"Step 6. Unmapped: {len(um_rows) - 1} rows, {sum(r['n_speeches'] for r in um_rows[:-1])} final speeches "
          f"labelled other.unclear by step 4; masked phase-heading speeches: {masked}; speeches under question "
          f"items: {q_cnt['speeches']} (of which with a question-title heading: {q_cnt['has_phase']})")

    ua = collections.Counter((x["sitting_id"], x["agenda_id"]) for x in final if x["agenda_type"] == "other.unclear")
    write_results(RESULTS / "03_unclear_agenda_items.csv",
                  [{"sitting_id": s, "agenda_id": a, "n_speeches": n} for (s, a), n in sorted(ua.items())],
                  ["sitting_id", "agenda_id", "n_speeches"])
    print(f"  agenda items typed other.unclear with >=1 final speech: {len(ua)} items, {sum(ua.values())} speeches")

    # ---- step 8: power check, derivation half only ----
    der = [r for r in rows if r["half"] == "derivation"]
    pc = []
    for p in PERIODS:
        for t in SPEECH_TYPES:
            sel = [r for r in der if r["period"] == p and r["speech_type"] == t]
            pc.append({"period": p, "speech_type": t, "n_speeches": len(sel),
                       "n_speakers": len({r["speaker_id"] for r in sel}),
                       "n_speeches_main_sample": sum(r["in_main_sample"] for r in sel)})
    write_results(RESULTS / "03_power_check.csv", pc,
                  ["period", "speech_type", "n_speeches", "n_speakers", "n_speeches_main_sample"])
    print(f"Step 8. Power check (derivation half, speeches >= {MIN_TOKENS} tokens): {len(der)} speeches; "
          f"table in results/03_power_check.csv")

    # ---- step 9: hand-label input, derivation half, pre period ----
    pool = sorted(r["speech_id"] for r in der if r["period"] == "pre")
    rng = random.Random(SEED)
    pick = rng.sample(pool, N_HAND)
    rng.shuffle(pick)
    text_of = {r["speech_id"]: r for r in der}
    assert all(text_of[s]["sitting_date"] <= CUTOFF for s in pick)
    LABELS.mkdir(exist_ok=True)
    hl = LABELS / "hand_labels_input.csv"
    print(f"Step 9. Hand-label input: pool = {len(pool)} derivation-half pre-period speeches; drawn {len(pick)} "
          f"(random.Random({SEED}).sample, then shuffled); latest sitting date in the draw <= {CUTOFF}: True")
    if hl.exists():
        have_ids = [r["speech_id"] for r in csv.DictReader(open(hl))]
        print(f"  {hl.relative_to(ROOT)} exists: NOT rewritten. Its speech_id column (in order) equals the draw: "
              f"{have_ids == pick}; ids in the file: {len(have_ids)}; ids not in the draw: "
              f"{len(set(have_ids) - set(pick))}; ids of the draw missing from the file: {len(set(pick) - set(have_ids))}")
    else:
        with open(hl, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["speech_id", "text", "label"])
            w.writeheader()
            for s in pick:
                w.writerow({"speech_id": s, "text": text_of[s]["text"], "label": ""})
        print(f"  wrote {hl.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
