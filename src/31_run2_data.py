"""Run 2, stage 0: analysis file, main sample B (and A for the sensitivity check), counts (questions.md Q1).

Input:  data/derived/speeches.csv (offline rebuild of phase 3: src/04, 05, 07), plan.md (FROZEN markers)
Output: data/derived/run2_analysis.csv (gitignored; one row per speech, both halves, NO text column)
        results/31_run2_data.md
Prints counts only; never prints speech text, names, headings or individual speaker_ids.
"""

import importlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
c = importlib.import_module("30_run2_common")

SCRIPT = "src/31_run2_data.py"


def main():
    out = c.Report(SCRIPT)
    out("# Run 2, stage 0: analysis file and main sample B", "",
        "We measure marker vocabulary in speeches, not AI use. Counts only; no text is printed.", "")
    markers = c.frozen_markers()
    mset = set(markers)
    out(f"Frozen marker words read from plan.md: {len(markers)} (numbered 1..50, all distinct).", "")

    s = pd.read_csv(c.DERIVED / "speeches.csv", dtype=str, keep_default_na=False)
    out("## Data checks (data/README.md rules, run on speeches.csv)", "")
    out(f"- Speeches in speeches.csv: {len(s)}; deputies (speaker_id): {s.speaker_id.nunique()}")
    out(f"- Rule 1, speech_id unique: {s.speech_id.is_unique}")
    n_tok = s.n_tokens.astype(int)
    out(f"- Rule 6, n_tokens >= 150: violations {int((n_tok < 150).sum())}")
    out(f"- Rule 7, role = deputy: violations {int((s.role != 'deputy').sum())}")
    per = np.where(s.sitting_date < "2022-11-30", "pre", np.where(s.sitting_date <= "2024-12-31", "ramp", "late"))
    per = np.where((s.sitting_date >= "2019-01-01") & (s.sitting_date <= "2026-09-30"), per, "outside")
    out(f"- Rule 5, period matches sitting_date (plan.md periods): violations {int((per != s.period).sum())}")
    out(f"- Rule 8, one half per speaker_id: violations "
        f"{int((s.groupby('speaker_id').half.nunique() != 1).sum())}")
    out(f"- Rule 9, speech_type one of four labels: violations "
        f"{int((~s.speech_type.isin(['prepared', 'spontaneous', 'procedural', 'other.unclear'])).sum())}")
    out(f"- side values: " + ", ".join(f"{k} {v}" for k, v in s.side.value_counts().sort_index().items()), "")

    # markers and tokens
    cnt = [c.count_markers(t, mset) for t in s.text]
    s["tok_run2"] = [a for a, _ in cnt]
    s["markers"] = [b for _, b in cnt]
    eq = int((s.tok_run2 == n_tok).sum())
    out(f"- Tokens recounted (regex \\w+ on NFC lower-cased text) equal to n_tokens: {eq} of {len(s)}")
    assert eq == len(s), "token count differs from n_tokens"

    # codebook rows, re-implemented from codebook.md
    rows = [c.codebook_row(a, p, t) for a, p, t in zip(s.agenda_type, s.phase, s.speech_type)]
    s["cb_key"] = [r for r, _ in rows]
    lab = np.array([l for _, l in rows])
    mism = s[lab != s.speech_type.to_numpy()]
    out(f"- Codebook v1 row re-implemented from codebook.md: label equal to speech_type (src/07) for "
        f"{len(s) - len(mism)} of {len(s)} speeches; mismatches: {len(mism)}")
    if len(mism):
        out("  mismatches by row: " + ", ".join(f"{k} {v}" for k, v in mism.cb_key.value_counts().items()))
    assert set(s.loc[s.cb_key == "s1", "speech_type"]) <= {"prepared", "other.unclear"}
    out(f"- Speeches per codebook row (all speeches, both halves): "
        + "; ".join(f"{k} {v}" for k, v in s.cb_key.value_counts().sort_index().items()))
    s["to_verify"] = s.cb_key.isin(c.TO_VERIFY)
    out(f"- Speeches on a '(to verify)' mapping (rows 2.4, 2.10, 2.11, Step 3 end-of-sitting and commemoration; "
        f"Manuel, 4 Dec 2026): {int(s.to_verify.sum())}, of which labelled prepared "
        f"{int((s.to_verify & (s.speech_type == 'prepared')).sum())}", "")

    s["halfyear"] = [c.halfyear(d) for d in s.sitting_date]

    # main samples, computed on the test half (all speech types)
    t = s[s.half == "test"]
    pre18 = set(t.loc[(t.period == "pre") & (t.sitting_date <= c.XVIII_END), "speaker_id"])
    pre_all = set(t.loc[t.period == "pre", "speaker_id"])
    late = set(t.loc[t.period == "late", "speaker_id"])
    B, A = pre18 & late, pre_all & late
    s["in_B"] = s.speaker_id.isin(B) & (s.half == "test")
    s["in_A"] = s.speaker_id.isin(A) & (s.half == "test")
    a_col = set(t.loc[t.in_main_sample == "True", "speaker_id"])
    out("## Main samples (test half)", "")
    out(f"- Test half: {len(t)} speeches, {t.speaker_id.nunique()} deputies.")
    out(f"- Option B (plan.md Data, amendment of 3 Dec 2026): deputies with >= 1 pre speech in the XVIII "
        f"legislature (sitting date <= {c.XVIII_END}) and >= 1 late speech, any type: {len(B)} deputies, "
        f"{int(s.in_B.sum())} speeches (all types).")
    out(f"- Option A (literal: >= 1 speech in pre and in late): {len(A)} deputies, {int(s.in_A.sum())} speeches; "
        f"equal to the in_main_sample column of speeches.csv: {A == a_col}.")
    out(f"- Check against plan.md: A minus B = {len(A - B)} deputies (plan.md: 36); B is a subset of A: {B <= A}.")
    bx = s[s.in_B & (s.period == "pre") & (s.sitting_date > c.XVIII_END)]
    vc = bx.speech_type.value_counts()
    out(f"- Check against plan.md: B pre speeches of the XIX legislature (13 Oct - 29 Nov 2022): {len(bx)} "
        f"(prepared {vc.get('prepared', 0)}, spontaneous {vc.get('spontaneous', 0)}, other types "
        f"{len(bx) - vc.get('prepared', 0) - vc.get('spontaneous', 0)}); plan.md: 27 (24, 0, 3).")
    m = s[s.in_B & s.speech_type.isin(["prepared", "spontaneous"])]
    cells = m.groupby("speaker_id").apply(
        lambda g: {(p, ty) for p, ty in zip(g.period, g.speech_type)}, include_groups=False)
    both = sum(1 for v in cells if {("pre", "prepared"), ("pre", "spontaneous"), ("late", "prepared"),
                                    ("late", "spontaneous")} <= v)
    out(f"- Check against plan.md: B deputies with both types in both pre and late: {both} (plan.md: 18).", "")

    # model sample B and counts
    out("## Model sample, main sample B (filters, rule 2)", "")
    ana = s.drop(columns=["text", "stage_directions", "phase", "paren_label", "role_label", "tok_run2"])
    ana = ana[["speech_id", "sitting_id", "legislature", "sitting_date", "period", "halfyear", "speaker_id",
               "half", "group", "side", "agenda_type", "cb_key", "to_verify", "speech_type", "n_tokens",
               "markers", "in_A", "in_B"]]
    ana.to_csv(c.ANALYSIS_FILE, index=False)
    d = c.model_sample(c.load_analysis(), out, "B")
    out("")
    out("### Speeches and deputies by period and type (model sample B)", "",
        "| period | type | speeches | deputies | tokens | markers | markers per 1,000 tokens (pooled) |",
        "|---|---|---|---|---|---|---|")
    for p in ["pre", "ramp", "late"]:
        for ty in ["prepared", "spontaneous", "both"]:
            x = d[(d.period == p) & ((d.speech_type == ty) | (ty == "both"))]
            out(f"| {p} | {ty} | {len(x)} | {x.speaker_id.nunique()} | {x.n_tokens.sum()} | {x.markers.sum()} | "
                f"{1000 * x.markers.sum() / x.n_tokens.sum():.3f} |")
    out("", "Pooled rates are for reading only; they mix deputies and are not the model estimates.", "")
    pre_d = set(d.loc[d.period == "pre", "speaker_id"])
    late_d = set(d.loc[d.period == "late", "speaker_id"])
    out(f"- Deputies in the model sample: {d.speaker_id.nunique()}; with a kept speech in both pre and late: "
        f"{len(pre_d & late_d)} (Q1).")
    pl = d.groupby("speaker_id").apply(lambda g: {(p, ty) for p, ty in zip(g.period, g.speech_type)},
                                        include_groups=False)
    four = {("pre", "prepared"), ("pre", "spontaneous"), ("late", "prepared"), ("late", "spontaneous")}
    out(f"- Deputies with both types in both pre and late (identify late x prepared within deputy): "
        f"{sum(1 for v in pl if four <= v)}; deputies with a single speech type: "
        f"{int((d.groupby('speaker_id').speech_type.nunique() == 1).sum())}")
    out(f"- side in the model sample: " + ", ".join(f"{k} {v}" for k, v in d.side.value_counts().sort_index().items()))
    out("", "### Speeches and deputies by half-year (model sample B; Q1)", "",
        "| half-year | speeches | prepared | spontaneous | deputies |", "|---|---|---|---|---|")
    for h, x in d.groupby("halfyear"):
        out(f"| {h} | {len(x)} | {(x.speech_type == 'prepared').sum()} | {(x.speech_type == 'spontaneous').sum()} | "
            f"{x.speaker_id.nunique()} |")
    out("", "Half-year bins: by sitting date; 30 Nov - 31 Dec 2022 (ramp) is in 2023H1 (plan.md Test); "
        "2022H2 holds pre sittings only; 2026H2 is Jul-Sep 2026.", "")

    out("## Option A model sample (sensitivity only)", "")
    dA = c.model_sample(c.load_analysis(), out, "A")
    out("")
    out(f"Wrote {c.ANALYSIS_FILE.relative_to(c.ROOT)} ({len(ana)} rows, no text column; gitignored).")
    out.write(c.RESULTS / "31_run2_data.md")


if __name__ == "__main__":
    main()
