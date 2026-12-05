"""Run 2 (4 Dec 2026): shared code for src/31-38. Written from scratch; run 1 code was not opened.

Contents
- header(): the rule-15 line at the top of every results file.
- frozen_markers(): the 50 FROZEN words, read from plan.md.
- count_markers(): tokens (regex \\w+ on NFC, lower-cased text) and marker occurrences.
- halfyear(): event-study bin (plan.md Test: 30 Nov - 31 Dec 2022 joins 2023H1).
- codebook_row(): the codebook.md version 1 row that labels a speech, re-implemented from codebook.md (Step 1 from
  speech_type, because the rank within a question item is decided before the 150-token filter).
- load_analysis(), model_sample(): the analysis file and the filters of the model sample, each printed with counts.
- poisson_fe(): Poisson with deputy fixed effects and offset log(n_tokens), by Newton on the profile
  likelihood (fixed effects concentrated out); cluster-robust variance by deputy, CRV1 with G/(G-1).
- poisson_fe_statsmodels(): the same model with statsmodels GLM and explicit deputy dummies (used as a check).
- ols_fe(): linear model with deputy fixed effects (within transformation), CRV1 G/(G-1) by deputy.

No script prints speech text, names, headings or individual speaker_ids (AGENTS.md rules 8, 10, 18, 19, 24).
"""

import re
import unicodedata
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DERIVED = ROOT / "data" / "derived"
RESULTS = ROOT / "results"
LABELS = ROOT / "labels"
SEED = 20595
Z95 = 1.959963984540054
Z90 = 1.6448536269514722
THRESHOLD = 0.08  # plan.md: exp(beta) - 1 of late x prepared >= 0.08
TOOL = ("tool: Claude Code on the web (CLI 2.1.337); model: claude-opus-5-5 "
        "(configured and last served, per get_session; effort high)")
ANALYSIS_FILE = DERIVED / "run2_analysis.csv"
QUESTIONS = "questions (interpellanze / interrogazioni)"
XVIII_END = "2022-10-12"  # XVIII legislature: until 12 Oct 2022 (plan.md, Key dates)
CUTOFF = "2022-11-29"

# codebook.md version 1, Step 2 table (order matters; first match decides)
STEP2 = [
    ("2.0", ("annunzio",), "procedural"),
    ("2.1", ("dichiarazioni di voto",), "prepared"),
    ("2.2", ("linee generali",), "prepared"),
    ("2.3", ("pregiudizial",), "prepared"),
    ("2.4", ("comunicazioni del governo", "informativa"), "prepared"),
    ("2.5", ("replic",), "spontaneous"),
    ("2.6", ("articol", "emendament"), "spontaneous"),
    ("2.7", ("ordini del giorno",), "spontaneous"),
    ("2.8", ("fatto personale",), "spontaneous"),
    ("2.9", ("votazion", "scrutini", "coordinamento formale", "ordine dei lavori", "richiamo al regolamento",
             "processo verbale", "fiducia"), "procedural"),
    ("2.10", ("fine seduta",), "prepared"),
    ("2.11", ("commemora", "lutto"), "prepared"),
    ("2.12", ("discussione",), "prepared"),
]
# codebook.md version 1, Step 3 table
STEP3 = {
    "order of business, points of order, minutes": "procedural",
    "announcements and house business": "procedural",
    "opening (before the first agenda item)": "procedural",
    "government communications": "prepared",
    "end-of-sitting interventions": "prepared",
    "commemoration": "prepared",
}
# Mappings marked "(to verify)" in the codebook tables (Manuel, 4 Dec 2026: the tables' marks)
TO_VERIFY = {"2.4", "2.10", "2.11", "s3:end-of-sitting interventions", "s3:commemoration"}


def header(script, md=False):
    line = f"{TOOL}; script: {script}; run 2 (blind to run 1)"
    return f"<!-- {line} -->" if md else f"# {line}"


