"""Run 2, stage 7: correction for the errors of the speech-type rule (plan.md Verification item 6 and amendment).

a = share of truly prepared speeches (Manuel's hand label 'prepared') among those the rule calls prepared; b = the same
among those the rule calls spontaneous. Data: rows 21-50 of labels/hand_labels_50_part2.csv plus
labels/hand_labels_round2.csv (80 speeches), design weights N_h / n_h by stratum. Codebook v1 labels (used for the
correction; amendment of 2 Dec 2026), v0.2 next to them. b over all three spontaneous strata for the main test, and
without row 2.7 for the main test without row 2.7.
Corrected: additive late x prepared / (a - b) (exact); Poisson (exp(beta) - 1) / (a - b) (approximation).
Bootstrap: 2,000 draws, seed 20595, percentile 95%; each draw resamples deputies (clusters) for the regressions and,
independently, the hand labels within each stratum. Draws with a - b <= 0 are counted; above 2.5% the interval is
reported as unbounded.
Output: results/38_run2_correction.md, results/38_run2_correction.csv
"""

import csv
import importlib
import io
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
c = importlib.import_module("30_run2_common")
SCRIPT = "src/38_run2_correction.py"
R = 2000
AB_COMMIT = "debe707"  # last commit that changed results/07_ab.csv (git log -1 --format=%h); before run 2
MAIN = ["late", "ramp", "prep", "late_x_prep", "ramp_x_prep", "side_opp", "side_unk"]
SPONT = {"all three": ["row_2.6", "row_2.7", "other_spontaneous"], "without row 2.7": ["row_2.6", "other_spontaneous"]}


def v1_stratum(key, label):
    if label == "prepared":
        return "prepared"
    if label == "spontaneous":
        return {"2.6": "row_2.6", "2.7": "row_2.7"}.get(key, "other_spontaneous")
    return None  # outside the v1 domain


def v02_stratum(key, label):
    if key == "s1" and label == "other.unclear":  # Step 1 later replies: spontaneous in v0.2
        return "other_spontaneous"
    return v1_stratum(key, label)


