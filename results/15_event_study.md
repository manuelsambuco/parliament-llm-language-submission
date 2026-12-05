# tool: Claude Code on the web (CLI 2.1.336); model: claude-opus-5-5 (configured and last served, per get_session; effort high); script: src/24_stage3_event_study.py
Run 1, stage 3: event study and pre-trend check (plan.md Test), test half, main sample B. We measure language, not AI use.
Read results/12_analysis_test_half.csv: 3320 rows
[main sample B] main_B = 1 (plan.md Data, amendment of 3 Dec 2026): 3320 -> 2197 speeches; deputies 93 -> 57
[model sample] filter speech_type prepared or spontaneous (procedural and other.unclear excluded, plan.md Test): 2197 -> 1687 speeches
[model sample] filter deputies with zero marker words in all their kept speeches (FE not identified): 0 deputies; 1687 -> 1687 speeches; deputies left 57

## Speeches and deputies per half-year and type (model sample)
| half-year | period | index | prepared: speeches / deputies | spontaneous: speeches / deputies |
|---|---|---|---|---|
| 2019H1 | pre | -6 | 53 / 26 | 71 / 23 |
| 2019H2 | pre | -5 | 61 / 30 | 28 / 13 |
| 2020H1 | pre | -4 | 51 / 32 | 59 / 22 |
| 2020H2 | pre | -3 | 90 / 38 | 12 / 8 |
| 2021H1 | pre | -2 | 55 / 27 | 55 / 14 |
| 2021H2 | pre | -1 | 60 / 28 | 24 / 12 |
| 2022H1 (ref.) | pre | 0 | 70 / 32 | 27 / 15 |
| 2022H2 | pre | 1 | 46 / 29 | 12 / 9 |
| 2023H1 | ramp | 2 | 117 / 49 | 48 / 23 |
| 2023H2 | ramp | 3 | 59 / 31 | 46 / 20 |
| 2024H1 | ramp | 4 | 47 / 30 | 20 / 16 |
| 2024H2 | ramp | 5 | 95 / 37 | 76 / 22 |
| 2025H1 | late | 6 | 63 / 30 | 61 / 16 |
| 2025H2 | late | 7 | 81 / 41 | 35 / 12 |
| 2026H1 | late | 8 | 81 / 38 | 27 / 10 |
| 2026H2 | late | 9 | 42 / 25 | 15 / 11 |
Interactions dropped because a bin has no speech of one type: 0

## Event study
Model: N = 1687 speeches, G = 57 deputies = clusters, K = 90 (33 non-FE + 57 deputy dummies); design full rank: True; converged: True (6 IRLS iterations); manual statsmodels-default SE = statsmodels' own (rel. diff < 1e-6): True

prepared x half-year (reference 2022H1): exp(b) - 1 = how much higher the prepared-minus-spontaneous gap in the marker rate is in that half-year than in 2022H1, within deputy, controlling for side.
| half-year | period | b | SE | exp(b) - 1 | 95% CI (z) | 95% CI (t(56)) | p (z) |
|---|---|---|---|---|---|---|---|
| 2019H1 | pre | 0.0976 | 0.0945 | 10.3% | -8.4% to 32.7% | -8.8% to 33.2% | 0.3017 |
| 2019H2 | pre | 0.2241 | 0.1389 | 25.1% | -4.7% to 64.3% | -5.3% to 65.3% | 0.1068 |
| 2020H1 | pre | 0.0385 | 0.1257 | 3.9% | -18.8% to 32.9% | -19.2% to 33.7% | 0.7596 |
| 2020H2 | pre | 0.1308 | 0.1550 | 14.0% | -15.9% to 54.4% | -16.4% to 55.5% | 0.3987 |
| 2021H1 | pre | -0.0430 | 0.1184 | -4.2% | -24.0% to 20.8% | -24.4% to 21.4% | 0.7166 |
| 2021H2 | pre | 0.2124 | 0.1197 | 23.7% | -2.2% to 56.4% | -2.7% to 57.2% | 0.0759 |
| 2022H1 | pre | reference | | | | | |
| 2022H2 | pre | 0.0344 | 0.1484 | 3.5% | -22.6% to 38.5% | -23.1% to 39.3% | 0.8167 |
| 2023H1 | ramp | 0.1238 | 0.1149 | 13.2% | -9.6% to 41.8% | -10.1% to 42.5% | 0.2814 |
| 2023H2 | ramp | 0.0648 | 0.1036 | 6.7% | -12.9% to 30.7% | -13.3% to 31.3% | 0.5318 |
| 2024H1 | ramp | 0.0656 | 0.1271 | 6.8% | -16.8% to 37.0% | -17.2% to 37.7% | 0.6058 |
| 2024H2 | ramp | 0.0861 | 0.1025 | 9.0% | -10.8% to 33.2% | -11.2% to 33.8% | 0.4010 |
| 2025H1 | late | 0.2460 | 0.1018 | 27.9% | 4.7% to 56.1% | 4.3% to 56.8% | 0.0157 |
| 2025H2 | late | 0.0206 | 0.1199 | 2.1% | -19.3% to 29.1% | -19.7% to 29.8% | 0.8633 |
| 2026H1 | late | 0.1904 | 0.1540 | 21.0% | -10.5% to 63.6% | -11.1% to 64.7% | 0.2164 |
| 2026H2 | late | 0.1876 | 0.1408 | 20.6% | -8.5% to 59.0% | -9.0% to 59.9% | 0.1827 |