def frozen_markers():
    """The 50 words of the FROZEN list in plan.md (between the two FROZEN lines of 'Frozen marker list')."""
    text = (ROOT / "plan.md").read_text(encoding="utf-8")
    sec = text.split("### Frozen marker list", 1)[1]
    parts = sec.split("\nFROZEN\n")
    assert len(parts) >= 3, "FROZEN markers not found"
    body = parts[1]
    words = []
    for line in body.splitlines():
        m = re.match(r"^\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\S+)\s*\|$", line)
        if m:
            words.append((int(m.group(1)), m.group(3)))
    assert [n for n, _ in words] == list(range(1, 51)), "marker list not numbered 1..50"
    out = [w for _, w in words]
    assert len(set(out)) == 50
    return out


TOKEN_RE = re.compile(r"\w+")


def count_markers(text, markers):
    toks = TOKEN_RE.findall(unicodedata.normalize("NFC", text).lower())
    return len(toks), sum(1 for t in toks if t in markers)


def halfyear(date):
    if "2022-11-30" <= date <= "2022-12-31":
        return "2023H1"
    y, m = int(date[:4]), int(date[5:7])
    return f"{y}H{1 if m <= 6 else 2}"


def norm_phase(s):
    s = s.strip().strip("()").strip()
    s = re.split(r"\s+-\s+|\s+–\s+", s, maxsplit=1)[0]
    return re.sub(r"\s+", " ", s).strip(" .")


def codebook_row(agenda_type, phase, speech_type):
    """(row id, label) under codebook.md version 1."""
    if agenda_type == QUESTIONS:
        return "s1", speech_type
    if phase:
        h = norm_phase(phase).lower()
        for row, kws, label in STEP2:
            if any(k in h for k in kws):
                return row, label
        return "s4:no-row", "other.unclear"
    if agenda_type in STEP3:
        return "s3:" + agenda_type, STEP3[agenda_type]
    return "s4:no-table", "other.unclear"


# ---------------------------------------------------------------- analysis file and model sample

def load_analysis():
    return pd.read_csv(ANALYSIS_FILE, dtype={"speech_id": str, "speaker_id": str, "sitting_date": str})


def model_sample(df, out, sample="B", types=("prepared", "spontaneous"), drop_rows=None, periods=None,
                 drop_unknown_side=False):
    """Apply the model-sample filters in order, printing rows before and after and the reason (rule 2)."""
    def step(d, mask, why):
        n0 = len(d)
        d = d[mask]
        out(f"- Filter: {why}: {n0} -> {len(d)} speeches ({d.speaker_id.nunique()} deputies)")
        return d

    d = df
    out(f"- Start: speeches in the analysis file (both halves): {len(d)} ({d.speaker_id.nunique()} deputies)")
    d = step(d, d.half == "test", "test half (plan.md Measure; the derivation half chose the markers)")
    d = step(d, d["in_" + sample], f"main sample {sample} (plan.md Data)")
    d = step(d, d.speech_type.isin(types), "speech_type in " + "/".join(types)
             + " (procedural and other.unclear excluded, plan.md Test)")
    if periods is not None:
        d = step(d, d.period.isin(periods), "period in " + "/".join(periods))
    if drop_rows is not None:
        rows, why = drop_rows
        d = step(d, ~d.cb_key.isin(rows), why)
    if drop_unknown_side:
        d = step(d, d.side != "unknown", "side unknown dropped (majority-vs-opposition check only, plan.md Test)")
    tot = d.groupby("speaker_id").markers.transform("sum")
    d = step(d, tot > 0, "deputies with zero marker words in all kept speeches (fixed effect not identified)")
    return d.copy()


def add_terms(d):
    d = d.copy()
    d["prep"] = (d.speech_type == "prepared").astype(float)
    d["late"] = (d.period == "late").astype(float)
    d["ramp"] = (d.period == "ramp").astype(float)
    d["late_x_prep"] = d.late * d.prep
    d["ramp_x_prep"] = d.ramp * d.prep
    d["side_opp"] = (d.side == "opposition").astype(float)
    d["side_unk"] = (d.side == "unknown").astype(float)
    d["rate"] = 1000.0 * d.markers / d.n_tokens
    return d


