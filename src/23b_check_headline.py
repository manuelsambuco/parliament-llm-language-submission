"""Run 1, stage 2b: the checking-results skill (.claude/skills/checking-results/SKILL.md), all 8 steps, on the headline
late x prepared, main sample B (src/23_stage2_main_test.py, results/14_main_test.md).

Step 1  recount every filter with plain csv code (no src/20) and compare with the counts printed in
        results/12_analysis_test_half.md at commit a3cd4cd and results/14_main_test.md at commit a86bb8a (rule 22).
Step 2  every rule of data/README.md "Rules" on data/derived/ (own code; src/08 not used): pass / fail, violating rows.
Step 3  headline from src/23 (full precision, via src/20) vs the independent src/23_check_main_test.py value read from
        results/14_main_test_check.md at commit b3a38a0.
Step 4  period labels shuffled at random across the model speeches of B (numpy default_rng(20595), 500 draws), main
        model refit; where the real estimate falls.
Step 5  (a) n-gram scan: every 10-token sequence of any turn dated after 29 Nov 2022 that never occurs in a turn dated
        on or before it, searched in every committed text file; counts per file only, never the text. (b) scripts
        committed before the FROZEN commit 57c5ecb that read the speech text: does each filter half = derivation?
        (mechanical listing; the conclusion is traced, stated in the report).
Steps 6-8 are written by hand in results/14b_check_headline.md below the script's output (choices, sources, log).

Never prints text, names, headings or name tokens (AGENTS.md 8, 10, 18, 19, 24); counts only.
Usage: uv run python src/23b_check_headline.py > results/14b_check_headline_stdout.txt
       uv run python src/23b_check_headline.py --step2-only > results/14b_check_headline_step2_stdout.txt
       (step 2 alone; see step2_only())
"""

import collections
import csv
import importlib
import io
import math
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

import numpy as np

csv.field_size_limit(10**9)
sys.path.insert(0, str(Path(__file__).resolve().parent))
L = importlib.import_module("20_run1_lib")

ROOT = L.ROOT
SCRIPT = "src/23b_check_headline.py"
OUT = L.RESULTS / "14b_check_headline_auto.md"
REF12, REF14, REF14C, FROZEN = "a3cd4cd", "a86bb8a", "b3a38a0", "57c5ecb"
CUTOFF = "2022-11-29"
NGRAM = 10
DRAWS = 500
NAME_STOP = {"DELL", "DELLA", "DELLE", "DELLO", "DEGLI", "DALL", "DALLA", "DALLE", "DAGLI", "NELL", "NELLA",
             "NELLE", "NEGLI", "SULL", "SULLA", "SULLE", "SUGLI", "ALLA", "ALLE", "AGLI", "COME", "PER", "CON"}


def git_show(commit, path):
    return subprocess.run(["git", "show", f"{commit}:{path}"], cwd=ROOT, capture_output=True,
                          check=True).stdout.decode()


def ints_after(text, pattern):
    m = re.search(pattern, text)
    assert m, pattern
    return [int(x) for x in m.groups()]


def norm(s):
    s = unicodedata.normalize("NFKD", s)
    return "".join(c for c in s if not unicodedata.combining(c)).upper()


