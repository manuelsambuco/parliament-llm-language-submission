# tool: Claude Code on the web (CLI 2.1.336); model: claude-opus-5-5 (configured and last served, per get_session; effort high); script: src/23_stage2_main_test.py
Run 1, stage 2: main test (headline), late x prepared, test half. We measure language, not AI use.
Read results/12_analysis_test_half.csv: 3320 rows

## 1. Main sample B: the headline
[main sample B] main_B = 1 (plan.md Data, amendment of 3 Dec 2026): 3320 -> 2197 speeches; deputies 93 -> 57
[model sample] filter speech_type prepared or spontaneous (procedural and other.unclear excluded, plan.md Test): 2197 -> 1687 speeches
[model sample] filter deputies with zero marker words in all their kept speeches (FE not identified): 0 deputies; 1687 -> 1687 speeches; deputies left 57

| period | prepared: speeches / deputies | spontaneous: speeches / deputies |
|---|---|---|
| pre | 486 / 56 | 288 / 40 |
| ramp | 318 / 53 | 190 / 34 |
| late | 267 / 55 | 138 / 22 |
Deputies with both types in both pre and late (identify late x prepared within deputy): 18 of 57; deputies with a single speech type (kept): 9

Model: N = 1687 speeches, G = 57 deputies = clusters, K = 64 (7 non-FE + 57 deputy dummies); design full rank: True; converged: True (5 IRLS iterations); manual statsmodels-default SE = statsmodels' own (rel. diff < 1e-6): True
| term | b (log scale) | SE, G/(G-1) | exp(b) - 1 | 95% CI (z) | p (z) | SE, fixest-style |
|---|---|---|---|---|---|---|
| late | 0.1707 | 0.0594 | 18.6% | 5.6% to 33.3% | 0.0040 | 0.0595 |
| ramp | 0.0621 | 0.0436 | 6.4% | -2.3% to 15.9% | 0.1540 | 0.0437 |
| prepared | -0.0410 | 0.0337 | -4.0% | -10.1% to 2.5% | 0.2233 | 0.0337 |
| late_x_prepared | 0.0407 | 0.0584 | 4.2% | -7.1% to 16.8% | 0.4852 | 0.0585 |
| ramp_x_prepared | -0.0590 | 0.0472 | -5.7% | -14.1% to 3.4% | 0.2108 | 0.0473 |
| side_opposition | 0.1042 | 0.0349 | 11.0% | 3.6% to 18.8% | 0.0028 | 0.0350 |
| side_unknown | 0.0279 | 0.0754 | 2.8% | -11.3% to 19.2% | 0.7109 | 0.0755 |

late x prepared: exp(b) - 1 = 4.2%; 95% CI (z, G/(G-1)) -7.1% to 16.8%, p = 0.4852; 95% CI (t(56), G/(G-1)) -7.3% to 17.1%, p = 0.4881; R-fixest-style (SE 0.0585, t(56)) -7.4% to 17.1%.

Headline positions (main sample B):
- Point estimate 4.2%; 95% CI (z) -7.1% to 16.8%; CI includes 0: True; CI includes 8%: True: inconclusive per plan.md power update (the data neither reject nor confirm the falsifier).
- 95% CI (z) -7.1% to 16.8%: includes 0: True; includes 8%: True; entirely above 8%: False; entirely below 8%: False; entirely below 0: False.
- CI width compared with plan.md's power statements: half-width on the log scale 0.1144 (SE x 1.96); B MDE (derivation-half proxy) 26.1%; proxy upper CI bound for a zero estimate 17.6%; on this test-half SE, exp(1.96 x SE) - 1 = 12.1% and exp(2.8 x SE) - 1 = 17.8%.

## 2. Main sample B without codebook row 2.7 (codebook.md point 3)
[main sample B] main_B = 1 (plan.md Data, amendment of 3 Dec 2026): 3320 -> 2197 speeches; deputies 93 -> 57
[without row 2.7] drop speeches labelled by codebook row 2.7 (codebook.md point 3): 2197 -> 1976 speeches
[model sample] filter speech_type prepared or spontaneous (procedural and other.unclear excluded, plan.md Test): 1976 -> 1466 speeches
[model sample] filter deputies with zero marker words in all their kept speeches (FE not identified): 0 deputies; 1466 -> 1466 speeches; deputies left 57