def usable(d, cols, out=None):
    """Drop columns with no variation within deputy (not identified with deputy fixed effects)."""
    keep = []
    for c in cols:
        dm = d[c] - d.groupby("speaker_id")[c].transform("mean")
        if np.abs(dm).max() > 1e-12:
            keep.append(c)
        elif out:
            out(f"- Term `{c}` has no within-deputy variation in this sample: not in the model")
    return keep


# ---------------------------------------------------------------- estimators

def poisson_fe(y, X, offset, groups, tol=1e-12, maxit=200):
    """Poisson with group fixed effects; returns dict with beta, V (CRV1, G/(G-1)), alpha, mu, converged."""
    y = np.asarray(y, float)
    X = np.asarray(X, float)
    off = np.asarray(offset, float)
    g = pd.factorize(np.asarray(groups))[0]
    G = g.max() + 1
    ysum = np.bincount(g, y, G)
    assert (ysum > 0).all(), "a group has zero outcome total"
    k = X.shape[1]
    b = np.zeros(k)
    conv = False
    for it in range(maxit):
        eta = X @ b + off
        e = np.exp(eta - eta.max())
        esum = np.bincount(g, e, G)
        alpha = np.log(ysum / esum) - eta.max()
        mu = np.exp(eta + alpha[g])
        r = y - mu
        grad = X.T @ r
        musum = np.bincount(g, mu, G)
        mx = np.column_stack([np.bincount(g, mu * X[:, j], G) for j in range(k)])
        H = (X * mu[:, None]).T @ X - (mx / musum[:, None]).T @ mx
        step = np.linalg.solve(H, grad)
        b = b + step
        if np.max(np.abs(step)) < tol:
            conv = True
            break
    eta = X @ b + off
    e = np.exp(eta - eta.max())
    alpha = np.log(ysum / np.bincount(g, e, G)) - eta.max()
    mu = np.exp(eta + alpha[g])
    musum = np.bincount(g, mu, G)
    mx = np.column_stack([np.bincount(g, mu * X[:, j], G) for j in range(k)])
    H = (X * mu[:, None]).T @ X - (mx / musum[:, None]).T @ mx
    Hinv = np.linalg.inv(H)
    S = np.column_stack([np.bincount(g, X[:, j] * (y - mu), G) for j in range(k)])
    V = G / (G - 1) * Hinv @ (S.T @ S) @ Hinv
    return {"beta": b, "V": V, "G": G, "N": len(y), "converged": conv, "iterations": it + 1, "mu": mu}


def poisson_fe_statsmodels(y, X, offset, groups):
    """Same model with statsmodels GLM, explicit dummies; CRV1 G/(G-1) computed from its fit (check only)."""
    import statsmodels.api as sm
    groups = np.asarray(groups)
    D = pd.get_dummies(pd.Series(groups), dtype=float).to_numpy()
    Z = np.column_stack([np.asarray(X, float), D])
    res = sm.GLM(np.asarray(y, float), Z, family=sm.families.Poisson(), offset=np.asarray(offset, float)).fit(
        method="irls", tol=1e-12, maxiter=200)
    mu = res.fittedvalues
    k = X.shape[1]
    bread = np.linalg.inv((Z * mu[:, None]).T @ Z)
    g = pd.factorize(groups)[0]
    G = g.max() + 1
    S = np.zeros((G, Z.shape[1]))
    np.add.at(S, g, Z * (np.asarray(y, float) - mu)[:, None])
    V = G / (G - 1) * bread @ (S.T @ S) @ bread
    res_cl = sm.GLM(np.asarray(y, float), Z, family=sm.families.Poisson(), offset=np.asarray(offset, float)).fit(
        method="irls", tol=1e-12, maxiter=200, cov_type="cluster", cov_kwds={"groups": g})
    return {"beta": res.params[:k], "V": V[:k, :k], "V_sm_default": np.asarray(res_cl.cov_params())[:k, :k],
            "converged": res.converged}


