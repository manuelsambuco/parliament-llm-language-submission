<!-- tool: Claude Code on the web (CLI 2.1.337); model: claude-opus-5-5 (configured and last served, per get_session; effort high); script: src/32_run2_descriptive.py; run 2 (blind to run 1) -->

# Run 2, stage 1: descriptive rise of the marker rate

Language measure only: the rate of the 50 frozen marker words. Not a measure of AI use.

## Sample

- Start: speeches in the analysis file (both halves): 12436 (796 deputies)
- Filter: test half (plan.md Measure; the derivation half chose the markers): 12436 -> 6471 speeches (396 deputies)
- Filter: main sample B (plan.md Data): 6471 -> 2197 speeches (57 deputies)
- Filter: speech_type in prepared/spontaneous (procedural and other.unclear excluded, plan.md Test): 2197 -> 1687 speeches (57 deputies)
- Filter: deputies with zero marker words in all kept speeches (fixed effect not identified): 1687 -> 1687 speeches (57 deputies)

## Model

Poisson, deputy fixed effects, offset log(n_tokens); N = 1687 speeches, G = 57 deputies (clusters); converged: True in 5 Newton steps.

| term | coefficient (log) | SE | exp(b) − 1 | 95% CI of exp(b) − 1 |
|---|---|---|---|---|
| ramp | +0.0142 | 0.0299 | +1.4% | -4.3% to +7.5% |
| late | +0.2017 | 0.0389 | +22.3% | +13.4% to +32.0% |
| side_opp | +0.1147 | 0.0345 | +12.2% | +4.8% to +20.0% |
| side_unk | +0.0332 | 0.0735 | +3.4% | -10.5% to +19.4% |

**Descriptive number: the marker rate in late is +22.3% relative to pre (95% CI +13.4% to +32.0%), within the same deputies, holding side fixed.** Ramp: +1.4% (95% CI -4.3% to +7.5%).

Reading: the markers were chosen because their use rose in late in the derivation half, and the two halves share the calendar, so a rise here is expected by construction (plan.md, Measure, Limit). It says how much the marker vocabulary rose, not why; it is not evidence of LLM use.

## Checks

- Same model with statsmodels GLM and explicit deputy dummies: max |coef difference| = 1.13e-14; max |SE difference| (same CRV1 G/(G-1)) = 5.13e-16.
- Sensitivity, statsmodels' default cluster SE (G/(G-1) x (N-1)/(N-K), K counting the deputy dummies): SE of late = 0.0396 (main: 0.0389).