# =============================== step 1 ===============================
def step1(say):
    say("## Step 1. Recount every filter (plain csv code, not src/20) vs the printed counts")
    with open(L.DERIVED / "speeches.csv", encoding="utf-8", newline="") as f:
        sp = [{k: r[k] for k in ("speech_id", "half", "in_main_sample", "period", "legislature", "speaker_id",
                                 "speech_type")} for r in csv.DictReader(f)]
    t12 = git_show(REF12, "results/12_analysis_test_half.md")
    exp = {
        "half = test": ints_after(t12, r"1\. half = test: (\d+) -> (\d+)"),
        "in_main_sample (A)": ints_after(t12, r"2\. in_main_sample .*?: (\d+) -> (\d+)"),
        "main sample B": ints_after(t12, r"3\. main sample B .*?: (\d+) -> (\d+) speeches; deputies (\d+) -> (\d+)"),
    }
    test = [r for r in sp if r["half"] == "test"]
    A = [r for r in test if r["in_main_sample"] == "True"]
    pre18 = {r["speaker_id"] for r in A if r["period"] == "pre" and r["legislature"] == "18"}
    late = {r["speaker_id"] for r in A if r["period"] == "late"}
    B = [r for r in A if r["speaker_id"] in pre18 & late]
    mine = {"half = test": [len(sp), len(test)], "in_main_sample (A)": [len(test), len(A)],
            "main sample B": [len(A), len(B), len({r["speaker_id"] for r in A}), len({r["speaker_id"] for r in B})]}
    say("| filter (stage 0, src/21) | recount | printed in results/12 at " + REF12 + " | equal |")
    say("|---|---|---|---|")
    bad = 0
    for k in exp:
        say(f"| {k} | {mine[k]} | {exp[k]} | {mine[k] == exp[k]} |")
        bad += mine[k] != exp[k]

    # stage 2 filters, recomputed from the analysis CSV with csv only
    with open(L.ANALYSIS, encoding="utf-8", newline="") as f:
        next(f)
        rows = list(csv.DictReader(f))
    t14 = git_show(REF14, "results/14_main_test.md")
    secs = t14.split("\n## ")

    def sec(start):
        return [s for s in secs if s.startswith(start)][0]

    def model_rows(rr):
        rr = [r for r in rr if r["speech_type"] in ("prepared", "spontaneous")]
        tot = collections.Counter()
        for r in rr:
            tot[r["dep"]] += int(r["marker_count"])
        return [r for r in rr if tot[r["dep"]] > 0]

    out = {}
    rB = [r for r in rows if r["main_B"] == "1"]
    out["1. Main sample B"] = (rows, rB, model_rows(rB))
    rB27 = [r for r in rB if r["row27"] == "0"]
    out["2. Main sample B without"] = (rows, rB27, model_rows(rB27))
    out["3. Main sample A"] = (rows, rows, model_rows(rows))
    say()
    say("| model (stage 2, src/23) | recount: file -> sample -> model sample (speeches) | printed in results/14 at "
        + REF14 + " | equal | period x type cells equal |")
    say("|---|---|---|---|---|")
    for k, (r0, r1, r2) in out.items():
        s = sec(k)
        nums = [int(x) for x in re.findall(r"-> (\d+) speeches", s)]
        mine_k = [len(r1), len(r2)] if k != "2. Main sample B without" else [len(rB), len(r1), len(r2)]
        printed = [nums[0], nums[-1]] if k != "2. Main sample B without" else [nums[0], nums[1], nums[-1]]
        cells_ok = True
        for p in L.PERIODS:
            m = re.search(rf"\| {p} \| (\d+) / (\d+) \| (\d+) / (\d+) \|", s)
            got = []
            for t in ("prepared", "spontaneous"):
                sel = [r for r in r2 if r["period"] == p and r["speech_type"] == t]
                got += [len(sel), len({r["dep"] for r in sel})]
            cells_ok &= got == [int(x) for x in m.groups()]
        eq = mine_k == printed
        bad += (not eq) + (not cells_ok)
        say(f"| {k} | {mine_k} | {printed} | {eq} | {cells_ok} |")
    say(f"Step 1 result: {'all counts equal' if bad == 0 else f'{bad} differences'}.")
    return bad


