# tool: Claude Code on the web (CLI 2.1.336); model: claude-opus-5-5 (configured and last served, per get_session; effort high); script: src/24_check_event_study.py; reference: results/15 at commit b3480f7
main_B == 1: 3320 -> 2197
prepared or spontaneous: 2197 -> 1687
deputies with markers > 0: 1687 -> 1687
N 1687, G 57, K 90; converged True

## Interactions prepared x half-year (15)
max |b difference| 4.47e-09; max |SE difference| 4.41e-09 (reference values at 8 decimals); equal within 5e-6: True

## Pre-trend check (reference values at 4 decimals: tolerance 5e-5)
| quantity | src/24 (results/15 at b3480f7) | this script | |difference| | equal within 5e-5 |
|---|---|---|---|---|
| Wald W, 7 pre interactions | 12.4687 | 12.468744 | 4.4e-05 | True |
| chi2(7) p | 0.0862 | 0.086160 | 4.0e-05 | True |
| F(7, G-1) p | 0.1093 | 0.109258 | 4.2e-05 | True |
| pre slope (log scale) | -0.0145 | -0.014463 | 3.7e-05 | True |
| SE of the slope | 0.0168 | 0.016761 | 3.9e-05 | True |
| late mean minus projection (log scale) | 0.2189 | 0.218946 | 4.6e-05 | True |
| SE of the contrast | 0.1817 | 0.181712 | 1.2e-05 | True |

All equal: True. Independent in code, not in library: both fits use statsmodels' Poisson GLM.
