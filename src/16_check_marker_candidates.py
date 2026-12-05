"""Checks of src/16_marker_candidates.py (checking-results skill, steps 3 and 4). Shares no code with src/16.

Part A: independent recomputation (pandas / numpy) of all scored words; compares the whole top 150 (set, order,
masked rows, values). Part B: year labels shuffled within speech type, seed 20595, 500 draws; the max and the 150th
excess_avg under the shuffles. Usage: python src/16_check_marker_candidates.py <repo root>
Prints pass/fail, counts and quantiles only: no words, no per-type value of any word, no text.
"""
print("# tool: Claude Code on the web (CLI 2.1.334); model: claude-opus-5-5 (configured and last served, per "
      "get_session; effort high); script: src/16_check_marker_candidates.py")
print("## Part A: independent recomputation")
import re, sys, unicodedata, collections
import numpy as np, pandas as pd
R = sys.argv[1]
df = pd.read_csv(f"{R}/data/derived/speeches.csv", dtype=str, keep_default_na=False)
df = df[(df.half == "derivation") & df.speech_type.isin(["prepared", "spontaneous"]) & df.period.isin(["pre", "late"])].copy()
assert (df.half == "derivation").all()
df["year"] = df.sitting_date.str[:4].astype(int)
df["norm"] = df.text.map(lambda s: unicodedata.normalize("NFC", s))
df["toks"] = df.norm.map(lambda s: [t.lower() for t in re.findall(r"\w+", s)])
# capitalisation by sentence segments
cap = collections.Counter(); mid = collections.Counter()
for s in df.norm:
    for seg in re.split(r"[.!?…\n\r]", s):
        ts = re.findall(r"\w+", seg)
        for t in ts[1:]:
            mid[t.lower()] += 1; cap[t.lower()] += t[0].isupper()
# first token of the text after a leading segment w/o tokens: handled since each segment's first token is not mid
ex = df[["speech_id", "speech_type", "year", "period", "speaker_id"]].copy()
ex["w"] = df.toks.map(lambda t: sorted(set(t)))
ex = ex.explode("w").dropna(subset=["w"])
ex = ex[~ex.w.str.contains(r"\d")]
den = df.groupby(["speech_type", "year"]).size()
cnt = ex.groupby(["w", "speech_type", "year"]).size().unstack(["speech_type", "year"], fill_value=0)
out = {}
for t in ["prepared", "spontaneous"]:
    sh = cnt[t].reindex(columns=[2019, 2020, 2021, 2022, 2025, 2026], fill_value=0) / den[t].reindex([2019, 2020, 2021, 2022, 2025, 2026]).values
    X = np.array([2019, 2020, 2021, 2022.0])
    b, a = np.polyfit(X, sh[[2019, 2020, 2021, 2022]].T.values, 1)
    proj = np.clip(np.vstack([a + b * 2025, a + b * 2026]).T, 0, 1)
    obs = sh[[2025, 2026]].values
    out[f"e_{t}"] = pd.Series((obs - proj).mean(axis=1), index=sh.index)
    late = df[(df.period == "late") & (df.speech_type == t)]
    out[f"sl_{t}"] = cnt[t].reindex(columns=[2025, 2026], fill_value=0).sum(axis=1) / len(late)
r = pd.DataFrame(out)
r["avg"] = (r.e_prepared + r.e_spontaneous) / 2
r["slm"] = (r.sl_prepared + r.sl_spontaneous) / 2
r["capsh"] = [cap[w] / mid[w] if mid[w] else np.nan for w in r.index]
r = r[~(r.capsh >= 0.9)]
r = r[r.slm >= 0.01]
r = r.reset_index().rename(columns={"index": "w"}).sort_values(["avg", "w"], ascending=[False, True])
top = r.head(150).reset_index(drop=True)
# names
lk = pd.read_csv(f"{R}/data/derived/speaker_lookup.csv", dtype=str, keep_default_na=False)
nt = lambda s: "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c)).upper()
stop = {"DELL","DELLA","DELLE","DELLO","DEGLI","DALL","DALLA","DALLE","DAGLI","NELL","NELLA","NELLE","NEGLI","SULL","SULLA","SULLE","SUGLI","ALLA","ALLE","AGLI","COME","PER","CON","DI","DE","DEL","DA","LA","LO","LE","LI"}
names = {nt(t) for n in lk.name for t in re.findall(r"\w+", n) if len(t) >= 2 and nt(t) not in stop}
top["masked"] = [nt(w) in names and not (c <= 0.1) for w, c in zip(top.w, top.capsh)]
rev = pd.read_csv(f"{R}/labels/marker_review.csv", sep=";", encoding="utf-8-sig", dtype=str, keep_default_na=False)
bt = pd.read_csv(f"{R}/data/derived/marker_candidates_by_type.csv", dtype=str, keep_default_na=False)
exp_words = ["[masked: name]" if m else w for w, m in zip(top.w, top.masked)]
print("same 150 words in the same order:", list(rev.word) == exp_words)
print("same set:", set(rev.word) == set(exp_words))
print("masked rows equal:", int(top.masked.sum()), (rev.word == "[masked: name]").sum())
vis = ~top.masked
b2 = bt[bt.word != "[masked: name]"].reset_index(drop=True); t2 = top[vis].reset_index(drop=True)
for col, mine in [("excess_avg_pp", "avg"), ("excess_prepared_pp", "e_prepared"), ("excess_spontaneous_pp", "e_spontaneous"),
                  ("share_late_prepared_pct", "sl_prepared"), ("share_late_spontaneous_pct", "sl_spontaneous")]:
    d = np.abs(b2[col].astype(float).values - 100 * t2[mine].values).max()
    print(f"{col}: max abs diff {d:.2e} -> {'PASS' if d < 1e-9 else 'FAIL'}")
