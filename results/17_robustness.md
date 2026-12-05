# tool: Claude Code on the web (CLI 2.1.336); model: claude-opus-5-5 (configured and last served, per get_session; effort high); script: src/26_stage5_robustness.py
Run 1, stage 5: robustness (plan.md Test), test half, main sample B. We measure language, not AI use.
Read results/12_analysis_test_half.csv: 3320 rows
[main sample B] main_B = 1 (plan.md Data, amendment of 3 Dec 2026): 3320 -> 2197 speeches; deputies 93 -> 57
[B] filter speech_type prepared or spontaneous: 2197 -> 1687 speeches; deputies 57

## 1. Majority versus opposition (group = the deputy's side in late)
| group | deputies | speeches (prepared or spontaneous) |
|---|---|---|
| majority | 22 | 639 |
| opposition | 27 | 912 |
| mixed or unknown in late | 6 | 116 |
| no late speech | 2 | 20 |
[side check] keep deputies with group majority or opposition: 1687 -> 1551 speeches; deputies 57 -> 49

Speeches with side unknown dropped (plan.md Test), by group and period:
| group | pre | ramp | late | total |
|---|---|---|---|---|
| majority | 45 | 0 | 0 | 45 |
| opposition | 26 | 0 | 0 | 26 |
[side check] drop speeches with side unknown, every period: 1551 -> 1480 speeches; deputies 49

### Group: majority
[majority] filter speech_type prepared or spontaneous (procedural and other.unclear excluded, plan.md Test): 594 -> 594 speeches
[majority] filter deputies with zero marker words in all their kept speeches (FE not identified): 0 deputies; 594 -> 594 speeches; deputies left 22
Deputies with both types in both pre and late: 2 (rule: at least 5 for an informative estimate): NOT INFORMATIVE
Model: N = 594 speeches, G = 22 deputies = clusters, K = 28 (6 non-FE + 22 deputy dummies); design full rank: True; converged: True (6 IRLS iterations); manual statsmodels-default SE = statsmodels' own (rel. diff < 1e-6): True; terms dropped, column all zero: side_unknown
| term | b (log scale) | SE, G/(G-1) | exp(b) - 1 | 95% CI (z) | p (z) | SE, fixest-style |
|---|---|---|---|---|---|---|
| late | -0.5426 | 0.2298 | -41.9% | -62.9% to -8.8% | 0.0182 | 0.2307 |
| ramp | -0.0083 | 0.0869 | -0.8% | -16.4% to 17.6% | 0.9237 | 0.0873 |
| prepared | -0.0127 | 0.0444 | -1.3% | -9.5% to 7.7% | 0.7753 | 0.0446 |
| late_x_prepared | 0.8168 | 0.2145 | 126.3% | 48.7% to 244.6% | 0.0001 | 0.2154 |
| ramp_x_prepared | 0.0555 | 0.0949 | 5.7% | -12.2% to 27.3% | 0.5588 | 0.0953 |
| side_opposition | 0.1780 | 0.0504 | 19.5% | 8.2% to 31.9% | 0.0004 | 0.0506 |
late x prepared: exp(b) - 1 = 126.3%; 95% CI (z) 48.7% to 244.6%, p = 0.0001; 95% CI (t(21)) 44.9% to 253.6%.
Not informative (fewer than 5 deputies with both types in both pre and late): reported, not commented.

### Group: opposition
[opposition] filter speech_type prepared or spontaneous (procedural and other.unclear excluded, plan.md Test): 886 -> 886 speeches
[opposition] filter deputies with zero marker words in all their kept speeches (FE not identified): 0 deputies; 886 -> 886 speeches; deputies left 27
Deputies with both types in both pre and late: 12 (rule: at least 5 for an informative estimate): informative
Model: N = 886 speeches, G = 27 deputies = clusters, K = 33 (6 non-FE + 27 deputy dummies); design full rank: True; converged: True (5 IRLS iterations); manual statsmodels-default SE = statsmodels' own (rel. diff < 1e-6): True; terms dropped, column all zero: side_unknown
| term | b (log scale) | SE, G/(G-1) | exp(b) - 1 | 95% CI (z) | p (z) | SE, fixest-style |
|---|---|---|---|---|---|---|
| late | 0.1796 | 0.0683 | 19.7% | 4.7% to 36.8% | 0.0086 | 0.0685 |
| ramp | 0.0686 | 0.0497 | 7.1% | -2.8% to 18.1% | 0.1678 | 0.0499 |
| prepared | -0.0795 | 0.0522 | -7.6% | -16.6% to 2.3% | 0.1276 | 0.0523 |
| late_x_prepared | 0.0695 | 0.0630 | 7.2% | -5.2% to 21.3% | 0.2696 | 0.0632 |
| ramp_x_prepared | -0.0372 | 0.0728 | -3.6% | -16.5% to 11.1% | 0.6098 | 0.0730 |
| side_opposition | 0.0591 | 0.0577 | 6.1% | -5.3% to 18.8% | 0.3055 | 0.0579 |
late x prepared: exp(b) - 1 = 7.2%; 95% CI (z) -5.2% to 21.3%, p = 0.2696; 95% CI (t(26)) -5.8% to 22.0%.
Position (CI only): CI (z) includes 0: True; includes 8%: True.

| group | deputies with both types in pre and late | late x prepared | 95% CI (z) | label |
|---|---|---|---|---|
| majority | 2 | 126.3% | 48.7% to 244.6% | not informative |
| opposition | 12 | 7.2% | -5.2% to 21.3% | informative |
The two estimates are not compared with each other: if one CI excludes 0 and the other does not, this does not mean that the groups differ.

