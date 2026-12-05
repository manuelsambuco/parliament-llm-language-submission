"""Checks of src/16_marker_candidates_v2.py (checking-results skill). Shares no code with src/16 or src/16 v2.

A. Observed excess_avg of every tested word recomputed with pandas (rate = occurrences / tokens per type x year,
   late mean minus pre mean, mean of the two types); the tested set rebuilt from the plan.md rules.
B. Exceedance counts recomputed exactly, through a dense numpy path, for 400 words: the 201 BH passes and a
   fixed draw of the others (seed 20595). Same permutation protocol as specified in plan.md (100,000 draws,
   numpy default_rng(20595), year labels shuffled within type, speeches in speech_id order, prepared first).
C. Benjamini-Hochberg (q = 0.05) recomputed from the p column; review-file order rebuilt from it (all BH words, third
   amendment); second-person rule rows checked against the hand marks.
Usage: python -I src/16_check_marker_candidates_v2.py <repo root>. Prints pass/fail and counts only.
"""
import csv, re, sys, time, unicodedata
import numpy as np, pandas as pd

print("# tool: Claude Code on the web (CLI 2.1.334); model: claude-opus-5-5 (configured and last served, per "
      "get_session; effort high); script: src/16_check_marker_candidates_v2.py")
R = sys.argv[1]
CLOSED = set(re.search(r'CLOSED_CLASS = set\("""(.*?)"""', open(f"{R}/src/16_marker_candidates_v2.py",
                       encoding="utf-8").read(), re.S).group(1).split())
plan = open(f"{R}/plan.md", encoding="utf-8").read()
sec = plan[plan.index("Closed-class words are excluded before ranking"):plan.index("Homographs (stato")]
sec = sec[sec.index("`): ") + 4:]
plan_closed = set()
for item in sec.split(";"):
    words = item.split(": ", 1)[1].replace("and the elided", ",")
    plan_closed |= {w.strip(" .") for w in words.split(",") if w.strip(" .")}
print("closed-class list in the script equals the list in plan.md:", CLOSED == plan_closed,
      f"({len(CLOSED)} / {len(plan_closed)})")

df = pd.read_csv(f"{R}/data/derived/speeches.csv", dtype=str, keep_default_na=False)
df = df[(df.half == "derivation") & df.speech_type.isin(["prepared", "spontaneous"]) & df.period.isin(["pre", "late"])]
df = df.sort_values("speech_id").reset_index(drop=True)
df["year"] = df.sitting_date.str[:4].astype(int)
df["norm"] = df.text.map(lambda s: unicodedata.normalize("NFC", s))
df["toks"] = df.norm.map(lambda s: [t.lower() for t in re.findall(r"\w+", s)])
df["ntok"] = df.toks.map(len)
cap, mid = {}, {}
for s in df.norm:
    for seg in re.split(r"[.!?…\n\r]", s):
        for t in re.findall(r"\w+", seg)[1:]:
            w = t.lower(); mid[w] = mid.get(w, 0) + 1; cap[w] = cap.get(w, 0) + t[0].isupper()
long = df[["speech_id", "speech_type", "year", "period"]].join(df.toks.explode().rename("w"))
long = long[~long.w.str.contains(r"\d") & ~long.w.isin(CLOSED)]
long = long[[not (mid.get(w, 0) and cap[w] / mid[w] >= 0.9) for w in long.w]]
late = df[df.period == "late"]
pres = long[long.period == "late"].drop_duplicates(["speech_id", "w"]).groupby(["w", "speech_type"]).size().unstack(fill_value=0)
share = (pres.prepared / (late.speech_type == "prepared").sum() + pres.spontaneous / (late.speech_type == "spontaneous").sum()) / 2
tested_pd = sorted(share[share >= 0.01].index)
occ = long[long.w.isin(set(tested_pd))].groupby(["w", "speech_type", "year"]).size()
tok = df.groupby(["speech_type", "year"]).ntok.sum()
rate = (occ / tok.reindex(occ.index.droplevel(0)).values).unstack(["speech_type", "year"], fill_value=0)
ex = 0
for t in ["prepared", "spontaneous"]:
    r = rate[t].reindex(columns=[2019, 2020, 2021, 2022, 2025, 2026], fill_value=0)
    ex = ex + (r[[2025, 2026]].mean(axis=1) - r[[2019, 2020, 2021, 2022]].mean(axis=1)) / 2
