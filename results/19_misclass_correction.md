# tool: Claude Code on the web (CLI 2.1.336); model: claude-opus-5-5 (configured and last served, per get_session; effort high); script: src/28_stage7_correction.py
Run 1, stage 7: misclassification correction (plan.md Verification item 6 and its amendment). SECONDARY analysis, next to the headline, never instead of it. Test half, main sample B. We measure language, not AI use.

## 1. a and b (hand labels, derivation half, pre period)
Hand labels read (labels/, three files): 150 (counts only). Pool sizes v0.2 N_h {'row_2.6': 538, 'row_2.7': 378, 'other_spontaneous': 114, 'prepared': 1674}; known v1 domain sizes {'row_2.6': 538, 'row_2.7': 378, 'other_spontaneous': 5, 'prepared': 1674}.
Set combined (part 2 rows 21-50 + round 2, 80): n_h [21, 16, 10, 33]; Manuel prepared [1, 5, 4, 18]; in v1 domain [21, 16, 1, 33] (strata ['row_2.6', 'row_2.7', 'other_spontaneous', 'prepared'])
Set round 2 alone (50): n_h [14, 9, 2, 25]; Manuel prepared [1, 2, 0, 15]; in v1 domain [14, 9, 1, 25] (strata ['row_2.6', 'row_2.7', 'other_spontaneous', 'prepared'])
a, b, a - b recomputed here equal results/07_ab.csv at debe707 (4 decimals): True (8 cells, run).
| set | label version | spontaneous strata | a | b | a - b | role |
|---|---|---|---|---|---|---|
| combined (part 2 rows 21-50 + round 2, 80) | v1 | all three | 0.5455 | 0.1561 | 0.3894 | used for the correction |
| combined (part 2 rows 21-50 + round 2, 80) | v0.2 | all three | 0.5455 | 0.1838 | 0.3616 | reported next to v1 |
| combined (part 2 rows 21-50 + round 2, 80) | v1 | without row 2.7 | 0.5455 | 0.0472 | 0.4983 | used for the correction |
| combined (part 2 rows 21-50 + round 2, 80) | v0.2 | without row 2.7 | 0.5455 | 0.1092 | 0.4362 | reported next to v1 |
| round 2 alone (50) | v1 | all three | 0.6000 | 0.1329 | 0.4671 | reported only (plan.md item 6), not used |
| round 2 alone (50) | v0.2 | all three | 0.6000 | 0.1189 | 0.4811 | reported only (plan.md item 6), not used |
| round 2 alone (50) | v1 | without row 2.7 | 0.6000 | 0.0708 | 0.5292 | reported only (plan.md item 6), not used |
| round 2 alone (50) | v0.2 | without row 2.7 | 0.6000 | 0.0589 | 0.5411 | reported only (plan.md item 6), not used |

## 2. The four models (late x prepared, observed)
Read results/12_analysis_test_half.csv: 3320 rows
[main sample B] main_B = 1 (plan.md Data, amendment of 3 Dec 2026): 3320 -> 2197 speeches; deputies 93 -> 57
[B] filter speech_type prepared or spontaneous (procedural and other.unclear excluded, plan.md Test): 2197 -> 1687 speeches
[B] filter deputies with zero marker words in all their kept speeches (FE not identified): 0 deputies; 1687 -> 1687 speeches; deputies left 57
[B without row 2.7] drop speeches labelled by codebook row 2.7: 2197 -> 1976 speeches
[B without row 2.7] filter speech_type prepared or spontaneous (procedural and other.unclear excluded, plan.md Test): 1976 -> 1466 speeches
[B without row 2.7] filter deputies with zero marker words in all their kept speeches (FE not identified): 0 deputies; 1466 -> 1466 speeches; deputies left 57
Without-row-2.7 rows rebuilt from the main-model rows equal the direct pipeline (as src/23): True (run).
| model | N | deputies | b | SE, G/(G-1) | 95% CI (z) of b | converged |
|---|---|---|---|---|---|---|
| Poisson, B | 1687 | 57 | 0.0407 | 0.0584 | -0.0736 to 0.1551 | True |
| Poisson, B without row 2.7 | 1466 | 57 | -0.0100 | 0.0682 | -0.1437 to 0.1236 | True |
| additive, B | 1687 | 57 | 0.1579 | 1.3232 | -2.4357 to 2.7514 | True |
| additive, B without row 2.7 | 1466 | 57 | -0.2205 | 1.3688 | -2.9034 to 2.4624 | True |
Reproducibility (run): b and SE equal results/14 at a86bb8a (Poisson, 4 decimals) and results/18 at 228c1ae (additive B, 3 decimals): True for Poisson, B, Poisson, B without row 2.7, additive, B. The additive model without row 2.7 is new.

## 3. Composition of the B model sample by period (for the time-stability limit)
| period | speeches | row27 = 1 | share row27 | to_verify = 1 | share to_verify |
|---|---|---|---|---|---|
| pre | 774 | 111 | 0.143 | 35 | 0.045 |
| ramp | 508 | 82 | 0.161 | 43 | 0.085 |
| late | 405 | 28 | 0.069 | 37 | 0.091 |
| period | spontaneous speeches | row27 = 1 among them | share |
|---|---|---|---|
| pre | 288 | 111 | 0.385 |
| ramp | 190 | 82 | 0.432 |
| late | 138 | 28 | 0.203 |

