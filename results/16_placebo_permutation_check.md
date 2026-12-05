# tool: Claude Code on the web (CLI 2.1.336); model: claude-opus-5-5 (configured and last served, per get_session; effort high); script: src/25_check_placebo.py; reference: results/16 at commit ae938bd
| check | src/25 (results/16 at ae938bd) | this script | |difference| | equal |
|---|---|---|---|---|
(placebo 2019: N 774, deputies 57, converged True)
| placebo 2019: b of post x prepared | -0.0416 | -0.041636 | 3.6e-05 | True |
| placebo 2019: SE, G/(G-1) | 0.0588 | 0.058782 | 1.8e-05 | True |
(placebo 2020: N 774, deputies 57, converged True)
| placebo 2020: b of post x prepared | -0.0017 | -0.001665 | 3.5e-05 | True |
| placebo 2020: SE, G/(G-1) | 0.0642 | 0.064211 | 1.1e-05 | True |
(permutation: draws in the file 2000, used 2000; observed b from results/14_main_test_check.md at b3a38a0: 0.040735)
| permutation two-sided p | 0.4318 | 0.431784 | 1.6e-05 | True |
| share of permuted b below the observed | 0.732 | 0.732000 | 0.0e+00 | True |

All equal within the printed precision: True. Placebo: independent in code, not in library (statsmodels). Permutation: arithmetic on the saved draws only.
