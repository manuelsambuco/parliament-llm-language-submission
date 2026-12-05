<!-- tool: Claude Code on the web (CLI 2.1.337); model: claude-opus-5-5 (configured and last served, per get_session; effort high); script: src/33_run2_main_test.py; run 2 (blind to run 1) -->

# Run 2, stage 2: main test (late × prepared)

The test compares how much the marker rate rose in prepared versus spontaneous speeches of the same deputies. It measures language, not AI use; a gap is consistent with LLM-assisted drafting but also with any drift specific to prepared speech.

### Main: sample B, all prepared and spontaneous speeches

- Start: speeches in the analysis file (both halves): 12436 (796 deputies)
- Filter: test half (plan.md Measure; the derivation half chose the markers): 12436 -> 6471 speeches (396 deputies)
- Filter: main sample B (plan.md Data): 6471 -> 2197 speeches (57 deputies)
- Filter: speech_type in prepared/spontaneous (procedural and other.unclear excluded, plan.md Test): 2197 -> 1687 speeches (57 deputies)
- Filter: deputies with zero marker words in all kept speeches (fixed effect not identified): 1687 -> 1687 speeches (57 deputies)

N = 1687 speeches, G = 57 deputies; deputies with both types in both pre and late: 18; converged: True; statsmodels GLM with dummies gives the same coefficients and SEs (difference < 1e-6).

| term | coefficient (log) | SE | exp(b) − 1 | 95% CI of exp(b) − 1 |
|---|---|---|---|---|
| late | +0.1707 | 0.0594 | +18.6% | +5.6% to +33.3% |
| ramp | +0.0621 | 0.0436 | +6.4% | -2.3% to +15.9% |
| prep | -0.0410 | 0.0337 | -4.0% | -10.1% to +2.5% |
| late_x_prep | +0.0407 | 0.0584 | +4.2% | -7.1% to +16.8% |
| ramp_x_prep | -0.0590 | 0.0472 | -5.7% | -14.1% to +3.4% |
| side_opp | +0.1042 | 0.0349 | +11.0% | +3.6% to +18.8% |
| side_unk | +0.0279 | 0.0754 | +2.8% | -11.3% to +19.2% |

late x prepared: exp(b) − 1 = +4.2%, 95% CI -7.1% to +16.8%. Against the 8% threshold: inconclusive: the CI includes 0 and 8%; gaps from -7.1% to +16.8% are not excluded.
(Sensitivity: statsmodels default cluster SE 0.0595 vs main 0.0584.)

### Sample B without codebook row 2.7 (ordini del giorno; codebook.md point 3)

- Start: speeches in the analysis file (both halves): 12436 (796 deputies)
- Filter: test half (plan.md Measure; the derivation half chose the markers): 12436 -> 6471 speeches (396 deputies)
- Filter: main sample B (plan.md Data): 6471 -> 2197 speeches (57 deputies)
- Filter: speech_type in prepared/spontaneous (procedural and other.unclear excluded, plan.md Test): 2197 -> 1687 speeches (57 deputies)
- Filter: speeches labelled by codebook row 2.7 dropped (codebook.md point 3): 1687 -> 1466 speeches (57 deputies)
- Filter: deputies with zero marker words in all kept speeches (fixed effect not identified): 1466 -> 1466 speeches (57 deputies)

N = 1466 speeches, G = 57 deputies; deputies with both types in both pre and late: 12; converged: True; statsmodels GLM with dummies gives the same coefficients and SEs (difference < 1e-6).

| term | coefficient (log) | SE | exp(b) − 1 | 95% CI of exp(b) − 1 |
|---|---|---|---|---|
| late | +0.2253 | 0.0695 | +25.3% | +9.3% to +43.6% |
| ramp | +0.1511 | 0.0573 | +16.3% | +3.9% to +30.1% |
| prep | +0.0116 | 0.0413 | +1.2% | -6.7% to +9.7% |
| late_x_prep | -0.0100 | 0.0682 | -1.0% | -13.4% to +13.2% |
| ramp_x_prep | -0.1430 | 0.0544 | -13.3% | -22.1% to -3.6% |
| side_opp | +0.1030 | 0.0356 | +10.8% | +3.4% to +18.9% |
| side_unk | +0.0172 | 0.0887 | +1.7% | -14.5% to +21.1% |

late x prepared: exp(b) − 1 = -1.0%, 95% CI -13.4% to +13.2%. Against the 8% threshold: inconclusive: the CI includes 0 and 8%; gaps from -13.4% to +13.2% are not excluded.
(Sensitivity: statsmodels default cluster SE 0.0697 vs main 0.0682.)

### Sensitivity: option A (literal main sample; plan.md Data)

- Start: speeches in the analysis file (both halves): 12436 (796 deputies)
- Filter: test half (plan.md Measure; the derivation half chose the markers): 12436 -> 6471 speeches (396 deputies)
- Filter: main sample A (plan.md Data): 6471 -> 3320 speeches (93 deputies)
- Filter: speech_type in prepared/spontaneous (procedural and other.unclear excluded, plan.md Test): 3320 -> 2595 speeches (93 deputies)
- Filter: deputies with zero marker words in all kept speeches (fixed effect not identified): 2595 -> 2595 speeches (93 deputies)

N = 2595 speeches, G = 93 deputies; deputies with both types in both pre and late: 18; converged: True; statsmodels GLM with dummies gives the same coefficients and SEs (difference < 1e-6).

| term | coefficient (log) | SE | exp(b) − 1 | 95% CI of exp(b) − 1 |
|---|---|---|---|---|
| late | +0.1990 | 0.0496 | +22.0% | +10.7% to +34.5% |
| ramp | +0.0457 | 0.0404 | +4.7% | -3.3% to +13.3% |
| prep | -0.0396 | 0.0331 | -3.9% | -9.9% to +2.6% |
| late_x_prep | -0.0008 | 0.0486 | -0.1% | -9.2% to +9.9% |
| ramp_x_prep | -0.0400 | 0.0410 | -3.9% | -11.3% to +4.1% |
| side_opp | +0.1019 | 0.0342 | +10.7% | +3.5% to +18.4% |
| side_unk | +0.0231 | 0.0751 | +2.3% | -11.7% to +18.6% |

late x prepared: exp(b) − 1 = -0.1%, 95% CI -9.2% to +9.9%. Against the 8% threshold: inconclusive: the CI includes 0 and 8%; gaps from -9.2% to +9.9% are not excluded.
(Sensitivity: statsmodels default cluster SE 0.0495 vs main 0.0486.)

## Summary

| model | late × prepared, exp(b) − 1 | 95% CI | reading against 8% (from the CI) |
|---|---|---|---|
| B (headline) | +4.2% | -7.1% to +16.8% | inconclusive: the CI includes 0 and 8%; gaps from -7.1% to +16.8% are not excluded |
| B without row 2.7 | -1.0% | -13.4% to +13.2% | inconclusive: the CI includes 0 and 8%; gaps from -13.4% to +13.2% are not excluded |
| A (sensitivity) | -0.1% | -9.2% to +9.9% | inconclusive: the CI includes 0 and 8%; gaps from -9.2% to +9.9% are not excluded |

The result on B is the one that counts (plan.md Data). No causal claim: the design compares speech types within deputies over time; it does not observe how any speech was drafted.