# =============================== step 2 ===============================
def step2(say):
    say()
    say("## Step 2. data/README.md Rules on data/derived/ (own code)")
    with open(L.DERIVED / "speeches.csv", encoding="utf-8", newline="") as f:
        sp = list(csv.DictReader(f))
    with open(L.DERIVED / "sittings.csv", encoding="utf-8", newline="") as f:
        sit = {r["sitting_id"]: r for r in csv.DictReader(f)}
    with open(L.DERIVED / "speaker_lookup.csv", encoding="utf-8", newline="") as f:
        lk = list(csv.DictReader(f))
    with open(L.DERIVED / "turns.csv", encoding="utf-8", newline="") as f:
        turns = [{k: r[k] for k in ("sitting_id", "speaker_key", "label_kind", "label", "paren_type",
                                    "speaker_key_valid")} for r in csv.DictReader(f)]
    res = []

    def add(rule, check, nbad, note=""):
        res.append((rule, check, "pass" if nbad == 0 else "FAIL", nbad, note))

    add(1, "speech_id unique", len(sp) - len({r["speech_id"] for r in sp}))
    add(2, "speaker_id and sitting_id non-empty", sum(1 for r in sp if not r["speaker_id"] or not r["sitting_id"]))
    nonnum = collections.Counter(t["sitting_id"] for t in turns if t["speaker_key_valid"] != "True")
    # 4 Dec 2026 (Manuel; mistakes.md): the full build's per-sitting report is results/03_parse_counts.csv (src/07);
    # the first version read the phase-1 file results/02_speech_build_counts.csv and reported a false FAIL.
    rep = L.RESULTS / "03_parse_counts.csv"
    rep_n = {}
    with open(rep, newline="", encoding="utf-8") as f:
        next(f)
        for r in csv.DictReader(f):
            rep_n[r["sitting_id"]] = int(r["n_turns_non_numeric_idpersona"])
    bad2 = {s for s in set(nonnum) | {s for s, n in rep_n.items() if n} if nonnum.get(s, 0) != rep_n.get(s)}
    add(2, "non-numeric idPersona turns reported per sitting (results/03_parse_counts.csv, full build)", len(bad2),
        f"turns with non-numeric idPersona in turns.csv: {sum(nonnum.values())} in {len(nonnum)} sittings; in the "
        f"per-sitting file: {sum(rep_n.values())} in {sum(1 for n in rep_n.values() if n)} sittings, file covers "
        f"{len(rep_n)} sittings; sittings whose count differs or is missing: {len(bad2)}")
    add(3, "sitting_id of every speech exists in sittings.csv", sum(1 for r in sp if r["sitting_id"] not in sit))
    leg = {"18": ("2018-03-23", "2022-10-12"), "19": ("2022-10-13", "2099-12-31")}
    add(4, "sitting_date inside its legislature's dates",
        sum(1 for r in sp if not leg[r["legislature"]][0] <= r["sitting_date"] <= leg[r["legislature"]][1]))
    add(4, "sitting_date equals the list-page date (sittings.csv sitting_date_list)",
        sum(1 for r in sp if r["sitting_date"] != sit[r["sitting_id"]]["sitting_date_list"]))
    add(5, "period matches sitting_date", sum(1 for r in sp if r["period"] != L.b7.period_of(r["sitting_date"])))
    add(6, "n_tokens >= 150", sum(1 for r in sp if int(r["n_tokens"]) < 150))
    add(7, "role = deputy", sum(1 for r in sp if r["role"] != "deputy"))
    halves = collections.defaultdict(set)
    for r in sp:
        halves[r["speaker_id"]].add(r["half"])
    add(8, "each speaker_id has one half", sum(1 for v in halves.values() if len(v) != 1))
    add(9, "speech_type one of the four labels",
        sum(1 for r in sp if r["speech_type"] not in ("prepared", "spontaneous", "procedural", "other.unclear")))
    add(10, "marker_rate empty or >= 0", sum(1 for r in sp if r["marker_rate"] and float(r["marker_rate"]) < 0),
        f"non-empty marker_rate cells: {sum(1 for r in sp if r['marker_rate'])} (the column is never filled; run 1 "
        f"keeps marker counts in results/12)")
    sampled = {s for s, r in sit.items() if r["sampled"] == "True"}
    with_speech = {r["sitting_id"] for r in sp}
    wo = sampled - with_speech
    with open(L.RESULTS / "03_sittings_without_speeches.csv", newline="") as f:
        next(f)
        listed = {r["sitting_id"]: r["reason"] for r in csv.DictReader(f)}
    add(11, "every sampled sitting has >= 1 speech, or is listed with a reason (results/03_sittings_without_speeches.csv)",
        sum(1 for s in wo if not listed.get(s)), f"sampled sittings {len(sampled)}; without a speech {len(wo)}; "
                                                 f"listed with a reason {sum(1 for s in wo if listed.get(s))}")
    toks = {norm(w) for r in lk for w in re.findall(r"\w+", r["name"]) if len(w) >= 4 and norm(w) not in NAME_STOP}
    full = {norm(r["name"]) for r in lk}
    other = [c for c in sp[0] if c not in ("text", "stage_directions", "phase")]
    hits = collections.Counter()
    vals = collections.defaultdict(set)
    for r in sp:
        for c in other:
            v = r[c]
            if not v:
                continue
            if norm(v) in full or {norm(w) for w in re.findall(r"\w+", v)} & toks:
                hits[c] += 1
                vals[c].add(v)
    add(12, "no speaker name (full name, or a name token of >= 4 characters) in columns other than text, "
            "stage_directions, phase", sum(hits.values()),
        "rows with a hit by column: " + (", ".join(f"{c} {n} rows, {len(vals[c])} distinct values"
                                                   for c, n in sorted(hits.items())) or "none"))
    add(13, "paren_type one of group / role / government / other.unclear",
        sum(1 for r in sp if r["paren_type"] not in ("group", "role", "government", "other.unclear")))
    with open(L.DERIVED / "label_classes.csv", encoding="utf-8", newline="") as f:
        classified = {(r["label_kind"], r["label"]) for r in csv.DictReader(f)}
    labels = {(t["label_kind"], t["label"]) for t in turns if t["label"]}
    add(13, "every distinct label of turns.csv classified in data/derived/label_classes.csv",
        len(labels - classified), f"distinct labels {len(labels)}")
    by_id = collections.defaultdict(set)
    by_key = collections.defaultdict(set)
    for r in lk:
        by_id[r["speaker_id"]].add(r["speaker_key"])
        by_key[r["speaker_key"]].add(r["speaker_id"])
    add(14, "speaker_id <-> speaker_key one-to-one in the lookup",
        sum(1 for v in by_id.values() if len(v) != 1) + sum(1 for v in by_key.values() if len(v) != 1))
    add(15, "speaker_key numeric", sum(1 for r in lk if not r["speaker_key"].isdigit()))
    say("| rule | check | result | violating rows | note |")
    say("|---|---|---|---|---|")
    for r in res:
        say(f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} | {r[4]} |")
    return [r for r in res if r[2] == "FAIL"]