## 2. Main test without the speeches of the mappings marked "(to verify)"
Speeches dropped (to_verify = 1), by period and type:
| period | prepared | spontaneous |
|---|---|---|
| pre | 35 | 0 |
| ramp | 43 | 0 |
| late | 37 | 0 |
[without to_verify] drop speeches with to_verify = 1: 1687 -> 1572 speeches; deputies 57 -> 57
[without to_verify] filter speech_type prepared or spontaneous (procedural and other.unclear excluded, plan.md Test): 1572 -> 1572 speeches
[without to_verify] filter deputies with zero marker words in all their kept speeches (FE not identified): 0 deputies; 1572 -> 1572 speeches; deputies left 57
Deputies with both types in both pre and late: 18
Model: N = 1572 speeches, G = 57 deputies = clusters, K = 64 (7 non-FE + 57 deputy dummies); design full rank: True; converged: True (5 IRLS iterations); manual statsmodels-default SE = statsmodels' own (rel. diff < 1e-6): True
| term | b (log scale) | SE, G/(G-1) | exp(b) - 1 | 95% CI (z) | p (z) | SE, fixest-style |
|---|---|---|---|---|---|---|
| late | 0.1592 | 0.0592 | 17.3% | 4.4% to 31.7% | 0.0071 | 0.0593 |
| ramp | 0.0545 | 0.0445 | 5.6% | -3.2% to 15.2% | 0.2200 | 0.0445 |
| prepared | -0.0364 | 0.0340 | -3.6% | -9.8% to 3.1% | 0.2852 | 0.0341 |
| late_x_prepared | 0.0606 | 0.0581 | 6.2% | -5.2% to 19.1% | 0.2974 | 0.0582 |
| ramp_x_prepared | -0.0509 | 0.0476 | -5.0% | -13.4% to 4.3% | 0.2850 | 0.0477 |
| side_opposition | 0.0960 | 0.0352 | 10.1% | 2.7% to 18.0% | 0.0064 | 0.0353 |
| side_unknown | 0.0226 | 0.0757 | 2.3% | -11.8% to 18.6% | 0.7653 | 0.0759 |
late x prepared: exp(b) - 1 = 6.2%; 95% CI (z) -5.2% to 19.1%, p = 0.2974; 95% CI (t(56)) -5.4% to 19.4%.
Position (CI only): CI (z) includes 0: True; includes 8%: True.
Limit (Manuel): Step 3 government communications are the same situation as row 2.4 (prepared by rule, not verified) but are not marked '(to verify)' in codebook.md, so they stay in this model.

## Summary
| model | late x prepared | 95% CI (z) | label |
|---|---|---|---|
| headline, B (stage 2, results/14_main_test.md) | 4.2% | -7.1% to 16.8% | |
| side in late: majority | 126.3% | 48.7% to 244.6% | not informative |
| side in late: opposition | 7.2% | -5.2% to 21.3% | informative |
| B without to_verify | 6.2% | -5.2% to 19.1% | |

## Counts (compared by src/26_check_robustness.py)
| count | value |
|---|---|
| deputies, majority | 22 |
| speeches, majority | 639 |
| deputies, opposition | 27 |
| speeches, opposition | 912 |
| deputies, mixed or unknown in late | 6 |
| speeches, mixed or unknown in late | 116 |
| deputies, no late speech | 2 |
| speeches, no late speech | 20 |
| unknown dropped, majority, pre | 45 |
| unknown dropped, majority, ramp | 0 |
| unknown dropped, majority, late | 0 |
| unknown dropped, opposition, pre | 26 |
| unknown dropped, opposition, ramp | 0 |
| unknown dropped, opposition, late | 0 |
| model speeches, majority | 594 |
| model deputies, majority | 22 |
| deputies with both types in pre and late, majority | 2 |
| model speeches, opposition | 886 |
| model deputies, opposition | 27 |
| deputies with both types in pre and late, opposition | 12 |
| to_verify dropped, pre, prepared | 35 |
| to_verify dropped, pre, spontaneous | 0 |
| to_verify dropped, ramp, prepared | 43 |
| to_verify dropped, ramp, spontaneous | 0 |
| to_verify dropped, late, prepared | 37 |
| to_verify dropped, late, spontaneous | 0 |
| model speeches, without to_verify | 1572 |
| model deputies, without to_verify | 57 |
| deputies with both types in pre and late, without to_verify | 18 |

Choices plan.md does not cover (listed for Manuel)
- Estimator and SE as src/20 (stages 1-4): statsmodels GLM Poisson with one dummy per deputy, no global intercept; CRV1 clustered by deputy, G/(G-1); 95% CI with z (main) and t(G-1) next to it.
- Side check: deputies of B with no late prepared/spontaneous speech have no side in late; they are dropped and counted on their own line.
- Side check: side_opposition kept as a control inside each group model (pre side can differ from late side); side_unknown is all zero after the unknown filter and is dropped by src/20 fit.
- Side check: no test of the majority-opposition difference (plan.md does not ask for one).
- Rule (Manuel, 4 Dec 2026): a group with fewer than 5 deputies with both types in both pre and late gets its estimate reported but labelled 'not informative' and not commented. Set after seeing the per-group deputy counts (majority 2, opposition 12, read-only count in the planning of this stage) and before any estimate.
- Without to_verify: the speeches with to_verify = 1 are dropped before the zero-marker filter; unknown side kept (plan.md drops unknown side only in the side check).