All non-FE terms:
| term | b (log scale) | SE, G/(G-1) | exp(b) - 1 | 95% CI (z) | p (z) | SE, fixest-style |
|---|---|---|---|---|---|---|
| hy_2019H1 | -0.1629 | 0.0920 | -15.0% | -29.1% to 1.8% | 0.0765 | 0.0929 |
| hy_2019H2 | -0.2129 | 0.1334 | -19.2% | -37.8% to 5.0% | 0.1105 | 0.1347 |
| hy_2020H1 | -0.1296 | 0.1015 | -12.2% | -28.0% to 7.2% | 0.2015 | 0.1025 |
| hy_2020H2 | -0.1275 | 0.1589 | -12.0% | -35.5% to 20.2% | 0.4222 | 0.1604 |
| hy_2021H1 | -0.1893 | 0.1059 | -17.2% | -32.8% to 1.8% | 0.0738 | 0.1069 |
| hy_2021H2 | -0.2858 | 0.1064 | -24.9% | -39.0% to -7.4% | 0.0072 | 0.1075 |
| hy_2022H2 | -0.0110 | 0.1319 | -1.1% | -23.6% to 28.1% | 0.9338 | 0.1332 |
| hy_2023H1 | -0.2597 | 0.1076 | -22.9% | -37.5% to -4.8% | 0.0157 | 0.1086 |
| hy_2023H2 | -0.0353 | 0.1050 | -3.5% | -21.4% to 18.6% | 0.7368 | 0.1060 |
| hy_2024H1 | -0.0962 | 0.1098 | -9.2% | -26.8% to 12.6% | 0.3808 | 0.1108 |
| hy_2024H2 | -0.0209 | 0.0972 | -2.1% | -19.1% to 18.5% | 0.8294 | 0.0981 |
| hy_2025H1 | -0.0837 | 0.0989 | -8.0% | -24.2% to 11.7% | 0.3977 | 0.0999 |
| hy_2025H2 | 0.2159 | 0.1211 | 24.1% | -2.1% to 57.3% | 0.0746 | 0.1223 |
| hy_2026H1 | -0.0895 | 0.1196 | -8.6% | -27.7% to 15.6% | 0.4543 | 0.1207 |
| hy_2026H2 | 0.0419 | 0.1297 | 4.3% | -19.1% to 34.5% | 0.7467 | 0.1310 |
| prepared | -0.1576 | 0.0733 | -14.6% | -26.0% to -1.4% | 0.0316 | 0.0740 |
| prep_x_2019H1 | 0.0976 | 0.0945 | 10.3% | -8.4% to 32.7% | 0.3017 | 0.0954 |
| prep_x_2019H2 | 0.2241 | 0.1389 | 25.1% | -4.7% to 64.3% | 0.1068 | 0.1403 |
| prep_x_2020H1 | 0.0385 | 0.1257 | 3.9% | -18.8% to 32.9% | 0.7596 | 0.1269 |
| prep_x_2020H2 | 0.1308 | 0.1550 | 14.0% | -15.9% to 54.4% | 0.3987 | 0.1565 |
| prep_x_2021H1 | -0.0430 | 0.1184 | -4.2% | -24.0% to 20.8% | 0.7166 | 0.1196 |
| prep_x_2021H2 | 0.2124 | 0.1197 | 23.7% | -2.2% to 56.4% | 0.0759 | 0.1208 |
| prep_x_2022H2 | 0.0344 | 0.1484 | 3.5% | -22.6% to 38.5% | 0.8167 | 0.1499 |
| prep_x_2023H1 | 0.1238 | 0.1149 | 13.2% | -9.6% to 41.8% | 0.2814 | 0.1161 |
| prep_x_2023H2 | 0.0648 | 0.1036 | 6.7% | -12.9% to 30.7% | 0.5318 | 0.1046 |
| prep_x_2024H1 | 0.0656 | 0.1271 | 6.8% | -16.8% to 37.0% | 0.6058 | 0.1283 |
| prep_x_2024H2 | 0.0861 | 0.1025 | 9.0% | -10.8% to 33.2% | 0.4010 | 0.1035 |
| prep_x_2025H1 | 0.2460 | 0.1018 | 27.9% | 4.7% to 56.1% | 0.0157 | 0.1028 |
| prep_x_2025H2 | 0.0206 | 0.1199 | 2.1% | -19.3% to 29.1% | 0.8633 | 0.1210 |
| prep_x_2026H1 | 0.1904 | 0.1540 | 21.0% | -10.5% to 63.6% | 0.2164 | 0.1555 |
| prep_x_2026H2 | 0.1876 | 0.1408 | 20.6% | -8.5% to 59.0% | 0.1827 | 0.1421 |
| side_opposition | 0.1057 | 0.0388 | 11.2% | 3.0% to 19.9% | 0.0065 | 0.0392 |
| side_unknown | 0.0406 | 0.0767 | 4.1% | -10.4% to 21.1% | 0.5966 | 0.0775 |

