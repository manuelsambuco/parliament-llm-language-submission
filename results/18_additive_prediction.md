# tool: Claude Code on the web (CLI 2.1.336); model: claude-opus-5-5 (configured and last served, per get_session; effort high); script: src/27_stage6_additive.py
Run 1, stage 6: additive linear model and comparison with results/prediction.md (plan.md Test, last bullet). Test half, main sample B. We measure language, not AI use.
Read results/12_analysis_test_half.csv: 3320 rows
[main sample B] main_B = 1 (plan.md Data, amendment of 3 Dec 2026): 3320 -> 2197 speeches; deputies 93 -> 57
[B model sample] filter speech_type prepared or spontaneous (procedural and other.unclear excluded, plan.md Test): 2197 -> 1687 speeches
[B model sample] filter deputies with zero marker words in all their kept speeches (FE not identified): 0 deputies; 1687 -> 1687 speeches; deputies left 57
[main sample A] all rows (literal definition, sensitivity analysis only): 3320 -> 3320 speeches; deputies 93 -> 93
[A model sample (sample-size rows only)] filter speech_type prepared or spontaneous (procedural and other.unclear excluded, plan.md Test): 3320 -> 2595 speeches
[A model sample (sample-size rows only)] filter deputies with zero marker words in all their kept speeches (FE not identified): 0 deputies; 2595 -> 2595 speeches; deputies left 93

## 1. Additive main test (rate per 1,000 tokens), main sample B
Model: N = 1687 speeches, G = 57 deputies = clusters, K = 64 (7 non-FE + 57 deputy dummies); design full rank: True; converged: True; manual statsmodels-default SE = statsmodels' own (rel. diff < 1e-6): True
| term | b (per 1,000 tokens) | SE, G/(G-1) | 95% CI (z) | 90% CI (z) | p (z) | SE, fixest-style |
|---|---|---|---|---|---|---|
| late | 2.829 | 1.429 | 0.029 to 5.629 | 0.479 to 5.179 | 0.0477 | 1.431 |
| ramp | 1.171 | 0.904 | -0.600 to 2.942 | -0.315 to 2.658 | 0.1949 | 0.905 |
| prepared | -2.217 | 0.625 | -3.441 to -0.992 | -3.244 to -1.189 | 0.0004 | 0.626 |
| late_x_prepared | 0.158 | 1.323 | -2.436 to 2.751 | -2.019 to 2.334 | 0.9050 | 1.326 |
| ramp_x_prepared | -0.660 | 1.055 | -2.727 to 1.407 | -2.395 to 1.074 | 0.5313 | 1.056 |
| side_opposition | 1.791 | 0.528 | 0.756 to 2.826 | 0.922 to 2.660 | 0.0007 | 0.529 |
| side_unknown | 1.832 | 1.179 | -0.479 to 4.143 | -0.108 to 3.772 | 0.1203 | 1.181 |
late x prepared (additive): b = 0.158 per 1,000 tokens, SE 1.323; 95% CI (z) -2.436 to 2.751; 90% CI (z) -2.019 to 2.334; 95% CI (t(56)) -2.493 to 2.809; p = 0.9050.
Position (CI only): 95% CI includes 0: True; 90% CI includes 0: True. No comparison with the 8% threshold, which is proportional (plan.md).
Residual SD after deputy FE (speech level): 8.227 per 1,000 tokens; additive MDE = 2.8 x SE = 3.705 per 1,000 tokens.

## 2. Additive descriptive model (stage 1), reproducibility check (run) against results/13 at 136c964
late: b = 2.817, SE 0.778; results/13: b = 2.817, SE 0.778; equal at 3 decimals: True
ramp: b = 0.689, SE 0.494; results/13: b = 0.689, SE 0.494; equal at 3 decimals: True

## 3. Comparison with results/prediction.md
- prediction.md gives 90% predictive intervals for the number the study would report; scoring the reported number against them is what they were made for. This is not a verdict on the falsifier: the reading of the main test stays the CI-based one of stage 2 (results/14_main_test.md; AGENTS.md rule 25).
- The predictive intervals were built for the literal main sample (A, as plan.md read on 17 Nov 2026). The estimates are on B (57 deputies), the main sample; the sample-size rows are scored on A, with B as a note.
- Additive estimates are from part 1 of this file unless another file is named. Files of earlier phases are read at the commit shown.

