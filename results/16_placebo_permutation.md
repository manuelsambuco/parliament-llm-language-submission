# tool: Claude Code on the web (CLI 2.1.336); model: claude-opus-5-5 (configured and last served, per get_session; effort high); script: src/25_stage4_placebo.py
Run 1, stage 4: placebo dates and permutation test (plan.md Test), test half, main sample B. We measure language, not AI use.
Read results/12_analysis_test_half.csv: 3320 rows
[main sample B] main_B = 1 (plan.md Data, amendment of 3 Dec 2026): 3320 -> 2197 speeches; deputies 93 -> 57

## Placebo: fake launch date 30 Nov 2019 (pre speeches only)
[placebo 2019] filter period = pre: 2197 -> 910 speeches; deputies 57 -> 57
[placebo 2019] filter speech_type prepared or spontaneous (procedural and other.unclear excluded, plan.md Test): 910 -> 774 speeches
[placebo 2019] filter deputies with zero marker words in all their kept speeches (FE not identified): 0 deputies; 774 -> 774 speeches; deputies left 57

| fake period | prepared: speeches / deputies | spontaneous: speeches / deputies |
|---|---|---|
| before 30 Nov 2019 | 98 / 37 | 81 / 26 |
| 30 Nov 2019 - 29 Nov 2022 | 388 / 54 | 207 / 29 |
Deputies with both types both before and after the fake date: 12 of 57

Model: N = 774 speeches, G = 57 deputies = clusters, K = 62 (5 non-FE + 57 deputy dummies); design full rank: True; converged: True (6 IRLS iterations); manual statsmodels-default SE = statsmodels' own (rel. diff < 1e-6): True
| term | b (log scale) | SE, G/(G-1) | exp(b) - 1 | 95% CI (z) | p (z) | SE, fixest-style |
|---|---|---|---|---|---|---|
| post | 0.0573 | 0.0588 | 5.9% | -5.6% to 18.8% | 0.3301 | 0.0590 |
| prepared | -0.0078 | 0.0584 | -0.8% | -11.5% to 11.3% | 0.8932 | 0.0586 |
| post_x_prepared | -0.0416 | 0.0588 | -4.1% | -14.5% to 7.6% | 0.4788 | 0.0589 |
| side_opposition | 0.0876 | 0.0426 | 9.2% | 0.4% to 18.7% | 0.0399 | 0.0427 |
| side_unknown | 0.1133 | 0.0617 | 12.0% | -0.8% to 26.4% | 0.0662 | 0.0618 |

post x prepared (placebo 2019): exp(b) - 1 = -4.1%; 95% CI (z) -14.5% to 7.6%, p = 0.4788; 95% CI (t(56)) -14.7% to 7.9%.
Position: CI (z) includes 0: True; includes 8%: False.

## Placebo: fake launch date 30 Nov 2020 (pre speeches only)
[placebo 2020] filter period = pre: 2197 -> 910 speeches; deputies 57 -> 57
[placebo 2020] filter speech_type prepared or spontaneous (procedural and other.unclear excluded, plan.md Test): 910 -> 774 speeches
[placebo 2020] filter deputies with zero marker words in all their kept speeches (FE not identified): 0 deputies; 774 -> 774 speeches; deputies left 57

| fake period | prepared: speeches / deputies | spontaneous: speeches / deputies |
|---|---|---|
| before 30 Nov 2020 | 245 / 52 | 165 / 35 |
| 30 Nov 2020 - 29 Nov 2022 | 241 / 48 | 123 / 24 |
Deputies with both types both before and after the fake date: 18 of 57