## 4. Bootstrap (2,000 draws)
Label draws (random.Random(20595), src/15 order, combined set): draws with a - b <= 0 equal results/07_ab.csv at debe707: True ({('v0.2', 'all three'): 1, ('v1', 'all three'): 0, ('v0.2', 'without row 2.7'): 0, ('v1', 'without row 2.7'): 0}) (run).
Deputy draws: numpy default_rng(20595), 57 deputies with replacement from the main B model sample, one draw shared by the four models.

## 5. Corrected late x prepared (SECONDARY; the headline of results/14 does not change)
Poisson: corrected proportional change = (exp(b) - 1) / (a - b), approximate. Additive: b / (a - b), per 1,000 tokens, exact under assumptions (1) and (2).
| model | label version | observed | a - b | corrected | 95% bootstrap CI (percentile) | draws a - b <= 0 | failed fits | draws used | CI includes 0 |
|---|---|---|---|---|---|---|---|---|---|
| Poisson, B | v1 | 4.2% | 0.3894 | 10.7% | -23.2% to 53.9% | 0 | 0 | 2000 | True |
| Poisson, B | v0.2 | 4.2% | 0.3616 | 11.5% | -26.0% to 60.5% | 1 | 0 | 1999 | True |
| Poisson, B without row 2.7 | v1 | -1.0% | 0.4983 | -2.0% | -29.1% to 29.6% | 0 | 0 | 2000 | True |
| Poisson, B without row 2.7 | v0.2 | -1.0% | 0.4362 | -2.3% | -34.6% to 35.3% | 0 | 0 | 2000 | True |
| additive, B | v1 | 0.158 | 0.3894 | 0.405 | -7.621 to 9.000 | 0 | 0 | 2000 | True |
| additive, B | v0.2 | 0.158 | 0.3616 | 0.437 | -8.409 to 9.963 | 1 | 0 | 1999 | True |
| additive, B without row 2.7 | v1 | -0.220 | 0.4983 | -0.443 | -6.408 to 5.709 | 0 | 0 | 2000 | True |
| additive, B without row 2.7 | v0.2 | -0.220 | 0.4362 | -0.505 | -7.998 to 6.546 | 0 | 0 | 2000 | True |
Used for the correction: v1 (amendment of 2 Dec 2026); v0.2 as pre-registered, alongside.
Position: read from the 95% CI only, and only with respect to 0 (AGENTS.md rule 25). No comparison with the 8% threshold on the corrected scale: plan.md set the threshold at 8%, below 10%, precisely to allow for the dilution from imperfect labels (plan.md cites a - b = 0.39 from results/07_ab.csv: v1, all three strata, row 1 of the table in section 1); comparing a corrected estimate with 8% would count the dilution twice.

## 6. Assumptions (plan.md item 6) and limits
(1) the rule's errors are unrelated to the marker words; (2) any LLM effect is only in truly prepared speeches; (3) for the Poisson estimate the correction holds only approximately: it needs a small effect and similar baseline marker rates in truly prepared and other speeches.
Next to (3): raw pre rates by rule type, test half, B (results/13_descriptive.md at 136c964, no model): pooled 16.05 prepared vs 17.22 spontaneous; mean of speech rates 15.09 vs 17.84 (per 1,000 tokens). These are rule types, not true types.
Limit: a and b come from pre-period speeches of the derivation half; they are applied to the late-vs-pre change of the test half. The correction assumes that the rule's error rates do not change over time. Section 3 shows the shares of row-2.7 and to_verify speeches by period in the B model sample: if the mix of codebook rows changes, the error rates may change too.
Limit: in v1 the other-spontaneous part of b rests on one labelled speech (domain of 5 in the pool), weighted with the known domain size (plan.md amendment).
No causal claim: a corrected estimate re-scales the observed difference under assumptions (1)-(3); it does not identify a cause. We measure language, not AI use.

Choices plan.md does not cover (listed for Manuel)
- The additive model without row 2.7 was never estimated before (stage 2 has the Poisson version, stage 6 the additive main model only); it is fitted here because the correction of the without-row-2.7 test needs an additive estimate. Same filters as src/23 (B, drop row27 = 1, then the model-sample filters).
- Draws with a - b <= 0 are excluded from the percentiles of the corrected ratio (counted and reported); the ratio is not a correction there.
- Two random streams with the same seed number 20595: random.Random for the labels (src/15's stream, so the label draws equal those behind results/07_ab.csv) and numpy default_rng for the deputies.
- One deputy draw is shared by the four models of a bootstrap draw; deputies are drawn from the deputies of the main B model sample (those of the without-row-2.7 model are a subset); each model then applies its own filters (row-27 drop, zero-marker filter) to the resampled rows.
- Bootstrap fits without SE (b only), IRLS as src/20 (tol 1e-12, max 200 iterations); a fit that does not converge or whose design is not full rank is counted as failed and excluded for that model only.
