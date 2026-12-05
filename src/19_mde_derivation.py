"""Minimum detectable effect (MDE) of the main test, DERIVATION HALF ONLY (session B of
docs/minimum-effect-decision.md).

Fits the main model of plan.md (Test) on the derivation half, main sample, with the 50 frozen marker words, and
reports ONLY the standard error of the late x prepared coefficient and MDE = exp(2.8 x SE) - 1 (80% power,
two-sided 5%; 2.8 = 1.96 + 0.84). The estimate itself is never printed, written or inspected: the derivation half
chose the marker words, so its estimate is inflated by selection. No coefficient, p-value, fitted rate or marker
rate is printed or written.

Input:  data/derived/speeches.csv (rows with half = test are discarded on the `half` field before any other field
        is used; their text is never tokenised); data/derived/speaker_lookup.csv (columns speaker_id and
        speaker_key only, to recompute the half independently); plan.md at HEAD (frozen list, as src/18).
Model:  statsmodels GLM Poisson (IRLS); outcome = count of the 50 frozen words (tokens: \\w+ on the NFC text with
        stage directions removed, lower-cased; src/16_marker_candidates.tokens_with_case); offset log(n_tokens);
        regressors late, ramp, prepared, late x prepared, ramp x prepared, side opposition, side unknown (reference
        majority); one dummy per deputy, no global intercept.
SE:     cluster-robust by deputy (CRV1), computed from the score sandwich:
        main    G/(G-1)                                  (Manuel's choice, 3 Dec 2026)
        fixest  G/(G-1) * (N-1)/(N-K_nonFE), K_nonFE = 7 (R fixest default ssc; FE nested in clusters)
        statsmodels default G/(G-1) * (N-1)/(N-K_all)    (sensitivity; checked against statsmodels' own value)
No randomness: rows sorted by speech_id; no seed needed.
Output: results/11_mde_derivation.md (rule-15 header first). Stdout holds the same counts.
Usage:  uv run python src/19_mde_derivation.py > results/11_mde_derivation_stdout.txt
"""

import collections
import csv
import importlib
import math
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import statsmodels
import statsmodels.api as sm

csv.field_size_limit(10**9)
sys.path.insert(0, str(Path(__file__).resolve().parent))
b7 = importlib.import_module("07_full_build")
v1 = importlib.import_module("16_marker_candidates")

ROOT = Path(__file__).resolve().parents[1]
DERIVED = ROOT / "data" / "derived"
OUT = ROOT / "results" / "11_mde_derivation.md"
HEADER = ("# tool: Claude Code on the web (CLI 2.1.335); model: claude-opus-5-5 "
          "(configured and last served, per get_session; effort medium); script: src/19_mde_derivation.py")
N_FINAL = 50
TYPES = ("prepared", "spontaneous")
PERIODS = ("pre", "ramp", "late")
THRESHOLD = 0.08   # plan.md, [MANUEL] line, decided 3 Dec 2026
Z = 2.8            # 1.96 + 0.84: two-sided 5%, 80% power
TERMS = ["late", "ramp", "prepared", "late_x_prepared", "ramp_x_prepared", "side_opposition", "side_unknown"]
TARGET = "late_x_prepared"

CHOICES = [
    "Estimator: statsmodels GLM Poisson (IRLS, tol 1e-12, maxiter 200) with one dummy per deputy and no global "
    "intercept (equivalent to Poisson fixed-effects MLE).",
    "Clustered SE: CRV1 with G/(G-1) only (Manuel, 3 Dec 2026). R fixest's default also multiplies by "
    "(N-1)/(N-K) with K = the 7 non-FE parameters (FE nested in clusters); with N in the thousands the difference "
    "is expected to be negligible, and that SE is shown so an R recompute can be compared. The statsmodels default "
    "(K = all parameters, deputy dummies included) is shown as a sensitivity line.",
    "side 'unknown' enters as its own dummy (reference: majority), as plan.md keeps unknown in the main models.",
    "Deputies with zero marker words in all their kept speeches are dropped (fixed effect not identified); counted.",
    "Deputies with a single speech type or a single period are kept: they do not identify late x prepared but "
    "inform the other coefficients; counted.",
    "Main sample = the in_main_sample column of speeches.csv (src/07): a speech of any type in pre and in late, "
    "before the type filter.",
    "Ramp speeches are in the model (it has ramp and ramp x prepared dummies).",
    "Codebook row 2.7 (ordini del giorno) kept; the model without row 2.7 is not run here (Manuel's choice).",
    "MDE = exp(2.8 x SE) - 1: normal approximation, SE treated as known; no randomness, so no seed.",
]