Model: N = 774 speeches, G = 57 deputies = clusters, K = 62 (5 non-FE + 57 deputy dummies); design full rank: True; converged: True (6 IRLS iterations); manual statsmodels-default SE = statsmodels' own (rel. diff < 1e-6): True
| term | b (log scale) | SE, G/(G-1) | exp(b) - 1 | 95% CI (z) | p (z) | SE, fixest-style |
|---|---|---|---|---|---|---|
| post | 0.0049 | 0.0651 | 0.5% | -11.5% to 14.2% | 0.9395 | 0.0652 |
| prepared | -0.0365 | 0.0506 | -3.6% | -12.7% to 6.5% | 0.4704 | 0.0507 |
| post_x_prepared | -0.0017 | 0.0642 | -0.2% | -12.0% to 13.2% | 0.9793 | 0.0644 |
| side_opposition | 0.0752 | 0.0454 | 7.8% | -1.4% to 17.9% | 0.0978 | 0.0456 |
| side_unknown | 0.0998 | 0.0574 | 10.5% | -1.3% to 23.7% | 0.0819 | 0.0575 |

post x prepared (placebo 2020): exp(b) - 1 = -0.2%; 95% CI (z) -12.0% to 13.2%, p = 0.9793; 95% CI (t(56)) -12.2% to 13.5%.
Position: CI (z) includes 0: True; includes 8%: True.

## Permutation of the prepared label within deputy (2000 draws, seed 20595)
[main sample B] main_B = 1 (plan.md Data, amendment of 3 Dec 2026): 3320 -> 2197 speeches; deputies 93 -> 57
[model sample] filter speech_type prepared or spontaneous (procedural and other.unclear excluded, plan.md Test): 2197 -> 1687 speeches
[model sample] filter deputies with zero marker words in all their kept speeches (FE not identified): 0 deputies; 1687 -> 1687 speeches; deputies left 57
Observed (stage-2 model refit here): b = 0.040735, exp(b) - 1 = 4.2%, clustered p = 0.4852
Deputies: 57; with both types (the only ones a within-deputy shuffle changes): 48
Identity permutation through the draw code: b = 0.040735; equal to observed within 1e-9: True
Draws: 2000; failed fits: 0; used: 2000.
Permuted b of late x prepared: mean 0.0081, SD 0.0516, 2.5% -0.0938, 97.5% 0.1077.
Observed b = 0.0407: share of permuted b below it 0.732; two-sided permutation p = (1 + #|b_perm| >= |b_obs|) / (1 + draws used) = 0.4318.
For comparison: SD of the permuted b 0.0516 vs clustered SE of the observed b 0.0584.
The 2.5%-97.5% range is the spread of b under the shuffle, not a confidence interval of the estimate.

## Summary
| test | statistic | estimate | 95% CI (z) or permutation p |
|---|---|---|---|
| placebo 30 Nov 2019 | post x prepared | -4.1% | -14.5% to 7.6% |
| placebo 30 Nov 2020 | post x prepared | -0.2% | -12.0% to 13.2% |
| permutation within deputy | late x prepared | 4.2% | p = 0.4318 (2000 draws) |

## Limits
- Placebo: the fake 'post' windows are long (3 years for 2019, 2 years for 2020) and include the XVIII-XIX transition of 2022 (the 24 prepared XIX pre speeches of B, results/12_analysis_test_half.md); a placebo gap can reflect any change inside pre, not only a false positive of the design.
- Permutation: the shuffle keeps each deputy's number of prepared speeches but breaks its link with time; only the 48 of 57 deputies with both types contribute variation to the permutation distribution.

Choices plan.md does not cover (listed for Manuel)
- Estimator and SE as src/20 (stages 1-3): statsmodels GLM Poisson with one dummy per deputy, no global intercept; CRV1 clustered by deputy, G/(G-1); 95% CI with z (main) and t(G-1) next to it.
- Placebo sample: main sample B restricted to pre speeches, then the model-sample filters (prepared or spontaneous; deputies with zero markers in all their kept pre speeches dropped, counted). Fake post from the sitting date (stage-0 columns placebo_post_2019 / 2020). No ramp term.
- Permutation: shuffle within deputy across all periods (the deputy's number of prepared speeches is kept, its timing is not); side and period stay with the speech; numpy default_rng(20595), one generator for all draws, deputies in sorted order; refits without SE (only b is used); a fit that fails or does not converge is counted and left out.
- p-value: (1 + #|b_perm| >= |b_obs|) / (1 + draws used); also the share of permuted b below b_obs.