def read_labels(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return [(r["speech_id"], r["label"]) for r in csv.DictReader(f, delimiter=";")]


def ab(ys, N, spont):
    """ys: {stratum: array of 0/1}. Returns a, b."""
    a = ys["prepared"].mean()
    num = sum(N[h] * ys[h].mean() for h in spont)
    return a, num / sum(N[h] for h in spont)


def main():
    out = c.Report(SCRIPT)
    out("# Run 2, stage 7: correction for the rule's labelling errors (secondary analysis)", "",
        "Reported next to the main test, never instead of it (plan.md Verification item 6). Marker vocabulary only; "
        "not a measure of AI use, and the hand labels judge delivery, not authorship.", "")
    ana = c.load_analysis()
    pool = ana[(ana.half == "derivation") & (ana.period == "pre")].copy()
    pool["s_v1"] = [v1_stratum(k, l) for k, l in zip(pool.cb_key, pool.speech_type)]
    pool["s_v02"] = [v02_stratum(k, l) for k, l in zip(pool.cb_key, pool.speech_type)]
    N1 = pool.s_v1.value_counts().to_dict()
    N02 = pool.s_v02.value_counts().to_dict()
    out("## Strata (pool: derivation half, pre period, deputy speeches >= 150 tokens)", "",
        f"- v1 N_h: " + ", ".join(f"{h} {N1.get(h, 0)}" for h in ["row_2.6", "row_2.7", "other_spontaneous", "prepared"])
        + " (expected from results/07_ab.csv: 538, 378, 5, 1674)",
        f"- v0.2 N_h: " + ", ".join(f"{h} {N02.get(h, 0)}" for h in ["row_2.6", "row_2.7", "other_spontaneous", "prepared"])
        + " (expected from results/03_hand_label_strata.csv: 538, 378, 114, 1674)")
    assert [N1.get(h) for h in ["row_2.6", "row_2.7", "other_spontaneous", "prepared"]] == [538, 378, 5, 1674]
    assert [N02.get(h) for h in ["row_2.6", "row_2.7", "other_spontaneous", "prepared"]] == [538, 378, 114, 1674]

    p2 = read_labels(c.LABELS / "hand_labels_50_part2.csv")
    r2 = read_labels(c.LABELS / "hand_labels_round2.csv")
    assert len(p2) == 50 and len(r2) == 50
    lab = dict(p2[20:50] + r2)
    assert len(lab) == 80
    info = pool.set_index("speech_id")
    assert set(lab) <= set(info.index), "a hand-labelled speech is not in the pool"
    out(f"- Hand-labelled set: rows 21-50 of hand_labels_50_part2.csv (30) + hand_labels_round2.csv (50) = {len(lab)}; "
        f"all in the pool.")
    sets = {}
    for ver, col, N in [("v1", "s_v1", N1), ("v0.2", "s_v02", N02)]:
        st = {s: info.at[s, col] for s in lab}
        out_dom = sum(1 for s in st if pd.isna(st[s]))
        ys = {h: np.array([int(lab[s] == "prepared") for s in lab if st[s] == h]) for h in N}
        sets[ver] = (ys, N)
        out(f"- {ver}: labelled speeches outside the domain (rule label other.unclear): {out_dom}; n_h: "
            + ", ".join(f"{h} {len(ys[h])} (prepared {ys[h].sum()})" for h in
                        ["row_2.6", "row_2.7", "other_spontaneous", "prepared"]))
    out("")

    # point estimates and the rule-22 check against results/07_ab.csv at AB_COMMIT
    ref = pd.read_csv(io.StringIO(subprocess.run(["git", "show", f"{AB_COMMIT}:results/07_ab.csv"], cwd=c.ROOT,
                                                 capture_output=True, text=True, check=True).stdout), comment="#")
    ref = ref[ref.set.str.startswith("combined") & ref.label_version.isin(["v1", "v0.2"])]
    out(f"## a, b, a − b (check: results/07_ab.csv at commit {AB_COMMIT}, before run 2)", "",
        "| version | spontaneous strata | a | b | a − b | 07_ab.csv a / b / a − b | equal to 4 decimals |",
        "|---|---|---|---|---|---|---|")
    point = {}
    for ver in ["v1", "v0.2"]:
        ys, N = sets[ver]
        for sp, hs in SPONT.items():
            a, b = ab(ys, N, hs)
            point[(ver, sp)] = (a, b)
            rr = ref[(ref.label_version == ver) & (ref.spontaneous_strata == sp)].iloc[0]
            eq = all(abs(round(x, 4) - y) < 1e-9 for x, y in [(a, rr.a), (b, rr.b), (a - b, rr.a_minus_b)])
            out(f"| {ver} | {sp} | {a:.4f} | {b:.4f} | {a - b:.4f} | {rr.a:.4f} / {rr.b:.4f} / {rr.a_minus_b:.4f} | {eq} |")
    out("", "The correction uses v1 (plan.md amendment of 2 Dec 2026); v0.2 is shown as pre-registered.", "")

    # regressions on the observed data
    d_all = c.add_terms(c.model_sample(ana, lambda *s: None, "B"))
    d_27 = d_all[d_all.cb_key != "2.7"]
    cols = c.usable(d_all, MAIN)
    cols27 = c.usable(d_27, MAIN)
    assert cols == cols27 == MAIN
    j = MAIN.index("late_x_prep")

    def fits(d):
        X = d[MAIN].to_numpy()
        pz = c.poisson_fe(d.markers.to_numpy(), X, np.log(d.n_tokens.to_numpy()), d.gid.to_numpy())
        ol = c.ols_fe(d.rate.to_numpy(), X, d.gid.to_numpy())
        return pz["beta"][j], ol["beta"][j]

    d_all = d_all.assign(gid=d_all.speaker_id)
    d_27 = d_27.assign(gid=d_27.speaker_id)
    obs = {"all": fits(d_all), "w/o 2.7": fits(d_27)}
    out(f"Model samples: main B N = {len(d_all)}, G = {d_all.speaker_id.nunique()}; without row 2.7 N = {len(d_27)}, "
        f"G = {d_27.speaker_id.nunique()} (same filters as results/33 and the row-2.7 model there).", "")

    # bootstrap
    rng = np.random.default_rng(c.SEED)
    deps = np.array(sorted(d_all.speaker_id.unique()))
    by_dep_all = {k: g for k, g in d_all.groupby("speaker_id")}
    by_dep_27 = {k: g for k, g in d_27.groupby("speaker_id")}
    ys1, N1_ = sets["v1"]
    draws = []
    fails = 0
    for r in range(R):
        pick = rng.choice(deps, size=len(deps), replace=True)
        ysb = {h: (rng.choice(v, size=len(v), replace=True) if len(v) else v) for h, v in ys1.items()}
        try:
            parts_a, parts_b = [], []
            for i, k in enumerate(pick):
                parts_a.append(by_dep_all[k].assign(gid=i))
                if k in by_dep_27:
                    parts_b.append(by_dep_27[k].assign(gid=i))
            fa, fb = fits(pd.concat(parts_a)), fits(pd.concat(parts_b))
        except np.linalg.LinAlgError:
            fails += 1
            continue
        a3, b3 = ab(ysb, N1_, SPONT["all three"])
        a2, b2 = ab(ysb, N1_, SPONT["without row 2.7"])
        draws.append({"pois_all": fa[0], "add_all": fa[1], "pois_27": fb[0], "add_27": fb[1],
                      "amb_all": a3 - b3, "amb_27": a2 - b2})
    B = pd.DataFrame(draws)
    out(f"## Bootstrap: {R} draws, seed {c.SEED}; draws with a singular fit (skipped and counted): {fails}; used: "
        f"{len(B)}", "")
    rows = []
    for lab_, key, sp in [("main test, B", "all", "all three"), ("main test, B without row 2.7", "27", "without row 2.7")]:
        a, b = point[("v1", sp)]
        amb = a - b
        bp, ba = obs["all" if key == "all" else "w/o 2.7"]
        amb_d = B[f"amb_{key}"]
        n_le0 = int((amb_d <= 0).sum())
        unbounded = n_le0 > 0.025 * len(B)
        for scale, est, dist in [
            ("Poisson, exp(b) − 1 (%)", 100 * (np.exp(bp) - 1), 100 * (np.exp(B[f"pois_{key}"]) - 1)),
            ("additive, per 1,000 tokens", ba, B[f"add_{key}"])]:
            corr = est / amb
            corr_d = dist / amb_d
            lo_u, hi_u = np.quantile(dist, [0.025, 0.975])
            lo_c, hi_c = np.quantile(corr_d, [0.025, 0.975])
            rows.append({"model": lab_, "scale": scale, "a": a, "b": b, "a_minus_b": amb, "observed": est,
                         "observed_boot95_lo": lo_u, "observed_boot95_hi": hi_u, "corrected": corr,
                         "corrected_boot95_lo": np.nan if unbounded else lo_c,
                         "corrected_boot95_hi": np.nan if unbounded else hi_c,
                         "draws_a_minus_b_le_0": n_le0, "draws_used": len(B), "interval": "unbounded" if unbounded
                         else "bounded"})
    out("| model | scale | a − b (v1) | observed | bootstrap 95% (observed) | corrected | bootstrap 95% (corrected) "
        "| draws a − b ≤ 0 |", "|---|---|---|---|---|---|---|---|")
    for r in rows:
        ci = ("unbounded" if r["interval"] == "unbounded" else
              f"{r['corrected_boot95_lo']:+.2f} to {r['corrected_boot95_hi']:+.2f}")
        out(f"| {r['model']} | {r['scale']} | {r['a_minus_b']:.4f} | {r['observed']:+.2f} | "
            f"{r['observed_boot95_lo']:+.2f} to {r['observed_boot95_hi']:+.2f} | {r['corrected']:+.2f} | {ci} | "
            f"{r['draws_a_minus_b_le_0']} / {r['draws_used']} |")
    out("")
    for r in rows:
        if r["scale"].startswith("Poisson") and r["interval"] == "bounded":
            out(f"- {r['model']}, Poisson corrected: {r['corrected']:+.1f}% (bootstrap 95% "
                f"{r['corrected_boot95_lo']:+.1f}% to {r['corrected_boot95_hi']:+.1f}%). Against 8%: "
                f"{c.verdict(r['corrected_boot95_lo'], r['corrected_boot95_hi'])}.")
    out("", "Assumptions (plan.md): (1) the rule's errors are unrelated to the marker words; (2) any LLM effect is "
        "only in truly prepared speeches; (3) for Poisson the correction holds only approximately (small effect, "
        "similar baseline marker rates in truly prepared and other speeches). a and b come from derivation-half "
        "pre-period speeches and are applied to test-half speeches of all periods: this assumes the rule's error "
        "rates are the same in the test half and after 2022 (not testable here). The percentile interval of the "
        "corrected value includes every draw (none is dropped for a − b ≤ 0 unless the count above exceeds 2.5%).")
    pd.DataFrame(rows).to_csv(c.RESULTS / "38_run2_correction.csv", index=False)
    body = (c.RESULTS / "38_run2_correction.csv").read_text()
    (c.RESULTS / "38_run2_correction.csv").write_text(c.header(SCRIPT) + "\n" + body)
    out.write(c.RESULTS / "38_run2_correction.md")


if __name__ == "__main__":
    main()
