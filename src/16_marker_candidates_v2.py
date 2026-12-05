"""Candidate marker words, version 2 (plan.md, Measure, second and third amendments of 2 Dec 2026 to steps 2-4).

DERIVATION HALF ONLY (AGENTS.md rule 11). NOT frozen: writes the review file; Manuel marks keep / reason.
Supersedes src/16_marker_candidates.py (first amendments), kept for its committed results.

Input:  data/derived/speeches.csv, data/derived/speaker_lookup.csv;
        labels/second_person_marks_v2.csv (optional: the agent's hand marks of the flagged second-person forms)
Output: labels/marker_review.csv                    review file, blinded to speech type: rank; word;
                                                    excess_avg_per1000; share_late_mean_pct; speakers_late_total;
                                                    top_speaker_share_pct; nb_all_1..3; nb_content_1..3; keep;
                                                    reason. UTF-8 with BOM, ';', all fields quoted, decimal comma.
        data/derived/marker_candidates_by_type.csv  per-type values and p-values (gitignored, never printed)
        data/derived/marker_v2_tested.csv           every tested word: observed excess_avg, exceedances, p, BH pass
                                                    (gitignored; input of src/16_check_marker_candidates_v2.py)
        results/08_marker_candidates_v2.md          counts only, plus the second-person flags with the hand marks

Method (second amendments):
- speeches, tokens, digit rule as version 1. Rate in type t, year y = occurrences / tokens (all \\w+ tokens).
- excess_t = mean(rate 2025, rate 2026) - mean(rate 2019..2022); excess_avg = mean over the two types.
- excluded before ranking: closed-class list below; proper nouns (version 1 C8a); presence filter (version 1 C7).
- selection: year labels shuffled within type, B = 100,000, numpy default_rng(20595); one-sided
  p = (1 + #{excess_avg* >= observed}) / (1 + B); Benjamini-Hochberg q = 0.05 over the tested words.
- passing words ranked by excess_avg (ties alphabetical); every passing word in the review file (third amendment,
  no cap at 150); name masking, neighbours, idiolect columns as version 1.
- second-person verb forms (third amendment to step 4): flagged by SECOND_END / SECOND_PRON, checked by hand in
  labels/second_person_marks_v2.csv; words marked yes keep their row and rank with keep = no and SP_REASON. If a
  flagged word has no hand mark, the flags without a mark are written to data/derived/second_person_flags_unmarked.csv
  (gitignored) and the script stops before writing the review file.
Usage: python src/16_marker_candidates_v2.py [--draws N]   (N other than 100000 only for timing; then no file
is written)
Prints counts only. Never prints speech text, names, headings, or any word of the list.
"""

import codecs
import collections
import csv
import importlib
import re
import statistics
import sys
import time
from pathlib import Path

import numpy as np
from scipy import sparse

csv.field_size_limit(10**9)
sys.path.insert(0, str(Path(__file__).resolve().parent))
b7 = importlib.import_module("07_full_build")
v1 = importlib.import_module("16_marker_candidates")

ROOT = Path(__file__).resolve().parents[1]
DERIVED = ROOT / "data" / "derived"
RESULTS = ROOT / "results"
LABELS = ROOT / "labels"
HEADER = ("# tool: Claude Code on the web (CLI 2.1.334); model: claude-opus-5-5 "
          "(configured and last served, per get_session; effort high); script: src/16_marker_candidates_v2.py")
TYPES, PRE_YEARS, LATE_YEARS = v1.TYPES, v1.PRE_YEARS, v1.LATE_YEARS
YEARS = PRE_YEARS + LATE_YEARS
B_DRAWS = 100_000
SEED = 20595
Q_BH = 0.05