| period | prepared: speeches / deputies | spontaneous: speeches / deputies |
|---|---|---|
| pre | 486 / 56 | 177 / 32 |
| ramp | 318 / 53 | 108 / 29 |
| late | 267 / 55 | 110 / 22 |
Deputies with both types in both pre and late (identify late x prepared within deputy): 12 of 57; deputies with a single speech type (kept): 11

Model: N = 1466 speeches, G = 57 deputies = clusters, K = 64 (7 non-FE + 57 deputy dummies); design full rank: True; converged: True (6 IRLS iterations); manual statsmodels-default SE = statsmodels' own (rel. diff < 1e-6): True
| term | b (log scale) | SE, G/(G-1) | exp(b) - 1 | 95% CI (z) | p (z) | SE, fixest-style |
|---|---|---|---|---|---|---|
| late | 0.2253 | 0.0695 | 25.3% | 9.3% to 43.6% | 0.0012 | 0.0697 |
| ramp | 0.1511 | 0.0573 | 16.3% | 3.9% to 30.1% | 0.0084 | 0.0575 |
| prepared | 0.0116 | 0.0413 | 1.2% | -6.7% to 9.7% | 0.7788 | 0.0414 |
| late_x_prepared | -0.0100 | 0.0682 | -1.0% | -13.4% to 13.2% | 0.8828 | 0.0683 |
| ramp_x_prepared | -0.1430 | 0.0544 | -13.3% | -22.1% to -3.6% | 0.0085 | 0.0545 |
| side_opposition | 0.1030 | 0.0356 | 10.8% | 3.4% to 18.9% | 0.0038 | 0.0357 |
| side_unknown | 0.0172 | 0.0887 | 1.7% | -14.5% to 21.1% | 0.8458 | 0.0889 |

late x prepared: exp(b) - 1 = -1.0%; 95% CI (z, G/(G-1)) -13.4% to 13.2%, p = 0.8828; 95% CI (t(56), G/(G-1)) -13.6% to 13.5%, p = 0.8834; R-fixest-style (SE 0.0683, t(56)) -13.7% to 13.5%.

Positions (B without row 2.7):
- Point estimate -1.0%; 95% CI (z) -13.4% to 13.2%; CI includes 0: True; CI includes 8%: True: inconclusive per plan.md power update (the data neither reject nor confirm the falsifier).
- 95% CI (z) -13.4% to 13.2%: includes 0: True; includes 8%: True; entirely above 8%: False; entirely below 8%: False; entirely below 0: False.
- CI width compared with plan.md's power statements: half-width on the log scale 0.1336 (SE x 1.96); B MDE (derivation-half proxy) 26.1%; proxy upper CI bound for a zero estimate 17.6%; on this test-half SE, exp(1.96 x SE) - 1 = 14.3% and exp(2.8 x SE) - 1 = 21.0%.

## 3. Main sample A (literal definition): SENSITIVITY ONLY; the result on B counts (plan.md Data amendment)
[main sample A] all rows (literal definition, sensitivity analysis only): 3320 -> 3320 speeches; deputies 93 -> 93
[model sample] filter speech_type prepared or spontaneous (procedural and other.unclear excluded, plan.md Test): 3320 -> 2595 speeches
[model sample] filter deputies with zero marker words in all their kept speeches (FE not identified): 0 deputies; 2595 -> 2595 speeches; deputies left 93

| period | prepared: speeches / deputies | spontaneous: speeches / deputies |
|---|---|---|
| pre | 524 / 89 | 288 / 40 |
| ramp | 613 / 89 | 404 / 59 |
| late | 475 / 90 | 291 / 45 |
Deputies with both types in both pre and late (identify late x prepared within deputy): 18 of 93; deputies with a single speech type (kept): 17