# =============================== step 3 ===============================
def step3(say):
    say()
    say("## Step 3. Headline recomputed by a script that shares no code (src/23_check_main_test.py)")
    rows = L.model_sample(L.restrict(L.read_analysis(), lambda *a: None, "B"), lambda *a: None)
    res = L.fit(rows, L.MAIN_TERMS, L.main_x)
    b, se, lo, hi, _ = L.coef(res, "late_x_prepared")
    chk = git_show(REF14C, "results/14_main_test_check.md")
    bi = float(re.search(r"b = (-?[\d.]+)", chk).group(1))
    sei = float(re.search(r"rescaled to G/\(G-1\) only ([\d.]+)", chk).group(1))
    say("| quantity | src/23 (via src/20), full precision | src/23_check_main_test.py (results/14_main_test_check.md at "
        + REF14C + ", 6 decimals) | difference |")
    say("|---|---|---|---|")
    say(f"| b of late x prepared | {b:.8f} | {bi:.6f} | {b - bi:.2e} |")
    say(f"| SE, G/(G-1) | {se:.8f} | {sei:.6f} | {se - sei:.2e} |")
    say(f"| exp(b) - 1 | {100 * (math.exp(b) - 1):.4f}% | {100 * (math.exp(bi) - 1):.4f}% | |")
    say("Caveat: independent in code, not in library: both use statsmodels' Poisson GLM.")
    return b, abs(b - bi) < 5e-6 and abs(se - sei) < 5e-6, rows, res