# Second amendment to step 2: fixed closed-class list (identical to plan.md).
CLOSED_CLASS = set("""
il lo la i gli le l un uno una
di d a ad da in con su per tra fra
del dello della dei degli delle dell al allo alla ai agli alle all dal dallo dalla dai dagli dalle dall
nel nello nella nei negli nelle nell sul sullo sulla sui sugli sulle sull col coi
io tu egli ella esso essa lui lei noi voi essi esse loro me te sé
mi ti si ci vi lo la li le gli ne m t s c
mio mia miei mie tuo tua tuoi tue suo sua suoi sue nostro nostra nostri nostre vostro vostra vostri vostre loro
essere essendo stato stata stati state sono sei è siamo siete ero eri era eravamo eravate erano fui fosti fu fummo
foste furono sarò sarai sarà saremo sarete saranno sarei saresti sarebbe saremmo sareste sarebbero sia siate siano
fossi fosse fossimo fossero
avere avendo avuto avuta avuti avute ho hai ha abbiamo avete hanno avevo avevi aveva avevamo avevate avevano ebbi
avesti ebbe avemmo aveste ebbero avrò avrai avrà avremo avrete avranno avrei avresti avrebbe avremmo avreste
avrebbero abbia abbiate abbiano avessi avesse avessimo avessero
e ed o od ma che se
""".split())
# Point 6: second-person flags (then checked by hand). Pronouns are in CLOSED_CLASS, so only verb endings remain.
SECOND_PRON = {"voi", "vi", "vostro", "vostra", "vostri", "vostre", "tu", "ti", "te", "tuo", "tua", "tuoi", "tue"}
SECOND_END = re.compile(r"(aste|este|iste|ate|ete|ite)$")
SP_REASON = ("excluded by rule: second-person verb form (step 4; addresses the government, tracks the "
             "majority/opposition switch)")
REVIEW_COLS = ["rank", "word", "excess_avg_per1000", "share_late_mean_pct", "speakers_late_total",
               "top_speaker_share_pct", "nb_all_1", "nb_all_2", "nb_all_3", "nb_content_1", "nb_content_2",
               "nb_content_3", "keep", "reason"]
BYTYPE_COLS = ["rank", "word", "excess_prepared_per1000", "excess_spontaneous_per1000", "excess_avg_per1000",
               "pre_mean_rate_prepared_per1000", "late_rate_prepared_per1000", "pre_mean_rate_spontaneous_per1000",
               "late_rate_spontaneous_per1000", "share_late_prepared_pct", "share_late_spontaneous_pct",
               "speakers_late_prepared", "speakers_late_spontaneous", "p", "exceedances"]


def excess_matrix(G, X, T):
    """G: groups (12 x n) sparse; X: counts (n x m); T: tokens (n). Return excess_avg (m) and per-type parts."""
    S = np.asarray((G @ X).todense())
    N = G @ T
    R = S / N[:, None]
    parts = {}
    for k, t in enumerate(TYPES):
        r = R[k * len(YEARS):(k + 1) * len(YEARS)]
        pre, late = r[:len(PRE_YEARS)].mean(axis=0), r[len(PRE_YEARS):].mean(axis=0)
        parts[t] = (late - pre, pre, late)
    return (parts["prepared"][0] + parts["spontaneous"][0]) / 2, parts


def group_matrix(type_idx, year_idx, n):
    g = type_idx * len(YEARS) + year_idx
    return sparse.csr_matrix((np.ones(n), (g, np.arange(n))), shape=(len(TYPES) * len(YEARS), n))


