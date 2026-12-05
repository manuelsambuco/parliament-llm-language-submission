"""Shared code for run 1 of the main analysis (test half, main sample; plan.md "Test").

Not run on its own. Imported by src/21-28 with importlib (numbered file names), like src/19.

Reused, not rewritten:
  frozen_words()            src/19_mde_derivation.frozen_words (plan.md at HEAD, FROZEN, 50 words)
  tokens_with_case()        src/16_marker_candidates (tokens \\w+ on the NFC text, lower-cased)
  half_of, QUESTIONS, STEP3 src/07_full_build
  codebook_row_v1()         src/09_hand_label_sample (codebook v1 row recomputed from agenda_type + phase; the
                            heading is used in memory only, never printed or stored: AGENTS.md rule 19)
Model code generalised from src/19 (which computed the clustered SE of one coefficient): here the clustered
covariance of the whole non-FE block, for Poisson (statsmodels GLM, IRLS) and for OLS (additive version).

SE corrections (CRV1, score sandwich, clusters = deputies):
  main    G/(G-1)                                   (Manuel's choice, 3 Dec 2026, as src/19)
  fixest  G/(G-1) * (N-1)/(N-K_nonFE)               (R fixest default ssc; FE nested in clusters)
  sm      G/(G-1) * (N-1)/(N-K_all)                 (statsmodels default; checked against statsmodels' own value)
Confidence intervals: z = 1.96 by default; t(G-1) also available (Manuel, for the R recompute).
"""

import collections
import csv
import importlib
import math
import sys
from pathlib import Path

import numpy as np
import statsmodels.api as sm
from scipy import stats

csv.field_size_limit(10**9)
sys.path.insert(0, str(Path(__file__).resolve().parent))
m19 = importlib.import_module("19_mde_derivation")
v1 = importlib.import_module("16_marker_candidates")
b7 = importlib.import_module("07_full_build")
h9 = importlib.import_module("09_hand_label_sample")

ROOT = Path(__file__).resolve().parents[1]
DERIVED = ROOT / "data" / "derived"
RESULTS = ROOT / "results"
ANALYSIS = RESULTS / "12_analysis_test_half.csv"
SEED = 20595
TYPES = ("prepared", "spontaneous")
PERIODS = ("pre", "ramp", "late")
THRESHOLD = 0.08   # plan.md [MANUEL] line, decided 3 Dec 2026
# MDE_A, MDE_B, CI_BOUND_A, CI_BOUND_B: no longer hard-coded (4 Dec 2026, Manuel; mistakes.md); see power_values().
Z95 = 1.959963984540054
TOOL = ("Claude Code on the web (CLI 2.1.336); model: claude-opus-5-5 "
        "(configured and last served, per get_session; effort high)")

frozen_words = m19.frozen_words
tokens_with_case = v1.tokens_with_case
codebook_row_v1 = h9.codebook_row_v1
half_of = b7.half_of

# codebook.md version 1: mappings marked "(to verify)" (Manuel, run 1 plan: Step 3 government communications is not
# marked and is not included; reported as a limit)
TO_VERIFY_ROWS = {"2.4", "2.10", "2.11", "step 3 (end-of-sitting interventions)", "step 3 (commemoration)"}
HALFYEARS = [f"{y}H{h}" for y in range(2019, 2027) for h in (1, 2)]   # 2019H1 .. 2026H2 (16 bins)


def _one_pct(path, prefix, col):
    """The percentage in column `col` (0-based, split on '|') of the only line of `path` that starts with `prefix`."""
    lines = [x for x in path.read_text(encoding="utf-8").splitlines() if x.startswith(prefix)]
    assert len(lines) == 1, f"{path.name}: {len(lines)} lines start with {prefix!r}"
    cell = lines[0].split("|")[col].strip()
    assert cell.endswith("%"), cell
    return float(cell[:-1]) / 100


def power_values():
    """Power numbers of plan.md, read at call time (not at import: src/21b imports this module and writes 12b).
    MDE_A from results/11_mde_derivation.md (src/19, row G/(G-1)); MDE_B, CI_BOUND_A, CI_BOUND_B (exp(1.96 SE) - 1)
    from the 'Proxy upper CI bounds' table of results/12b_main_sample_options.md (src/21b). Values as printed there
    (one decimal of a percentage)."""
    r11 = RESULTS / "11_mde_derivation.md"
    r12b = RESULTS / "12b_main_sample_options.md"
    return {"MDE_A": _one_pct(r11, "| G/(G-1) (main", 4),
            "MDE_B": _one_pct(r12b, "| B | 0.", 4),
            "CI_BOUND_A": _one_pct(r12b, "| A | 0.", 3),
            "CI_BOUND_B": _one_pct(r12b, "| B | 0.", 3)}


def header(script):
    return f"# tool: {TOOL}; script: {script}"


class Out:
    """Print and keep lines for a results file."""

    def __init__(self, script):
        self.script = script
        self.lines = [header(script)]
        print(header(script) + " (stdout)")

    def __call__(self, s=""):
        print(s)
        self.lines.append(s)

    def write(self, path):
        Path(path).write_text("\n".join(self.lines) + "\n", encoding="utf-8")
        print(f"Wrote {Path(path).relative_to(ROOT)}")