rv = rev[rev.word != "[masked: name]"].reset_index(drop=True)
print("excess_avg_pp rounded equal:", all(rv.excess_avg_pp == [f"{100*x:.2f}".replace(".", ",") for x in t2.avg]))
print("share_late_mean_pct rounded equal:", all(rv.share_late_mean_pct == [f"{100*x:.2f}".replace(".", ",") for x in t2.slm]))
# speakers and top-speaker share
late = df[df.period == "late"]
sp_ok = tsp_ok = True
for i, w in enumerate(t2.w):
    occ = late.toks.map(lambda t: t.count(w))
    spk = late.speaker_id[occ > 0].nunique()
    tsp = occ.groupby(late.speaker_id).sum().max() / occ.sum()
    sp_ok &= int(rv.speakers_late_total[i]) == spk
    tsp_ok &= rv.top_speaker_share_pct[i] == f"{100*tsp:.1f}".replace(".", ",")
print("speakers_late_total equal:", sp_ok, "| top_speaker_share_pct equal:", tsp_ok)
print("scored words:", len(cnt), "| passed presence:", len(r))

print("## Part B: year labels shuffled within type (seed 20595, 500 draws)")
import re, sys, unicodedata, collections
import numpy as np, pandas as pd
from scipy import sparse
R = sys.argv[1]
df = pd.read_csv(f"{R}/data/derived/speeches.csv", dtype=str, keep_default_na=False)
df = df[(df.half == "derivation") & df.speech_type.isin(["prepared", "spontaneous"]) & df.period.isin(["pre", "late"])].reset_index(drop=True)
df["year"] = df.sitting_date.str[:4].astype(int)
cap = collections.Counter(); mid = collections.Counter(); vocab = {}; rows = []; cols = []
for i, s in enumerate(df.text):
    s = unicodedata.normalize("NFC", s)
    for seg in re.split(r"[.!?…\n\r]", s):
        ts = re.findall(r"\w+", seg)
        for t in ts[1:]:
            mid[t.lower()] += 1; cap[t.lower()] += t[0].isupper()
    for w in set(t.lower() for t in re.findall(r"\w+", s)):
        if not re.search(r"\d", w):
            rows.append(i); cols.append(vocab.setdefault(w, len(vocab)))
X = sparse.csr_matrix((np.ones(len(rows)), (rows, cols)), shape=(len(df), len(vocab)))
words = np.array(sorted(vocab, key=vocab.get))
proper = np.array([mid[w] > 0 and cap[w] / mid[w] >= 0.9 for w in words])
YEARS = [2019, 2020, 2021, 2022, 2025, 2026]
def stats(year):
    e = {}; sl = {}
    for t in ["prepared", "spontaneous"]:
        m = (df.speech_type == t).values
        sh = []
        for y in YEARS:
            sel = m & (year == y)
            sh.append(np.asarray(X[sel].sum(axis=0)).ravel() / sel.sum())
        sh = np.array(sh)
        b, a = np.polyfit(np.array(YEARS[:4], float), sh[:4], 1)
        proj = np.clip(np.vstack([a + b * 2025, a + b * 2026]), 0, 1)
        e[t] = (sh[4:] - proj).mean(axis=0)
        late = m & np.isin(year, [2025, 2026])
        sl[t] = np.asarray(X[late].sum(axis=0)).ravel() / late.sum()
    avg = (e["prepared"] + e["spontaneous"]) / 2
    ok = (~proper) & ((sl["prepared"] + sl["spontaneous"]) / 2 >= 0.01)
    v = np.sort(avg[ok])[::-1]
    return v[0], v[149]
real = stats(df.year.values)
rng = np.random.default_rng(20595)
draws = []
for _ in range(500):
    yr = df.year.values.copy()
    for t in ["prepared", "spontaneous"]:
        m = np.where(df.speech_type == t)[0]
        yr[m] = rng.permutation(yr[m])
    draws.append(stats(yr))
d = np.array(draws)
print(f"real: max excess_avg {100*real[0]:.2f} pp, 150th {100*real[1]:.2f} pp")
for k, name in [(0, "max"), (1, "150th")]:
    q = np.quantile(d[:, k], [0.5, 0.95, 0.99]) * 100
    print(f"shuffled {name}: median {q[0]:.2f}, p95 {q[1]:.2f}, p99 {q[2]:.2f}, max {100*d[:, k].max():.2f}; "
          f"draws >= real: {(d[:, k] >= real[k]).sum()} of 500")
