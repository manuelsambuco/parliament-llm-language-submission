# tool: Claude Code on the web (CLI 2.1.335); model: claude-opus-5-5 (configured and last served, per get_session; effort medium); script: src/19_mde_derivation.py
statsmodels 0.15.0, numpy 2.5.4

Frozen marker words read from plan.md at HEAD: 50 (FROZEN, numbered 1..50)
Filter 1, half = derivation (test half never used): 12436 -> 5965 speeches (dropped 6471 test-half rows unread beyond the half field)
Independent check: half recomputed from speaker_key for 400 kept speakers; test-half speakers among them: 0
Filter 2, main sample (speech in pre and in late, plan.md Data): 5965 -> 2771 speeches
Filter 3, speech_type prepared or spontaneous (codebook v1; procedural and other.unclear excluded, plan.md Test): 2771 -> 2114 speeches
Token count equal to n_tokens: 2114 of 2114
Filter 4, deputies with zero marker words in all their kept speeches (fixed effect not identified in Poisson): 0 deputies; 2114 -> 2114 speeches

Speeches and speakers in the model, by period x type:
| period | type | speeches | speakers |
|---|---|---|---|
| pre | prepared | 439 | 92 |
| pre | spontaneous | 276 | 42 |
| ramp | prepared | 528 | 90 |
| ramp | spontaneous | 347 | 53 |
| late | prepared | 363 | 89 |
| late | spontaneous | 161 | 33 |
Speakers with both types in both pre and late (identify late x prepared within deputy): 12; speakers with a single speech type (kept): 20
Speeches by side: majority 593, opposition 1433, unknown 88

Model: N = 2114 speeches, 95 speakers = 95 clusters (deputy), parameters K = 102 (7 non-FE + 95 deputy dummies); design full rank: True
IRLS converged: True; iterations: 6
Check: manual statsmodels-default SE equals statsmodels' own cluster SE (rel. diff < 1e-6): True

SE of late x prepared and MDE (80% power, two-sided 5%; MDE = exp(2.8 x SE) - 1):
| SE correction | SE (log scale) | MDE log scale (2.8 x SE) | MDE proportional | threshold (plan.md) |
|---|---|---|---|---|
| G/(G-1) (main, Manuel's choice) | 0.0751 | 0.2103 | 23.4% | 8% |
| G/(G-1) x (N-1)/(N-7) (R fixest default) | 0.0752 | 0.2106 | 23.4% | 8% |
| G/(G-1) x (N-1)/(N-K) (statsmodels default, sensitivity) | 0.0770 | 0.2155 | 24.0% | 8% |

Main: MDE 23.4% vs threshold 8%: MDE is above the threshold.
Limit: the marker words were chosen on this half, so its marker counts are inflated by selection; a higher count gives a smaller Poisson SE, so this MDE is somewhat optimistic for the test half.

Choices plan.md does not cover (listed for Manuel):
- Estimator: statsmodels GLM Poisson (IRLS, tol 1e-12, maxiter 200) with one dummy per deputy and no global intercept (equivalent to Poisson fixed-effects MLE).
- Clustered SE: CRV1 with G/(G-1) only (Manuel, 3 Dec 2026). R fixest's default also multiplies by (N-1)/(N-K) with K = the 7 non-FE parameters (FE nested in clusters); with N in the thousands the difference is expected to be negligible, and that SE is shown so an R recompute can be compared. The statsmodels default (K = all parameters, deputy dummies included) is shown as a sensitivity line.
- side 'unknown' enters as its own dummy (reference: majority), as plan.md keeps unknown in the main models.
- Deputies with zero marker words in all their kept speeches are dropped (fixed effect not identified); counted.
- Deputies with a single speech type or a single period are kept: they do not identify late x prepared but inform the other coefficients; counted.
- Main sample = the in_main_sample column of speeches.csv (src/07): a speech of any type in pre and in late, before the type filter.
- Ramp speeches are in the model (it has ramp and ramp x prepared dummies).
- Codebook row 2.7 (ordini del giorno) kept; the model without row 2.7 is not run here (Manuel's choice).
- MDE = exp(2.8 x SE) - 1: normal approximation, SE treated as known; no randomness, so no seed.