def read_analysis():
    """Rows of results/12_analysis_test_half.csv (header line skipped), typed."""
    with open(ANALYSIS, encoding="utf-8", newline="") as f:
        first = next(f)
        assert first.startswith("# tool:"), "rule-15 header missing"
        rows = list(csv.DictReader(f))
    for r in rows:
        for k in ("row", "n_tokens", "marker_count", "row27", "to_verify", "placebo_post_2019",
                  "placebo_post_2020", "main_B"):
            r[k] = int(r[k])
    rows.sort(key=lambda r: r["row"])
    return rows


def restrict(rows, say, option="B"):
    """Main sample: 'B' (plan.md Data amendment, the main sample) keeps main_B = 1; 'A' (literal, sensitivity of the
    main test only) keeps every row of the analysis file. Prints rows and deputies before/after (rule 2)."""
    assert option in ("A", "B")
    n0, d0 = len(rows), len({r["dep"] for r in rows})
    if option == "B":
        rows = [r for r in rows if r["main_B"] == 1]
    say(f"[main sample {option}] " + ("main_B = 1 (plan.md Data, amendment of 3 Dec 2026)" if option == "B" else
                                      "all rows (literal definition, sensitivity analysis only)")
        + f": {n0} -> {len(rows)} speeches; deputies {d0} -> {len({r['dep'] for r in rows})}")
    return rows


def model_sample(rows, say, label="model sample"):
    """prepared or spontaneous only (plan.md Test); then drop deputies with zero markers in all kept speeches
    (deputy FE not identified in Poisson; as src/19). Prints rows before/after (rule 2)."""
    n0 = len(rows)
    rows = [r for r in rows if r["speech_type"] in TYPES]
    say(f"[{label}] filter speech_type prepared or spontaneous (procedural and other.unclear excluded, plan.md "
        f"Test): {n0} -> {len(rows)} speeches")
    tot = collections.Counter()
    for r in rows:
        tot[r["dep"]] += r["marker_count"]
    zero = {d for d, v in tot.items() if v == 0}
    n1 = len(rows)
    rows = [r for r in rows if r["dep"] not in zero]
    say(f"[{label}] filter deputies with zero marker words in all their kept speeches (FE not identified): "
        f"{len(zero)} deputies; {n1} -> {len(rows)} speeches; deputies left {len({r['dep'] for r in rows})}")
    return rows


def full_cell_deputies(rows, periods=("pre", "late"), key="period"):
    """Deputies with both types in each of the given periods."""
    cells = collections.defaultdict(set)
    for r in rows:
        cells[r["dep"]].add((r[key], r["speech_type"]))
    need = {(p, t) for p in periods for t in TYPES}
    return sum(1 for c in cells.values() if need <= c)


def side_terms(r):
    return [r["side"] == "opposition", r["side"] == "unknown"]


def fit(rows, terms, xfun, family="poisson", with_se=True, check_sm=True, group_key="dep", y_fun=None,
        drop_empty=("side_opposition", "side_unknown")):
    """Fit with one dummy per group (deputy), no global intercept.

    rows: list of dicts; terms: names of the non-FE regressors; xfun(r) -> list of their values.
    family 'poisson': y = marker_count, offset log(n_tokens). 'ols': y = 1000 * marker_count / n_tokens.
    Returns dict with b (non-FE), V for each SE correction, N, G, K, converged, iterations.
    Terms in drop_empty whose column is all zero (e.g. no speech with side unknown) are dropped and listed in
    out['dropped']; any other rank deficiency raises AssertionError."""
    groups = sorted({r[group_key] for r in rows})
    gi = {g: j for j, g in enumerate(groups)}
    Xk = np.array([xfun(r) for r in rows], dtype=float).reshape(len(rows), len(terms))
    keep = [j for j, t in enumerate(terms) if not (t in drop_empty and not Xk[:, j].any())]
    dropped = [t for j, t in enumerate(terms) if j not in keep]
    terms = [terms[j] for j in keep]
    Xk = Xk[:, keep]
    N, G, k = len(rows), len(groups), len(terms)
    X = np.zeros((N, k + G))
    X[:, :k] = Xk
    grp = np.empty(N, dtype=int)
    for i, r in enumerate(rows):
        grp[i] = gi[r[group_key]]
        X[i, k + grp[i]] = 1
    K = X.shape[1]
    n_tok = np.array([r["n_tokens"] for r in rows], dtype=float)
    cnt = np.array([r["marker_count"] for r in rows], dtype=float)
    if y_fun is not None:
        y = np.array([y_fun(r) for r in rows], dtype=float)
    else:
        y = cnt if family == "poisson" else 1000.0 * cnt / n_tok
    rank = np.linalg.matrix_rank(X)
    assert rank == K, f"design not full rank ({rank} < {K})"
    out = {"N": N, "G": G, "K": K, "k": k, "terms": list(terms), "dropped": dropped}
    if family == "poisson":
        off = np.log(n_tok)
        if with_se and check_sm:
            res = sm.GLM(y, X, family=sm.families.Poisson(), offset=off).fit(
                cov_type="cluster", cov_kwds={"groups": grp}, maxiter=200, tol=1e-12)
        else:
            res = sm.GLM(y, X, family=sm.families.Poisson(), offset=off).fit(maxiter=200, tol=1e-12)
        out["converged"] = bool(res.converged)
        out["iterations"] = int(res.fit_history["iteration"])
        beta = np.asarray(res.params)
        mu = np.asarray(res.mu)
        W = mu
        resid = y - mu
    else:
        if with_se and check_sm:
            res = sm.OLS(y, X).fit(cov_type="cluster", cov_kwds={"groups": grp})
        else:
            res = sm.OLS(y, X).fit()
        out["converged"] = True
        out["iterations"] = 0
        beta = np.asarray(res.params)
        W = np.ones(N)
        resid = y - X @ beta
    out["b"] = beta[:k]
    out["resid_sd"] = float(np.sqrt(resid @ resid / (N - K)))   # added 4 Dec 2026 (stage 6); not used before
    if not with_se:
        return out
    bread = np.linalg.inv(X.T @ (X * W[:, None]))
    S = X * resid[:, None]
    Sg = np.zeros((G, K))
    np.add.at(Sg, grp, S)
    Bk = bread[:k]                           # rows of the non-FE block
    raw = Bk @ (Sg.T @ Sg) @ Bk.T
    c_main = G / (G - 1)
    out["V"] = c_main * raw
    out["V_fixest"] = c_main * (N - 1) / (N - k) * raw
    out["V_sm"] = c_main * (N - 1) / (N - K) * raw
    if check_sm:
        lib = np.sqrt(np.diag(np.asarray(res.cov_params())[:k, :k]))
        mine = np.sqrt(np.diag(out["V_sm"]))
        out["sm_check"] = bool(np.all(np.abs(lib - mine) / mine < 1e-6))
        assert out["sm_check"], "manual statsmodels-default SE differs from statsmodels' own cluster SE"
    return out