v2 = pd.read_csv(f"{R}/data/derived/marker_v2_tested.csv", keep_default_na=False).set_index("word")
print("A. tested set equal:", sorted(v2.index) == tested_pd, f"({len(tested_pd)} words)")
d = np.abs(ex.reindex(v2.index).values - v2.excess_avg.values).max()
print(f"A. observed excess_avg, max abs diff over all tested words: {d:.2e} -> {'PASS' if d < 1e-12 else 'FAIL'}")

# B. exact exceedances, dense path, 400 words
words = list(v2.index)
passers = [w for w in words if v2.bh_pass[w] in (True, "True")]
others = sorted(set(words) - set(passers))
pick = passers + list(np.random.default_rng(20595).choice(others, 400 - len(passers), replace=False))
col = {w: j for j, w in enumerate(pick)}
Xd = np.zeros((len(df), len(pick)))
for i, ts in enumerate(df.toks):
    for w in ts:
        j = col.get(w)
        if j is not None:
            Xd[i, j] += 1
Tv = df.ntok.values.astype(float)
ti = (df.speech_type == "spontaneous").values.astype(int)
yrs = [2019, 2020, 2021, 2022, 2025, 2026]
yo = np.array([yrs.index(y) for y in df.year])
def stat(yi):
    g = ti * 6 + yi
    oh = np.zeros((12, len(df))); oh[g, np.arange(len(df))] = 1
    rr = (oh @ Xd) / (oh @ Tv)[:, None]
    e = [rr[k * 6 + 4:k * 6 + 6].mean(0) - rr[k * 6:k * 6 + 4].mean(0) for k in (0, 1)]
    return (e[0] + e[1]) / 2
obs = stat(yo)
rng = np.random.default_rng(20595)
ix = [np.where(ti == k)[0] for k in (0, 1)]
cnt = np.zeros(len(pick), dtype=np.int64)
t0 = time.time()
for _ in range(100_000):
    y = yo.copy()
    for a in ix:
        y[a] = rng.permutation(yo[a])
    cnt += stat(y) >= obs - 1e-12
same = (cnt == v2.exceedances.reindex(pick).values)
print(f"B. exceedances equal for {int(same.sum())} of {len(pick)} words ({len(passers)} BH passes + "
      f"{len(pick) - len(passers)} others) in {time.time() - t0:.0f} s -> {'PASS' if same.all() else 'FAIL'}")

# C. BH and review order
p = v2.p.values.astype(float); m = len(p)
srt = np.sort(p); k = max([i + 1 for i in range(m) if srt[i] <= 0.05 * (i + 1) / m], default=0)
bh = set(v2.index[p <= srt[k - 1]]) if k else set()
print("C. BH set recomputed equal:", bh == set(passers), f"({len(bh)} words)")
rev = pd.read_csv(f"{R}/labels/marker_review.csv", sep=";", encoding="utf-8-sig", dtype=str, keep_default_na=False)
order = sorted(bh, key=lambda w: (-v2.excess_avg[w], w))
print("C. review file holds every BH word, in order (no masked rows expected):", list(rev.word) == order,
      f"({len(rev)} rows)")
mk = pd.read_csv(f"{R}/labels/second_person_marks_v2.csv", dtype=str)
yes = set(mk.word[mk.second_person == "yes"])
flag = set(w for w in rev.word if re.search(r"(aste|este|iste|ate|ete|ite)$", w))
print("C. every flagged word has a hand mark, and only flagged words:", set(mk.word) == flag, f"({len(flag)} flagged)")
ex = rev[rev.reason.str.startswith("excluded by rule: second-person")]
print("C. rows excluded by rule = words marked yes, all with keep = no:", set(ex.word) == yes and (ex.keep == "no").all(),
      f"({len(ex)} rows)")
print("C. no other row has keep or reason filled:", (rev[~rev.word.isin(yes)][["keep", "reason"]] == "").all().all())
