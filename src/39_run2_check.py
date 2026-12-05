"""Run 2, check of stages 0-7 (checking-results skill). Shares no code with src/30-38: it imports none of them and
re-implements every step it checks (sample, marker counts, Poisson by IRLS with explicit dummies, OLS by lstsq).

Reference values are read from the run-2 results files at commit REF_COMMIT (AGENTS.md rule 22), the commit of
stage 7, which this script cannot have changed.
Output: results/39_run2_check.md
Prints counts, booleans and estimates only. It never prints speech text, names or which name token matched
(rules 8, 10, 24).
"""

import io
import re
import subprocess
import unicodedata
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
REF_COMMIT = "092dd12"
SEED = 20595
TOOL = ("tool: Claude Code on the web (CLI 2.1.337); model: claude-opus-5-5 (configured and last served, per "
        "get_session; effort high)")
lines = [f"<!-- {TOOL}; script: src/39_run2_check.py; run 2 (blind to run 1) -->", ""]


def say(*s):
    for x in s:
        print(x)
        lines.append(x)


def ref_file(path):
    return subprocess.run(["git", "show", f"{REF_COMMIT}:{path}"], cwd=ROOT, capture_output=True, text=True,
                          check=True).stdout


def markers_from_plan():
    txt = (ROOT / "plan.md").read_text(encoding="utf-8")
    block = txt[txt.index("### Frozen marker list"):txt.index("## Test")]
    return [m.group(1) for m in re.finditer(r"^\| \d+ \| \d+ \| (\w+) \|$", block, re.M)]


def irls_poisson(y, X, off, groups):
    """Plain IRLS with one dummy per group; returns beta of X, CRV1 G/(G-1) covariance of X."""
    levels, g = np.unique(groups, return_inverse=True)
    D = np.zeros((len(y), len(levels)))
    D[np.arange(len(y)), g] = 1
    Z = np.hstack([X, D])
    beta = np.zeros(Z.shape[1])
    beta[X.shape[1]:] = np.log(np.bincount(g, y) / np.bincount(g, np.exp(off)))
    for _ in range(100):
        mu = np.exp(Z @ beta + off)
        zt = Z @ beta + (y - mu) / mu
        W = mu
        new = np.linalg.solve((Z * W[:, None]).T @ Z, (Z * W[:, None]).T @ zt)
        if np.max(np.abs(new - beta)) < 1e-11:
            beta = new
            break
        beta = new
    mu = np.exp(Z @ beta + off)
    bread = np.linalg.pinv((Z * mu[:, None]).T @ Z)
    sc = pd.DataFrame(Z * (y - mu)[:, None]).groupby(g).sum().to_numpy()
    G = len(levels)
    V = G / (G - 1) * bread @ sc.T @ sc @ bread
    k = X.shape[1]
    return beta[:k], V[:k, :k]


def lstsq_fe(y, X, groups):
    levels, g = np.unique(groups, return_inverse=True)
    D = np.zeros((len(y), len(levels)))
    D[np.arange(len(y)), g] = 1
    Z = np.hstack([X, D])
    beta, *_ = np.linalg.lstsq(Z, y, rcond=None)
    u = y - Z @ beta
    bread = np.linalg.pinv(Z.T @ Z)
    sc = pd.DataFrame(Z * u[:, None]).groupby(g).sum().to_numpy()
    G = len(levels)
    V = G / (G - 1) * bread @ sc.T @ sc @ bread
    k = X.shape[1]
    return beta[:k], V[:k, :k]