def ols_fe(y, X, groups):
    """OLS with group fixed effects by within transformation; CRV1 G/(G-1) by group."""
    y = np.asarray(y, float)
    X = np.asarray(X, float)
    g = pd.factorize(np.asarray(groups))[0]
    G = g.max() + 1
    cnt = np.bincount(g, minlength=G)
    yd = y - (np.bincount(g, y, G) / cnt)[g]
    Xd = X - np.column_stack([np.bincount(g, X[:, j], G) / cnt for j in range(X.shape[1])])[g]
    XtX_inv = np.linalg.inv(Xd.T @ Xd)
    b = XtX_inv @ Xd.T @ yd
    u = yd - Xd @ b
    S = np.column_stack([np.bincount(g, Xd[:, j] * u, G) for j in range(X.shape[1])])
    V = G / (G - 1) * XtX_inv @ (S.T @ S) @ XtX_inv
    return {"beta": b, "V": V, "G": G, "N": len(y)}


def fit_poisson(d, cols):
    return poisson_fe(d.markers, d[cols].to_numpy(), np.log(d.n_tokens.to_numpy()), d.speaker_id)


def fit_ols(d, cols):
    return ols_fe(d.rate, d[cols].to_numpy(), d.speaker_id)


# ---------------------------------------------------------------- reporting helpers

def coef_row(name, b, se, prop=True, z=Z95):
    lo, hi = b - z * se, b + z * se
    if prop:
        return {"term": name, "coef_log": b, "se_log": se, "ci_lo_log": lo, "ci_hi_log": hi,
                "pct": 100 * (np.exp(b) - 1), "pct_lo": 100 * (np.exp(lo) - 1), "pct_hi": 100 * (np.exp(hi) - 1)}
    return {"term": name, "coef": b, "se": se, "ci_lo": lo, "ci_hi": hi}


def coef_table(fit, cols, prop=True, z=Z95):
    se = np.sqrt(np.diag(fit["V"]))
    return [coef_row(c, fit["beta"][i], se[i], prop, z) for i, c in enumerate(cols)]


def md_prop(rows, level="95%"):
    L = [f"| term | coefficient (log) | SE | exp(b) − 1 | {level} CI of exp(b) − 1 |", "|---|---|---|---|---|"]
    for r in rows:
        L.append(f"| {r['term']} | {r['coef_log']:+.4f} | {r['se_log']:.4f} | {r['pct']:+.1f}% | "
                 f"{r['pct_lo']:+.1f}% to {r['pct_hi']:+.1f}% |")
    return L


def md_add(rows, level="95%"):
    L = [f"| term | coefficient (markers per 1,000 tokens) | SE | {level} CI |", "|---|---|---|---|"]
    for r in rows:
        L.append(f"| {r['term']} | {r['coef']:+.3f} | {r['se']:.3f} | {r['ci_lo']:+.3f} to {r['ci_hi']:+.3f} |")
    return L


def verdict(lo_pct, hi_pct, thr=100 * THRESHOLD):
    """Reading of a 95% CI of exp(b) - 1 (in %) against the 8% threshold (rule 25; run-2 rule, listed)."""
    if lo_pct >= thr:
        return f"the CI lies at or above the {thr:.0f}% threshold: a gap of at least the threshold"
    if hi_pct < thr:
        if hi_pct < 0:
            return f"the CI lies below 0: prepared speeches rose less than spontaneous ones"
        return f"the CI upper end is below the {thr:.0f}% threshold: gaps of threshold size are excluded"
    if lo_pct > 0:
        return f"the CI excludes 0 but includes {thr:.0f}%: a positive gap, size relative to the threshold not settled"
    return (f"inconclusive: the CI includes 0 and {thr:.0f}%; gaps from {lo_pct:+.1f}% to {hi_pct:+.1f}% "
            "are not excluded")


class Report:
    """Collects lines for a results file and echoes them to stdout."""

    def __init__(self, script):
        self.lines = [header(script, md=True), ""]

    def __call__(self, *s):
        for x in s:
            print(x)
            self.lines.append(x)

    def write(self, path):
        Path(path).write_text("\n".join(self.lines) + "\n", encoding="utf-8")
        print(f"Wrote {Path(path).relative_to(ROOT)}")
