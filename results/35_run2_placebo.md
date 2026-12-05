<!-- tool: Claude Code on the web (CLI 2.1.337); model: claude-opus-5-5 (configured and last served, per get_session; effort high); script: src/35_run2_placebo.py; run 2 (blind to run 1) -->

# Run 2, stage 4: placebos

Marker vocabulary only; not a measure of AI use.

## Fake launch dates (pre-period data only)

### Fake date 2019-11-30

- Start: speeches in the analysis file (both halves): 12436 (796 deputies)
- Filter: test half (plan.md Measure; the derivation half chose the markers): 12436 -> 6471 speeches (396 deputies)
- Filter: main sample B (plan.md Data): 6471 -> 2197 speeches (57 deputies)
- Filter: speech_type in prepared/spontaneous (procedural and other.unclear excluded, plan.md Test): 2197 -> 1687 speeches (57 deputies)
- Filter: period in pre: 1687 -> 774 speeches (57 deputies)
- Filter: deputies with zero marker words in all kept speeches (fixed effect not identified): 774 -> 774 speeches (57 deputies)

Speeches before / after the fake date: 179 / 595; N = 774, G = 57; deputies with both types before and after: 12; converged: True.

| term | coefficient (log) | SE | exp(b) − 1 | 95% CI of exp(b) − 1 |
|---|---|---|---|---|
| post | +0.0573 | 0.0588 | +5.9% | -5.6% to +18.8% |
| prep | -0.0078 | 0.0584 | -0.8% | -11.5% to +11.3% |
| post_x_prep | -0.0416 | 0.0588 | -4.1% | -14.5% to +7.6% |
| side_opp | +0.0876 | 0.0426 | +9.2% | +0.4% to +18.7% |
| side_unk | +0.1133 | 0.0617 | +12.0% | -0.8% to +26.4% |

post x prepared at 2019-11-30: -4.1% (95% CI -14.5% to +7.6%).

### Fake date 2020-11-30

- Start: speeches in the analysis file (both halves): 12436 (796 deputies)
- Filter: test half (plan.md Measure; the derivation half chose the markers): 12436 -> 6471 speeches (396 deputies)
- Filter: main sample B (plan.md Data): 6471 -> 2197 speeches (57 deputies)
- Filter: speech_type in prepared/spontaneous (procedural and other.unclear excluded, plan.md Test): 2197 -> 1687 speeches (57 deputies)
- Filter: period in pre: 1687 -> 774 speeches (57 deputies)
- Filter: deputies with zero marker words in all kept speeches (fixed effect not identified): 774 -> 774 speeches (57 deputies)

Speeches before / after the fake date: 410 / 364; N = 774, G = 57; deputies with both types before and after: 18; converged: True.

| term | coefficient (log) | SE | exp(b) − 1 | 95% CI of exp(b) − 1 |
|---|---|---|---|---|
| post | +0.0049 | 0.0651 | +0.5% | -11.5% to +14.2% |
| prep | -0.0365 | 0.0506 | -3.6% | -12.7% to +6.5% |
| post_x_prep | -0.0017 | 0.0642 | -0.2% | -12.0% to +13.2% |
| side_opp | +0.0752 | 0.0454 | +7.8% | -1.4% to +17.9% |
| side_unk | +0.0998 | 0.0574 | +10.5% | -1.3% to +23.7% |

post x prepared at 2020-11-30: -0.2% (95% CI -12.0% to +13.2%).

Note: the markers were selected on their rise from pre to late in the derivation half, not on any change inside pre, so these placebos test for gaps that appear without ChatGPT; the 2019 date sits close to the Conte I → Conte II switch (5 Sep 2019) and the 2020 window includes the switch to Draghi (13 Feb 2021).

## Permutation of the prepared label within deputy

- Start: speeches in the analysis file (both halves): 12436 (796 deputies)
- Filter: test half (plan.md Measure; the derivation half chose the markers): 12436 -> 6471 speeches (396 deputies)
- Filter: main sample B (plan.md Data): 6471 -> 2197 speeches (57 deputies)
- Filter: speech_type in prepared/spontaneous (procedural and other.unclear excluded, plan.md Test): 2197 -> 1687 speeches (57 deputies)
- Filter: deputies with zero marker words in all kept speeches (fixed effect not identified): 1687 -> 1687 speeches (57 deputies)

Draws: 2000, seed 20595; refits converged: 2000 of 2000.
Observed late x prepared (log scale): +0.0407 (exp − 1 = +4.2%).
Permutation distribution: mean +0.0080, SD 0.0511, 2.5th-97.5th percentile -0.0921 to +0.1071.
Share of permuted values below the observed one: 0.737.
p two-sided = (1 + #|perm| >= |obs|) / (1 + R) = 0.4268; p one-sided (perm >= obs) = 0.2634.

Reading: the permutation keeps each deputy's numbers of prepared and spontaneous speeches but breaks the link between label and period; it does not rely on the clustered SE (plan.md Power). It tests a stronger null than 'no extra rise in prepared' (labels also differ in level), so it is a check, not the test.

## Summary

| placebo | estimate | 95% CI / p |
|---|---|---|
| fake date 2019-11-30, post × prepared | -4.1% | -14.5% to +7.6% |
| fake date 2020-11-30, post × prepared | -0.2% | -12.0% to +13.2% |
| permutation of prepared within deputy, late × prepared | +4.2% | p two-sided 0.427 |
