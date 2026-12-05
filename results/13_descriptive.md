# tool: Claude Code on the web (CLI 2.1.336); model: claude-opus-5-5 (configured and last served, per get_session; effort high); script: src/22_stage1_descriptive.py
Run 1, stage 1: descriptive rise of the marker rate (plan.md Test, first bullet). Test half, main sample B.
It says how much marker vocabulary rose, not why; the marker words were chosen because they rose in the derivation half, so a rise here is expected by construction (plan.md Measure, Limit).

Read results/12_analysis_test_half.csv: 3320 rows
[main sample B] main_B = 1 (plan.md Data, amendment of 3 Dec 2026): 3320 -> 2197 speeches; deputies 93 -> 57
[model sample] filter speech_type prepared or spontaneous (procedural and other.unclear excluded, plan.md Test): 2197 -> 1687 speeches
[model sample] filter deputies with zero marker words in all their kept speeches (FE not identified): 0 deputies; 1687 -> 1687 speeches; deputies left 57

Marker rate per 1,000 tokens, raw (no fixed effects; for reading only)
| period | type | speeches | deputies | tokens | markers | pooled rate | mean of speech rates |
|---|---|---|---|---|---|---|---|
| pre | prepared | 486 | 56 | 472907 | 7592 | 16.05 | 15.09 |
| pre | spontaneous | 288 | 40 | 112843 | 1943 | 17.22 | 17.84 |
| pre | both | 774 | 57 | 585750 | 9535 | 16.28 | 16.11 |
| ramp | prepared | 318 | 53 | 306669 | 5054 | 16.48 | 15.74 |
| ramp | spontaneous | 190 | 34 | 80063 | 1486 | 18.56 | 18.96 |
| ramp | both | 508 | 53 | 386732 | 6540 | 16.91 | 16.95 |
| late | prepared | 267 | 55 | 224591 | 4578 | 20.38 | 18.46 |
| late | spontaneous | 138 | 22 | 53202 | 1146 | 21.54 | 21.56 |
| late | both | 405 | 55 | 277793 | 5724 | 20.61 | 19.52 |

## Poisson (the descriptive number)
Model: N = 1687 speeches, G = 57 deputies = clusters, K = 61 (4 non-FE + 57 deputy dummies); design full rank: True; converged: True (5 IRLS iterations); manual statsmodels-default SE = statsmodels' own (rel. diff < 1e-6): True
| term | b (log scale) | SE, G/(G-1) | exp(b) - 1 | 95% CI (z) | p (z) | SE, fixest-style |
|---|---|---|---|---|---|---|
| late | 0.2017 | 0.0389 | 22.3% | 13.4% to 32.0% | 0.0000 | 0.0389 |
| ramp | 0.0142 | 0.0299 | 1.4% | -4.3% to 7.5% | 0.6334 | 0.0299 |
| side_opposition | 0.1147 | 0.0345 | 12.2% | 4.8% to 20.0% | 0.0009 | 0.0345 |
| side_unknown | 0.0332 | 0.0735 | 3.4% | -10.5% to 19.4% | 0.6515 | 0.0736 |

Descriptive number: the marker rate in late is 22.3% relative to pre (95% CI 13.4% to 32.0%), within deputy, controlling for side.
Ramp relative to pre: 1.4% (95% CI -4.3% to 7.5%).

## Additive linear version (rate per 1,000 tokens; only for the comparison with results/prediction.md)
Model: N = 1687 speeches, G = 57 deputies = clusters, K = 61 (4 non-FE + 57 deputy dummies); design full rank: True; converged: True; manual statsmodels-default SE = statsmodels' own (rel. diff < 1e-6): True
| term | b (per 1,000 tokens) | SE, G/(G-1) | 95% CI (z) | 90% CI (z) | p (z) | SE, fixest-style |
|---|---|---|---|---|---|---|
| late | 2.817 | 0.778 | 1.293 to 4.341 | 1.538 to 4.096 | 0.0003 | 0.778 |
| ramp | 0.689 | 0.494 | -0.279 to 1.657 | -0.123 to 1.502 | 0.1629 | 0.494 |
| side_opposition | 2.638 | 0.587 | 1.487 to 3.789 | 1.672 to 3.604 | 0.0000 | 0.588 |
| side_unknown | 2.356 | 1.096 | 0.207 to 4.505 | 0.553 to 4.160 | 0.0316 | 1.097 |

Choices plan.md does not cover (listed for Manuel)
- Sample: main sample B (plan.md Data amendment), prepared and spontaneous speeches only (plan.md 'All models'); the descriptive number pools the two types, with no prepared term (plan.md: 'on a ramp dummy and a late dummy').
- Estimator and SE as src/19 / src/20: statsmodels GLM Poisson with one dummy per deputy, no global intercept; CRV1 clustered by deputy with G/(G-1) (main), fixest-style G/(G-1)(N-1)/(N-K_nonFE) also shown; 95% CI with z = 1.96.
- side unknown as its own dummy (reference majority); deputies with zero markers in all their kept speeches dropped (FE not identified), counted.
- Additive version: OLS of 1,000 x marker_count / n_tokens, one observation per speech, unweighted, same regressors and FE, same clustered SE; 90% CI shown because results/prediction.md gives 90% intervals.
- Reading table: pooled rate = 1,000 x sum of markers / sum of tokens; mean rate = mean over speeches of 1,000 x markers / tokens. Raw, without deputy fixed effects: not the model estimate.
