<!-- tool: Claude Code on the web (CLI 2.1.337); model: claude-opus-5-5 (configured and last served, per get_session; effort high); script: src/34_run2_event_study.py; run 2 (blind to run 1) -->

# Run 2, stage 3: event study (when does the gap appear?)

Marker vocabulary only; not a measure of AI use.

## Sample

- Start: speeches in the analysis file (both halves): 12436 (796 deputies)
- Filter: test half (plan.md Measure; the derivation half chose the markers): 12436 -> 6471 speeches (396 deputies)
- Filter: main sample B (plan.md Data): 6471 -> 2197 speeches (57 deputies)
- Filter: speech_type in prepared/spontaneous (procedural and other.unclear excluded, plan.md Test): 2197 -> 1687 speeches (57 deputies)
- Filter: deputies with zero marker words in all kept speeches (fixed effect not identified): 1687 -> 1687 speeches (57 deputies)

Speeches per half-year and type, and deputies with both types in the half-year:

| half-year | prepared | spontaneous | deputies with both types |
|---|---|---|---|
| 2019H1 | 53 | 71 | 11 |
| 2019H2 | 61 | 28 | 10 |
| 2020H1 | 51 | 59 | 17 |
| 2020H2 | 90 | 12 | 6 |
| 2021H1 | 55 | 55 | 8 |
| 2021H2 | 60 | 24 | 9 |
| 2022H1 | 70 | 27 | 13 |
| 2022H2 | 46 | 12 | 5 |
| 2023H1 | 117 | 48 | 23 |
| 2023H2 | 59 | 46 | 11 |
| 2024H1 | 47 | 20 | 11 |
| 2024H2 | 95 | 76 | 15 |
| 2025H1 | 63 | 61 | 12 |
| 2025H2 | 81 | 35 | 11 |
| 2026H1 | 81 | 27 | 7 |
| 2026H2 | 42 | 15 | 6 |

N = 1687, G = 57; converged: True; equal to statsmodels GLM with dummies (difference < 1e-6). Reference half-year: 2022H1 (plan.md).

## Coefficients (exp(b) − 1, 95% CI)

Level = change of the spontaneous-speech rate relative to 2022H1. Interaction = change of the prepared-minus-spontaneous gap (log scale) relative to 2022H1.

| half-year | period | level | 95% CI | prepared × half-year | 95% CI |
|---|---|---|---|---|---|
| 2019H1 | pre | -15.0% | -29.1% to +1.8% | +10.3% | -8.4% to +32.7% |
| 2019H2 | pre | -19.2% | -37.8% to +5.0% | +25.1% | -4.7% to +64.3% |
| 2020H1 | pre | -12.2% | -28.0% to +7.2% | +3.9% | -18.8% to +32.9% |
| 2020H2 | pre | -12.0% | -35.5% to +20.2% | +14.0% | -15.9% to +54.4% |
| 2021H1 | pre | -17.2% | -32.8% to +1.8% | -4.2% | -24.0% to +20.8% |
| 2021H2 | pre | -24.9% | -39.0% to -7.4% | +23.7% | -2.2% to +56.4% |
| 2022H1 | pre | reference | | reference | |
| 2022H2 | pre | -1.1% | -23.6% to +28.1% | +3.5% | -22.6% to +38.5% |
| 2023H1 | ramp | -22.9% | -37.5% to -4.8% | +13.2% | -9.6% to +41.8% |
| 2023H2 | ramp | -3.5% | -21.4% to +18.6% | +6.7% | -12.9% to +30.7% |
| 2024H1 | ramp | -9.2% | -26.8% to +12.6% | +6.8% | -16.8% to +37.0% |
| 2024H2 | ramp | -2.1% | -19.1% to +18.5% | +9.0% | -10.8% to +33.2% |
| 2025H1 | late | -8.0% | -24.2% to +11.7% | +27.9% | +4.7% to +56.1% |
| 2025H2 | late | +24.1% | -2.1% to +57.3% | +2.1% | -19.3% to +29.1% |
| 2026H1 | late | -8.6% | -27.7% to +15.6% | +21.0% | -10.5% to +63.6% |
| 2026H2 | late | +4.3% | -19.1% to +34.5% | +20.6% | -8.5% to +59.0% |

prepared (gap in 2022H1): -14.6% (95% CI -26.0% to -1.4%).

## Pre-trend check

- Joint Wald test that the 7 pre-period interactions are all 0 (clustered covariance): chi2 = 12.47, df = 7, p = 0.086. Individual pre interactions with a 95% CI excluding 0: 0 of 7.
- Linear trend of the gap over the 8 pre half-years (OLS, equal weights, 2022H1 fixed at 0): slope -0.0145 per half-year (log scale; 95% CI -0.0473 to +0.0184).
- Projected gap change at the late half-years (mean of 2025H1, 2025H2, 2026H1, 2026H2): -5.6% (95% CI -30.0% to +27.2%).
- Observed mean late interaction: +17.5% (95% CI -0.9% to +39.2%).
- Late minus projection: +24.5% (95% CI -12.8% to +77.7%). All CIs from the clustered covariance of the event-study coefficients (delta method, linear).

- Added by run 2 (not in plan.md), because the gap in the reference half-year is lower than in 6 of the 7 other pre half-years (all 7 pre interactions but one are positive; prepared above): mean interaction over all 8 pre half-years (2022H1 = 0 included) +9.1% (95% CI -4.1% to +24.0%); mean late minus mean pre: +7.7% (95% CI -3.8% to +20.6%). This compares late with the whole pre period, as the main test does, with equal weight per half-year.

Reading: the event study is descriptive about timing; with 18 deputies identifying the gap and few spontaneous speeches in some half-years, single half-year interactions are imprecise.

Figure: results/34_run2_event_study.png (tool and model line printed in the figure).