## Pre-trend check, part 1: pre-period interactions
Pre interactions: 7 (2019H1, 2019H2, 2020H1, 2020H2, 2021H1, 2021H2, 2022H2); 95% CI (z) includes 0 for 7 of 7 (table above).
Joint Wald test, all 7 = 0, clustered V (G/(G-1)): W = 12.4687; chi2(7) p = 0.0862; F(7, 56) = W/7 = 1.7812, p = 0.1093.
Reading: from the CIs and the joint test only; plan.md gives no threshold for 'close to zero', so no pass/fail verdict is given here.

## Pre-trend check, part 2: linear pre trend in the gap, projected to late
OLS (unweighted) of the pre interactions on the half-year index (2019H1, 2019H2, 2020H1, 2020H2, 2021H1, 2021H2, 2022H1, 2022H2; index -6 to 1; theta = 0 at 2022H1); projection to 2025H1, 2025H2, 2026H1, 2026H2 (mean index 7.5).
| quantity | estimate (log scale) | SE | exp - 1 | 95% CI (z) | 95% CI (t(56)) | p (z) |
|---|---|---|---|---|---|---|
| pre slope, per half-year | -0.0145 | 0.0168 | -1.4% | -4.6% to 1.9% | -4.7% to 1.9% | 0.3882 |
| late mean of theta (4 bins, unweighted) | 0.1612 | 0.0866 | 17.5% | -0.9% to 39.2% | -1.2% to 39.7% | 0.0627 |
| projected mean at the late bins | -0.0578 | 0.1522 | -5.6% | -30.0% to 27.2% | -30.4% to 28.0% | 0.7041 |
| late mean minus projected mean (c'theta): THE CHECK | 0.2189 | 0.1817 | 24.5% | -12.8% to 77.7% | -13.5% to 79.1% | 0.2282 |
Weights c of the contrast on the prepared x half-year coefficients (the reference has none):
| 2019H1 | 2019H2 | 2020H1 | 2020H2 | 2021H1 | 2021H2 | 2022H2 | 2023H1 | 2023H2 | 2024H1 | 2024H2 | 2025H1 | 2025H2 | 2026H1 | 2026H2 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.7083 | 0.4702 | 0.2321 | -0.0060 | -0.2440 | -0.4821 | -0.9583 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.2500 | 0.2500 | 0.2500 | 0.2500 |
Position: late mean minus projection 24.5%, 95% CI (z) -12.8% to 77.7%; CI includes 0: True; CI includes 8%: True.

## Limits (no new model)
- The part-2 contrast is not the main test's late x prepared. It averages the 4 late bins with equal weight, so 2026H2 (sittings of Jul-Sep 2026 only; 42 prepared and 15 spontaneous speeches here) weighs as much as a full half-year, and it is measured against the projected pre trend, not against the pre average. The main test (stage 2, results/14_main_test.md) weighs speeches through the Poisson likelihood and compares late with the whole pre period: headline late x prepared 4.2%, 95% CI (z) -7.1% to 16.8%. The two answer different questions; their difference is not tested here (different models, no joint covariance).
- 2022H2 is the last point of the pre trend and, in B, holds the 24 prepared XIX pre speeches (13 Oct - 29 Nov 2022; 27 XIX pre speeches in all, 0 spontaneous; results/12_analysis_test_half.md), from the first weeks of a new legislature (new government, confidence debate). In the model sample 2022H2 has 46 prepared and 12 spontaneous speeches. An end point weighs on the OLS slope more than a middle point.
- Few deputies carry the within-deputy contrast in each bin (counts above); the clustered SE and the Wald test rely on 57 clusters.

Choices plan.md does not cover (listed for Manuel)
- Estimator and SE as src/20 (stages 1-2): statsmodels GLM Poisson with one dummy per deputy, no global intercept; CRV1 clustered by deputy, G/(G-1); 95% CI with z (main) and t(G-1) next to it.
- Reference 2022H1 for both the half-year dummies and the prepared x half-year interactions; no bin merged; an interaction whose bin has no speech of one type would be dropped and listed (none in B).
- Part 1: joint Wald test of the 7 pre interactions with the clustered V, chi2(7) and F(7, G-1) = W/7 (the chi2 over-rejects with few clusters); no pass/fail verdict, since plan.md gives no threshold for 'close to zero'.
- Part 2 (approved run-1 plan): half-year index with 2022H1 = 0; unweighted OLS over the 8 pre bins with theta = 0 at 2022H1; unweighted mean over the 4 late bins; contrast c'theta with the clustered V; slope reported per half-year.
- No figure (matplotlib is not installed).