# =============================== step 4 ===============================
def step4(say, rows, b_obs):
    say()
    say(f"## Step 4. Period labels shuffled across the model speeches of B ({DRAWS} draws, seed {L.SEED})")
    rng = np.random.default_rng(L.SEED)
    periods = [r["period"] for r in rows]
    draws, fails = [], 0
    for _ in range(DRAWS):
        perm = rng.permutation(len(rows))
        sh = [dict(r, period=periods[j]) for r, j in zip(rows, perm)]
        try:
            res = L.fit(sh, L.MAIN_TERMS, L.main_x, with_se=False, check_sm=False)
            if not res["converged"]:
                fails += 1
                continue
            draws.append(float(res["b"][res["terms"].index("late_x_prepared")]))
        except (AssertionError, np.linalg.LinAlgError):
            fails += 1
    d = np.array(draws)
    p2 = (1 + np.sum(np.abs(d) >= abs(b_obs))) / (1 + len(d))
    say(f"Draws: {DRAWS}; failed fits: {fails}; used: {len(d)}. Shuffled b of late x prepared: mean {d.mean():.4f}, "
        f"SD {d.std(ddof=1):.4f}, 2.5% {np.percentile(d, 2.5):.4f}, 97.5% {np.percentile(d, 97.5):.4f}.")
    say(f"Real b = {b_obs:.4f}: share of shuffled b below it {np.mean(d < b_obs):.3f}; two-sided p = (1 + #|b_shuf| >= "
        f"|b_real|) / (1 + draws) = {p2:.3f}.")
    say("Reading: the shuffle breaks any link between period and the outcome; the shuffled distribution is centred "
        "near 0 if the model code introduces no artefact. The real estimate is not significant on the clustered SE "
        "either, so there is no effect here that should 'disappear'; the step checks the code, not the effect.")
    return d


# =============================== step 5 ===============================
def ngram_hashes(ids):
    a = np.asarray(ids, dtype=np.uint64)
    if len(a) < NGRAM:
        return np.empty(0, dtype=np.uint64)
    h = np.zeros(len(a) - NGRAM + 1, dtype=np.uint64)
    P = np.uint64(1099511628211)
    with np.errstate(over="ignore"):
        for k in range(NGRAM):
            h = h * P + a[k:len(a) - NGRAM + 1 + k] + np.uint64(1)
    return h


def step5(say):
    say()
    say("## Step 5. Post-cutoff text in committed files; test half before FROZEN")
    vocab = {}

    def ids(text):
        return [vocab.setdefault(w, len(vocab)) for w in re.findall(r"\w+", unicodedata.normalize("NFC", text).lower())]

    post, pre = [], []
    n_post = n_pre = 0
    with open(L.DERIVED / "turns.csv", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            for field in ("text", "stage_directions"):
                h = ngram_hashes(ids(r[field]))
                if r["sitting_date"] > CUTOFF:
                    post.append(h)
                    n_post += field == "text"
                else:
                    pre.append(h)
                    n_pre += field == "text"
    post = np.unique(np.concatenate(post))
    pre = np.unique(np.concatenate(pre))
    only_post = np.setdiff1d(post, pre, assume_unique=True)
    say(f"(a) turns.csv: {n_post} turns dated after {CUTOFF}, {n_pre} on or before (text and stage directions, every "
        f"role); distinct {NGRAM}-token sequences after the cutoff {len(post)}, of which never seen before it "
        f"{len(only_post)}.")
    files = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, check=True).stdout.decode().split()
    scanned, hit_files = 0, []
    for p in files:
        if p.startswith("data/raw/") or p.endswith((".gz", ".png", ".pdf", ".lock")):
            continue
        try:
            txt = (ROOT / p).read_text(encoding="utf-8-sig")
        except (UnicodeDecodeError, IsADirectoryError, FileNotFoundError):
            continue
        scanned += 1
        h = ngram_hashes([vocab.get(w, len(vocab) + 1 + i) for i, w in
                          enumerate(re.findall(r"\w+", unicodedata.normalize("NFC", txt).lower()))])
        n = int(np.isin(h, only_post).sum())
        if n:
            hit_files.append((p, n))
    say(f"    committed text files scanned: {scanned} (data/raw excluded); files containing a post-cutoff-only "
        f"{NGRAM}-token sequence: {len(hit_files)}" + (": " + "; ".join(f"{p} ({n} sequences)" for p, n in hit_files)
                                                       if hit_files else "."))
    # (b) scripts at the parent of the FROZEN commit that read the text field
    say(f"(b) scripts in src/ at {FROZEN}^ (before the marker list was FROZEN) that read the speech text, and whether "
        f"they filter half = derivation (mechanical listing):")
    ls = subprocess.run(["git", "ls-tree", "--name-only", f"{FROZEN}^", "src/"], cwd=ROOT, capture_output=True,
                        check=True).stdout.decode().split()
    say("| script | reads a text field | mentions half / derivation |")
    say("|---|---|---|")
    for p in sorted(ls):
        if not p.endswith(".py"):
            continue
        code = git_show(f"{FROZEN}^", p)
        reads = bool(re.search(r"\[\s*[\"']text[\"']\s*\]", code))
        half = bool(re.search(r"[\"']derivation[\"']|half", code))
        if reads:
            say(f"| {p} | {reads} | {half} |")
    return hit_files