Model: N = 2595 speeches, G = 93 deputies = clusters, K = 100 (7 non-FE + 93 deputy dummies); design full rank: True; converged: True (5 IRLS iterations); manual statsmodels-default SE = statsmodels' own (rel. diff < 1e-6): True
| term | b (log scale) | SE, G/(G-1) | exp(b) - 1 | 95% CI (z) | p (z) | SE, fixest-style |
|---|---|---|---|---|---|---|
| late | 0.1990 | 0.0496 | 22.0% | 10.7% to 34.5% | 0.0001 | 0.0497 |
| ramp | 0.0457 | 0.0404 | 4.7% | -3.3% to 13.3% | 0.2581 | 0.0405 |
| prepared | -0.0396 | 0.0331 | -3.9% | -9.9% to 2.6% | 0.2310 | 0.0331 |
| late_x_prepared | -0.0008 | 0.0486 | -0.1% | -9.2% to 9.9% | 0.9862 | 0.0486 |
| ramp_x_prepared | -0.0400 | 0.0410 | -3.9% | -11.3% to 4.1% | 0.3291 | 0.0410 |
| side_opposition | 0.1019 | 0.0342 | 10.7% | 3.5% to 18.4% | 0.0029 | 0.0343 |
| side_unknown | 0.0231 | 0.0751 | 2.3% | -11.7% to 18.6% | 0.7586 | 0.0751 |

late x prepared: exp(b) - 1 = -0.1%; 95% CI (z, G/(G-1)) -9.2% to 9.9%, p = 0.9862; 95% CI (t(92), G/(G-1)) -9.3% to 10.0%, p = 0.9862; R-fixest-style (SE 0.0486, t(92)) -9.3% to 10.0%.

Positions (A, sensitivity only):
- Point estimate -0.1%; 95% CI (z) -9.2% to 9.9%; CI includes 0: True; CI includes 8%: True: inconclusive per plan.md power update (the data neither reject nor confirm the falsifier).
- 95% CI (z) -9.2% to 9.9%: includes 0: True; includes 8%: True; entirely above 8%: False; entirely below 8%: False; entirely below 0: False.
- CI width compared with plan.md's power statements: half-width on the log scale 0.0952 (SE x 1.96); B MDE (derivation-half proxy) 26.1%; proxy upper CI bound for a zero estimate 17.6%; on this test-half SE, exp(1.96 x SE) - 1 = 10.0% and exp(2.8 x SE) - 1 = 14.6%.

## Summary
| model | role | exp(b) - 1 of late x prepared | 95% CI (z) |
|---|---|---|---|
| B | headline | 4.2% | -7.1% to 16.8% |
| B without row 2.7 | codebook point 3 | -1.0% | -13.4% to 13.2% |
| A | sensitivity only | -0.1% | -9.2% to 9.9% |

## Limit: side unknown (Manuel: no new model; reported as a limit)
- Speeches with side unknown (model sample): 106 of 1687; by period {'pre': 81, 'ramp': 5, 'late': 20}.
- Deputies with >= 1 unknown speech: 13; with unknown speeches only in pre: 7; with every pre speech unknown: 1.
- With deputy fixed effects, for a deputy whose unknown speeches are all in pre the unknown dummy partly coincides with that deputy's pre period, so it can absorb part of the pre level and shift the period terms. The design is full rank; the effect on late x prepared was not computed (no model without unknown-side speeches was run).

## Limits stated in plan.md that apply here
- Few deputies carry the within-deputy contrast (counts above), so the clustered SE may be too small; the permutation of the prepared label within deputy (stage 4) does not rely on it.
- Rule labels are imperfect (a - b = 0.39, results/07_ab.csv); the observed gap is diluted (stage 7).

Choices plan.md does not cover (listed for Manuel)
- Estimator and SE as src/19 / src/20: statsmodels GLM Poisson with one dummy per deputy, no global intercept; CRV1 clustered by deputy, G/(G-1) (main, Manuel's choice); fixest-style G/(G-1)(N-1)/(N-K_nonFE) shown; 95% CI with z = 1.96 (main) and with t(G-1) next to it (Manuel, for the R recompute; R fixest uses t(G-1) for clustered SE by default).
- side unknown as its own dummy (reference majority); deputies with zero markers in all their kept speeches dropped (FE not identified), counted; deputies with a single type or a single period kept (they inform the other coefficients), counted.
- Without row 2.7: the speeches with row27 = 1 are dropped before the zero-marker filter; the rest of the model is unchanged.
- Positions are read from the CI only (does it include 0, does it include 8%), never from the point estimate alone; 'inconclusive' when the CI includes both, per plan.md power update. Text corrected on 3 Dec 2026 without re-running the models (Manuel): the first version compared the point estimate with the falsifier and the threshold (mistakes.md).