| prediction.md item | predicted (90% interval) | observed (B; A where shown) | source | verdict |
|---|---|---|---|---|
| Assumption: pre-period marker rate | about 6 per 1,000 (3-12) | pooled 16.28 (main); mean of speech rates 16.11 (secondary; also outside 3-12: True, so the choice of the main version does not change the verdict) | results/13_descriptive.md at 136c964 (src/22) and this script | outside |
| Assumption: deputy speeches per sampled sitting | about 30 (15-50) | 40.1 per sampled sitting (40.2 per parsed sitting) | results/03_parse_counts.csv, 03_build_report.md, 03_build_stdout.txt at 1a19c4f (src/07) | inside |
| Assumption: sampled sittings, pre | about 155 (point guess, no interval) | 156 | results/03_parse_counts.csv, 03_build_report.md, 03_build_stdout.txt at 1a19c4f (src/07) | not scorable: point guess without an interval (observed reported) |
| Assumption: sampled sittings, ramp | about 85 (point guess, no interval) | 84 | results/03_parse_counts.csv, 03_build_report.md, 03_build_stdout.txt at 1a19c4f (src/07) | not scorable: point guess without an interval (observed reported) |
| Assumption: sampled sittings, late | about 70 (point guess, no interval) | 70 | results/03_parse_counts.csv, 03_build_report.md, 03_build_stdout.txt at 1a19c4f (src/07) | not scorable: point guess without an interval (observed reported) |
| Assumption: deputies in the main sample per half | about 75-100 | A 93; note: B 57 | results/12_analysis_test_half.csv (src/21) | inside (on A: prediction.md's main sample was 'spoke in pre and in late', i.e. A; B as a note; Manuel, 4 Dec 2026) |
| Assumption: deputies in the main sample, both halves | about 150-200 | A 188 (test + derivation half); note: B 118 | results/12b_main_sample_options.md at 188df5d (src/21b) | inside (on A: prediction.md's main sample was 'spoke in pre and in late', i.e. A; B as a note; Manuel, 4 Dec 2026) |
| Assumption: share of kept speeches labelled spontaneous | about 25-30% | A 37.9%; note: B 36.5% | results/12_analysis_test_half.csv (src/21) | outside (on A: prediction.md's main sample was 'spoke in pre and in late', i.e. A; B as a note; Manuel, 4 Dec 2026) |
| Assumption: speech-level SD of the rate after deputy FE | about 4-5 per 1,000 | 8.23; relative to the pre rate: 0.505 (predicted 4.5 / 6 = 0.750) | this file, part 1 | outside (one cause, see the note below) |
| 1. Descriptive rise, late (additive) | +1.5 per 1,000 (+0.4 to +3.5) | +2.817 (90% CI 1.538 to 4.096) | results/13_descriptive.md at 136c964 (src/22) | inside |
| 1. Ramp coefficient (additive) | about +0.7 (no interval) | +0.689 (90% CI -0.123 to 1.502) | results/13_descriptive.md at 136c964 (src/22) | not scorable: point guess without an interval (observed reported) |
| 1. Rise in % of the pre rate | about +25% (no interval) | Poisson late 22.3% (95% CI 13.4% to 32.0%) | results/13_descriptive.md at 136c964 (src/22) | not scorable: point guess without an interval (observed reported) |
| 1. Probability about 90% that late is positive with 90% CI excluding 0 | a probability | realised: positive, 90% CI 1.538 to 4.096 excludes 0: True | results/13_descriptive.md at 136c964 (src/22) | not scorable: a probability is not scored on one outcome (outcome reported) |
| 2. Main test, late x prepared (additive) | +0.4 per 1,000 (-0.7 to +1.6) | +0.158 (90% CI -2.019 to 2.334) | this file, part 1 | inside |
| 2. SE of late x prepared (additive) | about 0.5-0.7 | 1.323; relative to the pre rate: 0.081 (predicted 0.6 / 6 = 0.100) | this file, part 1 | outside (one cause, see the note below) |
| 2. Outcome table (<= 0: 25%; positive, 90% CI includes 0: 50%; positive, 90% CI excludes 0: 25%) | probabilities | realised category: positive, 90% CI includes 0 (90% CI -2.019 to 2.334); the first category's wording 'falsifier met' is the prediction's, not a verdict | this file, part 1 | not scorable: probabilities (realised category reported) |
| 2. Threshold 'near 0.5 per 1,000': P(estimate below) 55%, P(upper CI end below) 10% | probabilities | - | - | not scorable: the threshold is the proportional 8% (plan.md), not 0.5 per 1,000 |
| 3. Event study: pre interactions +-0.5 to 1, ramp about 0, late +0.3 to +0.6; level shapes | additive units | - | - | not scorable: additive event study not estimated (plan.md asks for the additive model only for the descriptive rise and the main test); the prediction assumed reference 2022H2, the run uses 2022H1 |
| 4. Placebo 30 Nov 2019: CI including 0 | CI includes 0 | Poisson b -0.0416, SE 0.0588; 90% CI (z = 1.645) -0.1383 to 0.0551; includes 0: True | results/16_placebo_permutation.md at ae938bd (src/25) | inside |
| 4. Placebo 30 Nov 2020: CI including 0 | CI includes 0 | Poisson b -0.0017, SE 0.0642; 90% CI (z = 1.645) -0.1073 to 0.1039; includes 0: True | results/16_placebo_permutation.md at ae938bd (src/25) | inside |
| 4. Placebos: abs(estimate) < 0.6 per 1,000 | additive size | - | - | not scorable: no additive placebo models (plan.md asks for the additive model only for the descriptive rise and the main test) |
| 4. Probability about 25% that at least one placebo is significant at 10% | a probability | realised: see the two placebo rows | - | not scorable: a probability (outcome reported in the rows above) |
| 4. Permutation p | about 0.15-0.5 | 0.4318 | results/16_placebo_permutation.md at ae938bd (src/25) | inside |
| 5. Late spontaneous speeches, main sample | about 150 (60-300) | A 291; note: B 138 | results/12_analysis_test_half.csv (src/21) | inside (on A: prediction.md's main sample was 'spoke in pre and in late', i.e. A; B as a note; Manuel, 4 Dec 2026) |
| 5. Deputies with late spontaneous speeches | about 50-80 | A 45; note: B 22 | results/12_analysis_test_half.csv (src/21) | outside (on A: prediction.md's main sample was 'spoke in pre and in late', i.e. A; B as a note; Manuel, 4 Dec 2026) |
| 5. Smallest detectable effect at 80% power (additive) | about 1.5-2 per 1,000 | 2.8 x SE = 3.705; relative to the pre rate: 0.228 (predicted 1.75 / 6 = 0.292) | this file, part 1 | outside (one cause, see the note below) |
| 5. Late spontaneous speeches without the 'to verify' mappings | about 40 (15-90) | B 138 (dropped: 0) | results/17_robustness.md at 87c577c (src/26) | not scorable: different definition (the prediction assumed a set that drops spontaneous speeches, Esame degli articoli; the marked set drops only prepared speeches) |
| 6. Ways the result could mislead; inconsistencies noted | no numbers | - | - | not scored: no numbers |

Note: four rows are outside for one cause, the level of the marker rate: the pre rate is 16.28 per 1,000 against about 6 predicted, and the SE, the MDE and the residual SD scale with it. Relative to the pre rate, the residual SD is 0.505 (predicted 4.5 / 6 = 0.750), the SE 0.081 (predicted 0.6 / 6 = 0.100) and the MDE 0.228 (predicted 1.75 / 6 = 0.292; midpoints of the predicted ranges): in relative terms the variability is not higher than predicted. These are four rows with one cause, not four independent misses.
Note: the sample-size rows (deputies per half, deputies on both halves, share spontaneous, late spontaneous speeches and their deputies) are scored on A, because prediction.md's main sample was 'spoke in pre and in late' (A); the same principle as the 'without to verify' row (different definition). B is shown as a note.
Rows: 28; verdicts: inside 9, not scorable 13, outside 6.

Choices plan.md does not cover (listed for Manuel)
- OLS unweighted, one row per speech, deputy FE, same terms and clustered SE as the Poisson models (as stage 1); 90% CIs shown because prediction.md gives 90% predictive intervals.
- Which prediction numbers are scored and the reasons for those not scored: table below. Sample-size rows scored on A, B as a note (Manuel, 4 Dec 2026: prediction.md's main sample was 'spoke in pre and in late', i.e. A); the first version scored them on B (mistakes.md).
- Placebos scored with 90% CIs (z = 1.645) from b and SE of results/16 (Poisson); no additive placebo models.
- Pre rate: the pooled rate (markers / tokens over the pre speeches of the B model sample) is the main version, declared in the plan before scoring (both values had already been seen in results/13); the mean of speech rates is secondary.
- Speeches per sampled sitting = deputy speeches of >= 150 tokens (all halves, all types) / 310 sampled sittings (the one not downloaded counted as sampled); per parsed sitting (309) shown next to it.
- Residual SD = sqrt(sum of squared OLS residuals / (N - K)) of the additive main model; additive MDE = 2.8 x SE.
- src/20 fit now also returns resid_sd (an added key; no earlier output changes).