STEP2_REF = "b579576"   # commit of the full run whose other lines --step2-only keeps


def step2_only():
    """--step2-only (Manuel, 4 Dec 2026): re-run step 2 alone and rewrite results/14b_check_headline_auto.md from the
    file at STEP2_REF, replacing only the '## Step 2' section and the 'step 2 failing rules' count of the summary line;
    the header says which lines come from which run. Stdout: step 2 only."""
    say = L.Out(SCRIPT + " --step2-only")
    fails = step2(say)
    new2 = say.lines[2:]                      # after the header and the blank line
    assert new2[0].startswith("## Step 2."), new2[0]
    old = git_show(STEP2_REF, "results/14b_check_headline_auto.md").splitlines()
    i2 = next(i for i, x in enumerate(old) if x.startswith("## Step 2."))
    i3 = next(i for i, x in enumerate(old) if x.startswith("## Step 3."))
    assert old[i3 - 1] == ""
    out = old[:i2] + new2 + old[i3 - 1:]
    js = [i for i, x in enumerate(out) if x.startswith("Summary: ")]
    assert len(js) == 1
    out[js[0]], n = re.subn(r"step 2 failing rules \d+", f"step 2 failing rules {len(fails)}", out[js[0]])
    assert n == 1
    assert out[0].startswith("# tool:")
    out[0] = (L.header(SCRIPT) + f"; MIXED FILE: the '## Step 2' section and the 'step 2 failing rules' count in the "
              f"Summary line are from a re-run of step 2 alone on 4 Dec 2026 (--step2-only, after the rule-2 fix); "
              f"every other line is kept unchanged from this file at commit {STEP2_REF} (full run of 3 Dec 2026)")
    OUT.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"Wrote {OUT.relative_to(ROOT)} (step 2 replaced; other lines from {STEP2_REF})")


def main():
    if "--step2-only" in sys.argv[1:]:
        step2_only()
        return
    say = L.Out(SCRIPT)
    say("Run 1, stage 2b: checking-results skill on the headline (late x prepared, main sample B). Steps 1-5 by this "
        "script; steps 6-8 in results/14b_check_headline.md.")
    say()
    b1 = step1(say)
    fails = step2(say)
    b, ok3, rows, res = step3(say)
    d = step4(say, rows, b)
    hits = step5(say)
    say()
    say(f"Summary: step 1 differences {b1}; step 2 failing rules {len(fails)}; step 3 equal within 5e-6: {ok3}; "
        f"step 4 draws used {len(d)}; step 5 files with post-cutoff-only sequences {len(hits)}.")
    say.write(OUT)


if __name__ == "__main__":
    main()