def main():
    draws = int(sys.argv[sys.argv.index("--draws") + 1]) if "--draws" in sys.argv else B_DRAWS
    write = draws == B_DRAWS
    print("\n" + HEADER + " (stdout)")
    rows = list(csv.DictReader(open(DERIVED / "speeches.csv", encoding="utf-8")))
    n0 = len(rows)
    rows = [r for r in rows if r["half"] == "derivation"]
    print(f"Filter 1, half = derivation (rule 11): {n0} -> {len(rows)} speeches")
    n1 = len(rows)
    rows = [r for r in rows if r["speech_type"] in TYPES]
    print(f"Filter 2, speech_type prepared or spontaneous: {n1} -> {len(rows)} speeches")
    n2 = len(rows)
    rows = [r for r in rows if r["period"] in ("pre", "late")]
    print(f"Filter 3, period pre or late: {n2} -> {len(rows)} speeches")
    assert all(r["half"] == "derivation" for r in rows)
    rows.sort(key=lambda r: r["speech_id"])
    n = len(rows)
    for r in rows:
        r["year"] = int(r["sitting_date"][:4])
        assert r["year"] in (PRE_YEARS if r["period"] == "pre" else LATE_YEARS)

    # ---- tokens, counts, capitalisation, presence, speakers ----
    occ, cap_mid, n_mid = [], collections.Counter(), collections.Counter()
    late_present = collections.Counter()
    spk_type = collections.defaultdict(set)
    late_occ = collections.defaultdict(collections.Counter)
    late_tokens = []
    tok_mismatch = 0
    for r in rows:
        toks = v1.tokens_with_case(r["text"])
        tok_mismatch += len(toks) != int(r["n_tokens"])
        c = collections.Counter(w for w, _, _ in toks)
        occ.append(c)
        for w, up, mid in toks:
            if mid:
                n_mid[w] += 1
                cap_mid[w] += up
        if r["period"] == "late":
            late_tokens.append([w for w, _, _ in toks])
            for w in c:
                late_present[(w, r["speech_type"])] += 1
                spk_type[(w, r["speech_type"])].add(r["speaker_id"])
                late_occ[w][r["speaker_id"]] += c[w]
    T = np.array([sum(c.values()) for c in occ], dtype=float)
    print(f"Token count per speech equal to n_tokens: {n - tok_mismatch} of {n} (denominator = all \\w+ tokens)")
    n_late = {t: sum(1 for r in rows if r["period"] == "late" and r["speech_type"] == t) for t in TYPES}

    def cap_share(w):
        return cap_mid[w] / n_mid[w] if n_mid[w] else None

    all_types = sorted({w for c in occ for w in c})
    digit = [w for w in all_types if any(ch.isdigit() for ch in w)]
    scored = [w for w in all_types if w not in set(digit)]
    closed = [w for w in scored if w in CLOSED_CLASS]
    open_w = [w for w in scored if w not in CLOSED_CLASS]
    proper = [w for w in open_w if cap_share(w) is not None and cap_share(w) >= v1.CAP_PROPER]
    pset = set(proper)
    rest = [w for w in open_w if w not in pset]
    sl = {w: {t: late_present[(w, t)] / n_late[t] for t in TYPES} for w in rest}
    tested = [w for w in rest if (sl[w]["prepared"] + sl[w]["spontaneous"]) / 2 >= v1.MIN_PRESENCE]
    print(f"Word types: {len(all_types)}; with a digit, not scored: {len(digit)}; scored: {len(scored)}; "
          f"closed-class excluded: {len(closed)} (list size {len(CLOSED_CLASS)}); proper nouns removed: "
          f"{len(proper)}; presence filter: {len(rest)} -> {len(tested)} words tested")

    # ---- observed excess, permutation test ----
    col = {w: j for j, w in enumerate(tested)}
    ri, ci, vals = [], [], []
    for i, c in enumerate(occ):
        for w, k in c.items():
            j = col.get(w)
            if j is not None:
                ri.append(i); ci.append(j); vals.append(k)
    X = sparse.csr_matrix((np.array(vals, float), (ri, ci)), shape=(n, len(tested)))
    type_idx = np.array([TYPES.index(r["speech_type"]) for r in rows])
    year_obs = np.array([YEARS.index(r["year"]) for r in rows])
    obs, parts = excess_matrix(group_matrix(type_idx, year_obs, n), X, T)
    rng = np.random.default_rng(SEED)
    idx = [np.where(type_idx == k)[0] for k in range(len(TYPES))]
    exceed = np.zeros(len(tested), dtype=np.int64)
    t0 = time.time()
    for _ in range(draws):
        yr = year_obs.copy()
        for ix in idx:
            yr[ix] = rng.permutation(year_obs[ix])
        perm, _ = excess_matrix(group_matrix(type_idx, yr, n), X, T)
        exceed += perm >= obs - 1e-12
    print(f"Permutation test: {draws} draws (seed {SEED}, years shuffled within type) in {time.time() - t0:.0f} s")
    p = (1 + exceed) / (1 + draws)
    m = len(tested)
    order = np.argsort(p, kind="stable")
    ok = p[order] <= Q_BH * np.arange(1, m + 1) / m
    k_bh = int(np.max(np.where(ok)[0]) + 1) if ok.any() else 0
    passed_bh = np.zeros(m, bool)
    passed_bh[order[:k_bh]] = True
    print(f"Benjamini-Hochberg q = {Q_BH}: {int(passed_bh.sum())} of {m} pass; for reference, p < 0.01: "
          f"{int((p < 0.01).sum())} (about {0.01 * m:.0f} expected by chance if no word rose); smallest attainable p: "
          f"{1 / (1 + draws):.2e}; words at the smallest p: {int((exceed == 0).sum())}")
    if not write:
        print("Timing run: no file written.")
        return

    # ---- ranking, names, neighbours ----
    lookup = list(csv.DictReader(open(DERIVED / "speaker_lookup.csv", encoding="utf-8")))
    name_tokens = {b7.norm_tok(t) for r in lookup for t in v1.TOKEN.findall(r["name"])
                   if len(t) >= 2 and b7.norm_tok(t) not in v1.NAME_STOP}
    del lookup

    def name_status(w):
        if b7.norm_tok(w) not in name_tokens:
            return None
        c = cap_share(w)
        return "visible" if c is not None and c <= v1.CAP_COMMON else "masked"

    cands = sorted((w for w in tested if passed_bh[col[w]]), key=lambda w: (-obs[col[w]], w))
    top = cands
    st = {w: name_status(w) for w in cands}
    n_masked_c = sum(s == "masked" for s in st.values())
    n_masked_top = sum(st[w] == "masked" for w in top)
    n_visible_top = sum(st[w] == "visible" for w in top)
    print(f"Candidates (BH pass): {len(cands)}; in the review file: {len(top)}; masked as names: {n_masked_c} "
          f"({n_masked_top} in the file); lookup tokens visible as ordinary words in the file: {n_visible_top}")

    topset = set(top)
    nb = {w: collections.Counter() for w in top}
    nocc = collections.Counter()
    for toks in late_tokens:
        for i, w in enumerate(toks):
            if w in topset and st[w] != "masked":
                nocc[w] += 1
                if i > 0:
                    nb[w][toks[i - 1]] += 1
                if i + 1 < len(toks):
                    nb[w][toks[i + 1]] += 1
    nb_masked = collections.Counter()

    def show_nb(w2):
        c = cap_share(w2)
        if c is not None and c >= v1.CAP_PROPER:
            nb_masked["proper"] += 1
            return v1.PROPER
        if name_status(w2) == "masked":
            nb_masked["name"] += 1
            return v1.MASK_NAME
        return w2

    def top3(w, content):
        items = sorted(((k, w2) for w2, k in nb[w].items() if not content or w2 not in v1.FUNCTION_WORDS),
                       key=lambda x: (-x[0], x[1]))[:3]
        cells = [f"{show_nb(w2)} ({v1.comma(100 * k / nocc[w], 1)}%)" for k, w2 in items]
        return cells + [""] * (3 - len(cells))

    # ---- second-person flags and hand marks (third amendment to step 4) ----
    vis = [w for w in top if st[w] != "masked"]
    flags = [(w, "pronoun" if w in SECOND_PRON else "ending -" + SECOND_END.search(w).group(1))
             for w in vis if w in SECOND_PRON or SECOND_END.search(w)]
    marks_path = LABELS / "second_person_marks_v2.csv"
    marks = {r["word"]: r["second_person"] for r in csv.DictReader(open(marks_path, encoding="utf-8"))}
    assert set(marks.values()) <= {"yes", "no"} and set(marks) <= {w for w, _ in flags}, "marks for unflagged words"
    unmarked = [(w, why) for w, why in flags if w not in marks]
    if unmarked:
        with open(DERIVED / "second_person_flags_unmarked.csv", "w", encoding="utf-8", newline="") as f:
            wr = csv.writer(f)
            wr.writerow(["word", "flag"])
            wr.writerows(unmarked)
        sys.exit(f"{len(unmarked)} flagged words have no hand mark: written to "
                 "data/derived/second_person_flags_unmarked.csv; mark them in labels/second_person_marks_v2.csv")
    excluded = {w for w, _ in flags if marks[w] == "yes"}
    print(f"Second-person flags among the {len(vis)} visible candidates: {len(flags)}; marked yes by hand and "
          f"excluded by rule: {len(excluded)}")

    review, bytype = [], []
    for rank, w in enumerate(top, 1):
        j = col[w]
        if st[w] == "masked":
            review.append([rank, v1.MASK_NAME] + [""] * 10 +
                          ["no", "masked: token of a deputy's name (step 4: proper noun / person)"])
            bytype.append([rank, v1.MASK_NAME] + [""] * (len(BYTYPE_COLS) - 2))
            continue
        tot = sum(late_occ[w].values())
        spk_total = spk_type[(w, "prepared")] | spk_type[(w, "spontaneous")]
        slm = (sl[w]["prepared"] + sl[w]["spontaneous"]) / 2
        review.append([rank, w, v1.comma(1000 * obs[j], 3), v1.comma(100 * slm), len(spk_total),
                       v1.comma(100 * max(late_occ[w].values()) / tot, 1)] + top3(w, False) + top3(w, True) +
                      (["no", SP_REASON] if w in excluded else ["", ""]))
        ep, pp_, lp = parts["prepared"]
        es, ps, ls = parts["spontaneous"]
        bytype.append([rank, w, 1000 * ep[j], 1000 * es[j], 1000 * obs[j], 1000 * pp_[j], 1000 * lp[j],
                       1000 * ps[j], 1000 * ls[j], 100 * sl[w]["prepared"], 100 * sl[w]["spontaneous"],
                       len(spk_type[(w, "prepared")]), len(spk_type[(w, "spontaneous")]), p[j], int(exceed[j])])
        assert w not in CLOSED_CLASS and not any(ch.isdigit() for ch in w) and passed_bh[j] and slm >= v1.MIN_PRESENCE
    print(f"Neighbour cells written [proper noun]: {nb_masked['proper']}; [masked: name]: {nb_masked['name']}")

    # ---- write ----
    path = LABELS / "marker_review.csv"
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        wr = csv.writer(f, delimiter=";", quoting=csv.QUOTE_ALL)
        wr.writerow(REVIEW_COLS)
        wr.writerows(review)
    back = list(csv.reader(open(path, encoding="utf-8-sig", newline=""), delimiter=";"))
    assert back[0] == REVIEW_COLS and len(back) == len(top) + 1 and path.read_bytes().startswith(codecs.BOM_UTF8)
    print(f"Wrote {path.relative_to(ROOT)}: {len(back) - 1} rows, {len(back[0])} columns")
    with open(DERIVED / "marker_candidates_by_type.csv", "w", encoding="utf-8", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(BYTYPE_COLS)
        wr.writerows(bytype)
    with open(DERIVED / "marker_v2_tested.csv", "w", encoding="utf-8", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["word", "excess_avg", "exceedances", "p", "bh_pass"])
        for w in tested:
            wr.writerow([w, repr(float(obs[col[w]])), int(exceed[col[w]]), repr(float(p[col[w]])),
                         bool(passed_bh[col[w]])])
    print("Wrote data/derived/marker_candidates_by_type.csv and data/derived/marker_v2_tested.csv "
          "(gitignored, not printed)")

    md = [HEADER, "", "# Marker candidates for review, version 2 (derivation half only, NOT frozen)", "",
          "Method: plan.md, Measure, second amendments of 2 Dec 2026 to steps 2-4. Review file: "
          "`labels/marker_review.csv` (blinded to speech type). Per-type values and p-values: "
          "`data/derived/marker_candidates_by_type.csv`, gitignored, moved to results/ only after the freeze.", "",
          "## Speeches used (derivation half, prepared or spontaneous, pre or late)", "",
          f"Filters: all speeches {n0} -> derivation half {n1} -> prepared or spontaneous {n2} -> pre or late {n}.",
          "", "| | " + " | ".join(str(y) for y in YEARS) + " |", "|---|" + "---|" * len(YEARS)]
    for t in TYPES:
        md.append(f"| {t}: speeches | " + " | ".join(
            str(sum(1 for r in rows if r['speech_type'] == t and r['year'] == y)) for y in YEARS) + " |")
    for t in TYPES:
        md.append(f"| {t}: tokens | " + " | ".join(
            str(int(sum(T[i] for i, r in enumerate(rows) if r['speech_type'] == t and r['year'] == y)))
            for y in YEARS) + " |")
    for t in TYPES:
        md.append(f"| {t}: median length (tokens) | " + " | ".join(
            f"{statistics.median(int(r['n_tokens']) for r in rows if r['speech_type'] == t and r['year'] == y):g}"
            for y in YEARS) + " |")
    md += ["", "## Words", "", "| step | count |", "|---|---|",
           f"| word types in the speeches used | {len(all_types)} |",
           f"| containing a digit, not scored | {len(digit)} |",
           f"| scored | {len(scored)} |",
           f"| closed-class words excluded (list of {len(CLOSED_CLASS)} forms) | {len(closed)} |",
           f"| proper nouns removed (capitalised mid-sentence >= 90%) | {len(proper)} |",
           f"| **tested** (passed the presence filter) | **{m}** |",
           f"| p < 0.01, for reference (about {0.01 * m:.0f} expected by chance if no word rose) | {int((p < 0.01).sum())} |",
           f"| **pass Benjamini-Hochberg, q = 0.05** (candidates) | **{int(passed_bh.sum())}** |",
           f"| words at the smallest attainable p (1 / {draws + 1}) | {int((exceed == 0).sum())} |",
           f"| candidates masked as a deputy-name token | {n_masked_c} |",
           f"| rows in the review file (all candidates) / of which masked | {len(top)} / {n_masked_top} |",
           f"| rows excluded by rule as second-person verb forms (keep = no) | {len(excluded)} |",
           f"| rows left for Manuel's review | {len(top) - n_masked_top - len(excluded)} |",
           f"| lookup-name tokens visible as ordinary words in the file | {n_visible_top} |",
           f"| neighbour cells `[proper noun]` / `[masked: name]` | {nb_masked['proper']} / {nb_masked['name']} |", ""]
    if len(cands) < 50:
        md.append(f"Fewer than 50 candidates pass ({len(cands)}): the final list will be shorter; the threshold "
                  "is not lowered (second amendment to step 3).")
        md.append("")
    md += ["## Second-person forms among the visible candidates", "",
           f"Flagged by rule (second-person pronouns or endings -ate / -ete / -ite / -aste / -este / -iste): "
           f"{len(flags)} of {len(vis)}; marked second person by hand (the agent, `labels/second_person_marks_v2.csv`) "
           f"and excluded by rule (third amendment to step 4): **{len(excluded)} of {len(vis)}** "
           f"({100 * len(excluded) / len(vis):.1f}%).", "",
           "| word | flag | second person (hand) |", "|---|---|---|"]
    md += [f"| {w} | {why} | {marks.get(w, '')} |" for w, why in flags]
    md += ["", "No per-type number for any word is reported here (blinding of the review, plan.md step 4)."]
    (RESULTS / "08_marker_candidates_v2.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("Wrote results/08_marker_candidates_v2.md")


if __name__ == "__main__":
    main()