def main():
    say("# Run 2: check of stages 0-7", "",
        f"Independent script; reference values from the run-2 results files at commit {REF_COMMIT} (rule 22). "
        "Each line says whether the check was run (code executed here) or traced (code read).", "")

    # ---------------------------------------------------------------- 1. data/README rules
    s = pd.read_csv(ROOT / "data/derived/speeches.csv", dtype=str, keep_default_na=False)
    sit = pd.read_csv(ROOT / "data/derived/sittings.csv", dtype=str, keep_default_na=False)
    look = pd.read_csv(ROOT / "data/derived/speaker_lookup.csv", dtype=str, keep_default_na=False)
    lc = pd.read_csv(ROOT / "data/derived/label_classes.csv", dtype=str, keep_default_na=False)
    say("## 1. data/README.md rules on speeches.csv (run)", "", "| rule | result | violating rows |", "|---|---|---|")

    def rule(n, ok_count, what):
        say(f"| {n} | {'pass' if ok_count == 0 else 'FAIL'} | {ok_count} ({what}) |")

    rule(1, int(s.speech_id.duplicated().sum()), "duplicated speech_id")
    rule(2, int(((s.speaker_id == "") | (s.sitting_id == "")).sum()), "empty speaker_id or sitting_id")
    rule(3, int((~s.sitting_id.isin(sit.sitting_id)).sum()), "sitting_id not in sittings.csv")
    leg_ok = ((s.legislature == "18") & (s.sitting_date >= "2018-03-23") & (s.sitting_date <= "2022-10-12")) | \
             ((s.legislature == "19") & (s.sitting_date >= "2022-10-13"))
    lp = s.merge(sit[["sitting_id", "sitting_date_list"]], on="sitting_id", how="left")
    rule(4, int((~leg_ok).sum() + (lp.sitting_date != lp.sitting_date_list).sum()),
         "date outside its legislature or differs from the list page")
    exp_per = np.select([s.sitting_date <= "2022-11-29", s.sitting_date <= "2024-12-31", s.sitting_date <= "2026-09-30"],
                        ["pre", "ramp", "late"], "none")
    rule(5, int((exp_per != s.period).sum()), "period does not match the date")
    rule(6, int((s.n_tokens.astype(int) < 150).sum()), "n_tokens < 150")
    rule(7, int((s.role != "deputy").sum()), "role not deputy")
    rule(8, int((s.groupby("speaker_id").half.nunique() > 1).sum()), "speakers with more than one half")
    rule(9, int((~s.speech_type.isin(["prepared", "spontaneous", "procedural", "other.unclear"])).sum()), "bad label")
    rule(10, int((s.marker_rate != "").sum()), "marker_rate not empty (src/07 leaves it empty; run 2 computes "
                                               "markers in data/derived/run2_analysis.csv)")
    sampled = sit[sit.sampled == "True"]
    no_sp = sampled[~sampled.sitting_id.isin(s.sitting_id)]
    rc = ref_file("results/03_sittings_without_speeches.csv")
    listed = sum(1 for sid in no_sp.sitting_id if sid in rc)
    rule(11, len(no_sp) - listed, f"sampled sittings with no speech: {len(no_sp)}, of which listed with a reason in "
                                  f"results/03_sittings_without_speeches.csv: {listed}")
    stop = {"di", "de", "del", "della", "dei", "degli", "delle", "da", "la", "lo", "le", "li", "e", "d", "dal", "dalla"}
    strip = lambda x: "".join(ch for ch in unicodedata.normalize("NFD", x) if unicodedata.category(ch) != "Mn").lower()
    toks = {strip(t) for n in look.name for t in re.findall(r"\w+", n) if len(t) >= 2} - stop
    other_cols = [c for c in s.columns if c not in ("text", "stage_directions", "phase")]
    hits = 0
    for col in other_cols:
        for v in s[col].unique():
            if any(strip(t) in toks for t in re.findall(r"[^\W\d_]{2,}", v)):
                hits += int((s[col] == v).sum())
    say(f"| 12 | {'pass' if hits == 0 else 'see note'} | {hits} (cells in columns other than text, "
        "stage_directions, phase containing a token equal to a token of a speaker's name; the token is not "
        "reported, rule 24) |")
    rule(13, int((~s.paren_type.isin(["group", "role", "government", "other.unclear"])).sum()
                 + len(set(s.paren_label[s.paren_label != ""]) - set(lc.label))
                 + len(set(s.role_label[s.role_label != ""]) - set(lc.label))),
         "bad paren_type or label not classified in label_classes.csv")
    rule(14, int((look.groupby("speaker_id").speaker_key.nunique() != 1).sum()
                 + (look.groupby("speaker_key").speaker_id.nunique() != 1).sum()), "non one-to-one ids")
    rule(15, int((~look.speaker_key.str.fullmatch(r"\d+")).sum()), "non-numeric speaker_key")
    say("")

    # ---------------------------------------------------------------- 2. recount sample and markers
    words = set(markers_from_plan())
    say("## 2. Sample B and marker counts, recomputed (run)", "", f"- FROZEN words found in plan.md: {len(words)}")
    t = s[s.half == "test"].copy()
    first18 = t[(t.legislature == "18") & (t.period == "pre")].groupby("speaker_id").size()
    lateN = t[t.period == "late"].groupby("speaker_id").size()
    B = set(first18.index) & set(lateN.index)
    m = t[t.speaker_id.isin(B) & t.speech_type.isin(["prepared", "spontaneous"])].copy()
    m["mk"] = [sum(1 for w in re.findall(r"\w+", unicodedata.normalize("NFC", x).lower()) if w in words)
               for x in m.text]
    m = m.drop(columns=["text", "stage_directions"])
    a = pd.read_csv(ROOT / "data/derived/run2_analysis.csv", dtype={"speech_id": str})
    ab = a[a.in_B & a.speech_type.isin(["prepared", "spontaneous"])]
    say(f"- Sample B: {len(B)} deputies, {len(m)} prepared/spontaneous speeches; analysis file: "
        f"{ab.speaker_id.nunique()} deputies, {len(ab)} speeches; same speech_ids: {set(m.speech_id) == set(ab.speech_id)}")
    mm = m.merge(ab[["speech_id", "markers"]], on="speech_id")
    say(f"- Marker counts equal to the analysis file: {int((mm.mk == mm.markers).sum())} of {len(mm)}; total markers "
        f"{int(m.mk.sum())}")
    ref31 = ref_file("results/31_run2_data.md")
    say(f"- results/31 at {REF_COMMIT} reports the model sample as 1687 speeches, 57 deputies: "
        f"{'1687 speeches (57 deputies)' in ref31}; recomputed: {len(m)} speeches ({m.speaker_id.nunique()} deputies)", "")

    # ---------------------------------------------------------------- 3. refits
    m["n"] = m.n_tokens.astype(float)
    y = m.mk.to_numpy(float)
    off = np.log(m.n.to_numpy())
    late = (m.period == "late").to_numpy(float)
    ramp = (m.period == "ramp").to_numpy(float)
    prep = (m.speech_type == "prepared").to_numpy(float)
    opp = (m.side == "opposition").to_numpy(float)
    unk = (m.side == "unknown").to_numpy(float)
    gid = m.speaker_id.to_numpy()
    Xd = np.column_stack([ramp, late, opp, unk])
    Xm = np.column_stack([late, ramp, prep, late * prep, ramp * prep, opp, unk])
    bd, Vd = irls_poisson(y, Xd, off, gid)
    bm, Vm = irls_poisson(y, Xm, off, gid)
    r33 = pd.read_csv(io.StringIO(ref_file("results/33_run2_main_test.csv")), comment="#")
    r33 = r33[r33.model.str.startswith("Main")].set_index("term")
    r32 = ref_file("results/32_run2_descriptive.md")
    m32 = re.search(r"^\| late \| ([+-]\d\.\d+) \| (\d\.\d+) \|", r32, re.M)
    rate = 1000 * y / m.n.to_numpy()
    ba, Va = lstsq_fe(rate, Xm, gid)
    r37 = ref_file("results/37_run2_additive.md")
    m37 = re.search(r"^\| late_x_prep \| ([+-]\d\.\d+) \| (\d\.\d+) \|", r37, re.M)
    say("## 3. Headline numbers refitted (run; IRLS with explicit dummies, lstsq for OLS)", "",
        "| number | check value | results file value | abs. difference |", "|---|---|---|---|")
    rows = [("descriptive, late (log)", bd[1], float(m32.group(1)), "results/32"),
            ("descriptive, SE of late", np.sqrt(Vd[1, 1]), float(m32.group(2)), "results/32"),
            ("main, late x prepared (log)", bm[3], r33.at["late_x_prep", "coef_log"], "results/33"),
            ("main, SE of late x prepared", np.sqrt(Vm[3, 3]), r33.at["late_x_prep", "se_log"], "results/33"),
            ("additive, late x prepared", ba[3], float(m37.group(1)), "results/37"),
            ("additive, SE of late x prepared", np.sqrt(Va[3, 3]), float(m37.group(2)), "results/37")]
    for name, v, r, f in rows:
        say(f"| {name} ({f}) | {v:.6f} | {r:.6f} | {abs(v - r):.1e} |")
    say("", "Results files print 4 decimals (3 for the additive model), so differences up to 5e-5 (5e-4) are "
        "rounding.", "")
    say(f"- exp(b) − 1 of late x prepared: {100 * (np.exp(bm[3]) - 1):+.2f}%, 95% CI "
        f"{100 * (np.exp(bm[3] - 1.959964 * np.sqrt(Vm[3, 3])) - 1):+.2f}% to "
        f"{100 * (np.exp(bm[3] + 1.959964 * np.sqrt(Vm[3, 3])) - 1):+.2f}%.", "")

    # ---------------------------------------------------------------- 4. period shuffle
    rng = np.random.default_rng(SEED)
    per = m.period.to_numpy()
    idx_by_dep = [np.flatnonzero(gid == k) for k in np.unique(gid)]
    sl, sm = [], []
    for _ in range(500):
        p = per.copy()
        for ix in idx_by_dep:
            p[ix] = per[rng.permutation(ix)]
        L = (p == "late").astype(float)
        Rr = (p == "ramp").astype(float)
        b1, _ = irls_poisson(y, np.column_stack([Rr, L, opp, unk]), off, gid)
        b2, _ = irls_poisson(y, np.column_stack([L, Rr, prep, L * prep, Rr * prep, opp, unk]), off, gid)
        sl.append(b1[1])
        sm.append(b2[3])
    sl, sm = np.array(sl), np.array(sm)
    say("## 4. Period labels shuffled within deputy (run; 500 draws, seed 20595)", "",
        f"- Descriptive late: observed {bd[1]:+.4f}; shuffled mean {sl.mean():+.4f}, SD {sl.std(ddof=1):.4f}; "
        f"share of shuffled values >= observed: {np.mean(sl >= bd[1]):.3f}.",
        f"- Main late x prepared: observed {bm[3]:+.4f}; shuffled mean {sm.mean():+.4f}, SD {sm.std(ddof=1):.4f}; "
        f"share of shuffled |values| >= |observed|: {np.mean(np.abs(sm) >= abs(bm[3])):.3f}.",
        "- Reading: with periods shuffled the descriptive rise disappears (shuffled mean near 0) and the observed "
        "rise lies in the far tail; the observed late x prepared lies inside the shuffled distribution.", "")

    # ---------------------------------------------------------------- 5. post-cutoff text in outputs
    post = s[s.sitting_date > "2022-11-29"].text
    probes = set()
    for x in post:
        x = re.sub(r"\s+", " ", x)
        for i in range(0, max(len(x) - 60, 1), 400):
            probes.add(x[i:i + 60])
    files = sorted(p for p in (ROOT / "results").glob("3[0-9]_run2_*") if p.suffix in (".md", ".csv", ".txt"))
    found = 0
    for f in files:
        body = re.sub(r"\s+", " ", f.read_text(encoding="utf-8", errors="ignore"))
        found += sum(1 for pr in probes if pr in body)
    say("## 5. No post-29 Nov 2022 speech text in run-2 outputs (run, and traced)", "",
        f"- Run: {len(probes)} 60-character pieces of the {len(post)} post-cutoff speeches searched in "
        f"{len(files)} run-2 results files: {found} found.",
        "- Traced: src/30-38 read the text column only in src/31 (marker counting) and write no text; "
        "data/derived/run2_analysis.csv has no text column. src/39 (this script) reads text only to count markers "
        "and build the probes, and prints neither.",
        "- Test half before FROZEN: run 2 started after the list was FROZEN (plan.md, 3 Dec 2026).", "")
    say("## 6-7. Choices not in plan.md and sources of every number", "",
        "Listed in results/39_run2_summary.md (traced from src/30-38).")
    Path(ROOT / "results/39_run2_check.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("Wrote results/39_run2_check.md")


if __name__ == "__main__":
    main()
