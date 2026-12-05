"""Run 2, stage 1: descriptive number (plan.md Test; questions.md Q3).

Poisson regression of the marker count, offset log(n_tokens), on ramp and late dummies (pre = reference), side
(majority = reference; opposition; unknown), deputy fixed effects; SE clustered by deputy (CRV1, G/(G-1)).
Test half, main sample B, prepared and spontaneous speeches. It says how much the marker rate rose, not why.
Output: results/32_run2_descriptive.md
"""

import importlib
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
c = importlib.import_module("30_run2_common")
SCRIPT = "src/32_run2_descriptive.py"


def main():
    out = c.Report(SCRIPT)
    out("# Run 2, stage 1: descriptive rise of the marker rate", "",
        "Language measure only: the rate of the 50 frozen marker words. Not a measure of AI use.", "")
    out("## Sample", "")
    d = c.add_terms(c.model_sample(c.load_analysis(), out, "B"))
    cols = c.usable(d, ["ramp", "late", "side_opp", "side_unk"], out)
    fit = c.fit_poisson(d, cols)
    sm = c.poisson_fe_statsmodels(d.markers, d[cols].to_numpy(), np.log(d.n_tokens), d.speaker_id)
    out("", "## Model", "",
        f"Poisson, deputy fixed effects, offset log(n_tokens); N = {fit['N']} speeches, G = {fit['G']} deputies "
        f"(clusters); converged: {fit['converged']} in {fit['iterations']} Newton steps.", "")
    out(*c.md_prop(c.coef_table(fit, cols)))
    rows = c.coef_table(fit, cols)
    late = rows[cols.index("late")]
    out("", f"**Descriptive number: the marker rate in late is {late['pct']:+.1f}% relative to pre "
        f"(95% CI {late['pct_lo']:+.1f}% to {late['pct_hi']:+.1f}%), within the same deputies, holding side "
        f"fixed.** Ramp: {rows[cols.index('ramp')]['pct']:+.1f}% (95% CI {rows[cols.index('ramp')]['pct_lo']:+.1f}% "
        f"to {rows[cols.index('ramp')]['pct_hi']:+.1f}%).", "")
    out("Reading: the markers were chosen because their use rose in late in the derivation half, and the two halves "
        "share the calendar, so a rise here is expected by construction (plan.md, Measure, Limit). It says how much "
        "the marker vocabulary rose, not why; it is not evidence of LLM use.", "")
    db = np.max(np.abs(fit["beta"] - sm["beta"]))
    dse = np.max(np.abs(np.sqrt(np.diag(fit["V"])) - np.sqrt(np.diag(sm["V"]))))
    out("## Checks", "",
        f"- Same model with statsmodels GLM and explicit deputy dummies: max |coef difference| = {db:.2e}; "
        f"max |SE difference| (same CRV1 G/(G-1)) = {dse:.2e}.",
        f"- Sensitivity, statsmodels' default cluster SE (G/(G-1) x (N-1)/(N-K), K counting the deputy dummies): "
        f"SE of late = {np.sqrt(sm['V_sm_default'][cols.index('late'), cols.index('late')]):.4f} "
        f"(main: {late['se_log']:.4f}).")
    assert db < 1e-6 and dse < 1e-6
    out.write(c.RESULTS / "32_run2_descriptive.md")


if __name__ == "__main__":
    main()