lines = []


def say(s=""):
    print(s)
    lines.append(s)


def frozen_words():
    plan = subprocess.run(["git", "show", "HEAD:plan.md"], cwd=ROOT, capture_output=True, check=True).stdout.decode()
    m = re.search(r"### Frozen marker list\n(.*?)\n## Test", plan, re.S)
    assert m, "no Frozen marker list section in plan.md at HEAD"
    sec = m.group(1)
    assert "\nFROZEN\n" in "\n" + sec + "\n" and "NOT FROZEN" not in sec, "plan.md at HEAD is not FROZEN"
    rows = re.findall(r"^\| (\d+) \| (\d+) \| (\S+) \|$", sec, re.M)
    assert [int(a) for a, _, _ in rows] == list(range(1, N_FINAL + 1)), "frozen list is not numbered 1..50"
    words = [w for _, _, w in rows]
    assert len(set(words)) == N_FINAL
    return set(words)


def main():
    print(HEADER.replace(".py", ".py (stdout)"))
    lines.append(HEADER)
    say(f"statsmodels {statsmodels.__version__}, numpy {np.__version__}")
    say()
    words = frozen_words()
    say(f"Frozen marker words read from plan.md at HEAD: {len(words)} (FROZEN, numbered 1..{N_FINAL})")

    # ---- read: derivation half only ----
    n_read = n_test = 0
    rows = []
    with open(DERIVED / "speeches.csv", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            n_read += 1
            if r["half"] != "derivation":
                n_test += 1
                continue   # test-half row: discarded before any other field is used
            rows.append(r)
    say(f"Filter 1, half = derivation (test half never used): {n_read} -> {len(rows)} speeches "
        f"(dropped {n_test} test-half rows unread beyond the half field)")

    keys = {}
    with open(DERIVED / "speaker_lookup.csv", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            keys[r["speaker_id"]] = r["speaker_key"]   # the name column is never used
    spk = {r["speaker_id"] for r in rows}
    wrong = [s for s in spk if b7.half_of(keys[s]) != "derivation"]
    assert not wrong, "a speaker in the kept rows is not in the derivation half"
    say(f"Independent check: half recomputed from speaker_key for {len(spk)} kept speakers; "
        f"test-half speakers among them: {len(wrong)}")

    n = len(rows)
    rows = [r for r in rows if r["in_main_sample"] == "True"]
    say(f"Filter 2, main sample (speech in pre and in late, plan.md Data): {n} -> {len(rows)} speeches")
    n = len(rows)
    rows = [r for r in rows if r["speech_type"] in TYPES]
    say(f"Filter 3, speech_type prepared or spontaneous (codebook v1; procedural and other.unclear excluded, "
        f"plan.md Test): {n} -> {len(rows)} speeches")
    assert all(r["period"] in PERIODS and r["side"] in ("majority", "opposition", "unknown") for r in rows)
    rows.sort(key=lambda r: r["speech_id"])

    # ---- outcome ----
    mismatch = 0
    for r in rows:
        toks = v1.tokens_with_case(r["text"])
        mismatch += len(toks) != int(r["n_tokens"])
        r["y"] = sum(1 for w, _, _ in toks if w in words)
        del r["text"], r["stage_directions"]
    say(f"Token count equal to n_tokens: {len(rows) - mismatch} of {len(rows)}")
    assert mismatch == 0

    tot = collections.Counter()
    for r in rows:
        tot[r["speaker_id"]] += r["y"]
    zero = {s for s, v in tot.items() if v == 0}
    n = len(rows)
    rows = [r for r in rows if r["speaker_id"] not in zero]
    say(f"Filter 4, deputies with zero marker words in all their kept speeches (fixed effect not identified in "
        f"Poisson): {len(zero)} deputies; {n} -> {len(rows)} speeches")

    # ---- counts by period x type ----
    say()
    say("Speeches and speakers in the model, by period x type:")
    say("| period | type | speeches | speakers |")
    say("|---|---|---|---|")
    for p in PERIODS:
        for t in TYPES:
            sel = [r for r in rows if r["period"] == p and r["speech_type"] == t]
            say(f"| {p} | {t} | {len(sel)} | {len({r['speaker_id'] for r in sel})} |")
    cells = collections.defaultdict(set)
    for r in rows:
        cells[r["speaker_id"]].add((r["period"], r["speech_type"]))
    full = sum(1 for c in cells.values() if {(p, t) for p in ("pre", "late") for t in TYPES} <= c)
    one_type = sum(1 for c in cells.values() if len({t for _, t in c}) == 1)
    say(f"Speakers with both types in both pre and late (identify late x prepared within deputy): {full}; "
        f"speakers with a single speech type (kept): {one_type}")
    sides = collections.Counter(r["side"] for r in rows)
    say(f"Speeches by side: majority {sides['majority']}, opposition {sides['opposition']}, "
        f"unknown {sides['unknown']}")

    # ---- design ----
    deps = sorted(cells)
    di = {s: j for j, s in enumerate(deps)}
    N, G = len(rows), len(deps)
    X = np.zeros((N, len(TERMS) + G))
    y = np.array([r["y"] for r in rows], dtype=float)
    off = np.log(np.array([int(r["n_tokens"]) for r in rows], dtype=float))
    grp = np.array([di[r["speaker_id"]] for r in rows])
    for i, r in enumerate(rows):
        late, ramp, prep = r["period"] == "late", r["period"] == "ramp", r["speech_type"] == "prepared"
        X[i, :len(TERMS)] = [late, ramp, prep, late and prep, ramp and prep,
                             r["side"] == "opposition", r["side"] == "unknown"]
        X[i, len(TERMS) + grp[i]] = 1
    K = X.shape[1]
    assert np.linalg.matrix_rank(X) == K, "design matrix is not full rank"
    say()
    say(f"Model: N = {N} speeches, {G} speakers = {G} clusters (deputy), parameters K = {K} "
        f"({len(TERMS)} non-FE + {G} deputy dummies); design full rank: True")

    # ---- fit (the estimate is never printed or written) ----
    res = sm.GLM(y, X, family=sm.families.Poisson(), offset=off).fit(
        cov_type="cluster", cov_kwds={"groups": grp}, maxiter=200, tol=1e-12)
    conv = bool(res.converged)
    say(f"IRLS converged: {conv}; iterations: {res.fit_history['iteration']}")
    assert conv

    mu = res.mu
    bread = np.linalg.inv(X.T @ (X * mu[:, None]))
    S = X * (y - mu)[:, None]
    Sg = np.zeros((G, K))
    np.add.at(Sg, grp, S)
    j = TERMS.index(TARGET)
    b_j = bread[j]
    v_raw = float(b_j @ (Sg.T @ Sg) @ b_j)
    c_main = G / (G - 1)
    c_fix = c_main * (N - 1) / (N - len(TERMS))
    c_sm = c_main * (N - 1) / (N - K)
    se = {k: math.sqrt(c * v_raw) for k, c in (("main", c_main), ("fixest", c_fix), ("sm", c_sm))}
    se_sm_lib = float(np.sqrt(res.cov_params()[j, j]))
    agree = abs(se_sm_lib - se["sm"]) / se["sm"] < 1e-6
    say(f"Check: manual statsmodels-default SE equals statsmodels' own cluster SE (rel. diff < 1e-6): {agree}")
    assert agree

    def mde(s):
        return Z * s, math.exp(Z * s) - 1

    say()
    say("SE of late x prepared and MDE (80% power, two-sided 5%; MDE = exp(2.8 x SE) - 1):")
    say("| SE correction | SE (log scale) | MDE log scale (2.8 x SE) | MDE proportional | threshold (plan.md) |")
    say("|---|---|---|---|---|")
    for k, lab in (("main", "G/(G-1) (main, Manuel's choice)"),
                   ("fixest", "G/(G-1) x (N-1)/(N-7) (R fixest default)"),
                   ("sm", "G/(G-1) x (N-1)/(N-K) (statsmodels default, sensitivity)")):
        a, b = mde(se[k])
        say(f"| {lab} | {se[k]:.4f} | {a:.4f} | {100 * b:.1f}% | {100 * THRESHOLD:.0f}% |")
    a, b = mde(se["main"])
    say()
    say(f"Main: MDE {100 * b:.1f}% vs threshold {100 * THRESHOLD:.0f}%: MDE is "
        f"{'above' if b > THRESHOLD else 'at or below'} the threshold.")
    say("Limit: the marker words were chosen on this half, so its marker counts are inflated by selection; a "
        "higher count gives a smaller Poisson SE, so this MDE is somewhat optimistic for the test half.")

    say()
    say("Choices plan.md does not cover (listed for Manuel):")
    for c in CHOICES:
        say(f"- {c}")
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