def coef(res, name, V="V", t_df=None):
    """(b, se, lo, hi, p) for one term; CI with z (default) or t(t_df)."""
    j = res["terms"].index(name)
    b = float(res["b"][j])
    se = math.sqrt(float(res[V][j, j]))
    crit = stats.t.ppf(0.975, t_df) if t_df else Z95
    p = 2 * (stats.t.sf(abs(b / se), t_df) if t_df else stats.norm.sf(abs(b / se)))
    return b, se, b - crit * se, b + crit * se, p


def pct(x):
    return f"{100 * (math.exp(x) - 1):.1f}%"


def describe_fit(say, res, label):
    say(f"{label}: N = {res['N']} speeches, G = {res['G']} deputies = clusters, K = {res['K']} "
        f"({res['k']} non-FE + {res['G']} deputy dummies); design full rank: True; converged: {res['converged']}"
        + (f" ({res['iterations']} IRLS iterations)" if res["iterations"] else "")
        + ("; manual statsmodels-default SE = statsmodels' own (rel. diff < 1e-6): True" if res.get("sm_check")
           else "") + (f"; terms dropped, column all zero: {', '.join(res['dropped'])}" if res["dropped"] else ""))


def poisson_row(res, name, label=None):
    """Markdown row: term, b, SE (main), exp(b)-1, 95% CI (z), p, SE fixest-style."""
    b, se, lo, hi, p = coef(res, name)
    se_f = math.sqrt(float(res["V_fixest"][res["terms"].index(name)][res["terms"].index(name)]))
    return (f"| {label or name} | {b:.4f} | {se:.4f} | {pct(b)} | {pct(lo)} to {pct(hi)} | {p:.4f} | "
            f"{se_f:.4f} |")


POISSON_HEAD = ["| term | b (log scale) | SE, G/(G-1) | exp(b) - 1 | 95% CI (z) | p (z) | SE, fixest-style |",
                "|---|---|---|---|---|---|---|"]


def ols_row(res, name, label=None):
    b, se, lo, hi, p = coef(res, name)
    z90 = stats.norm.ppf(0.95)
    se_f = math.sqrt(float(res["V_fixest"][res["terms"].index(name)][res["terms"].index(name)]))
    return (f"| {label or name} | {b:.3f} | {se:.3f} | {lo:.3f} to {hi:.3f} | {b - z90 * se:.3f} to "
            f"{b + z90 * se:.3f} | {p:.4f} | {se_f:.3f} |")


OLS_HEAD = ["| term | b (per 1,000 tokens) | SE, G/(G-1) | 95% CI (z) | 90% CI (z) | p (z) | SE, fixest-style |",
            "|---|---|---|---|---|---|---|"]


# ---- the main model of plan.md Test ----
MAIN_TERMS = ["late", "ramp", "prepared", "late_x_prepared", "ramp_x_prepared", "side_opposition", "side_unknown"]


def main_x(r):
    late, ramp, prep = r["period"] == "late", r["period"] == "ramp", r["speech_type"] == "prepared"
    return [late, ramp, prep, late and prep, ramp and prep] + side_terms(r)
