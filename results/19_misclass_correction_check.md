# tool: Claude Code on the web (CLI 2.1.336); model: claude-opus-5-5 (configured and last served, per get_session; effort high); script: src/28_check_correction.py; reference: results/19 at commit 21d6df9
## 1. Model refit (independent in code)
| quantity | src/28 (results/19 at 21d6df9) | this script | equal |
|---|---|---|---|
| Poisson, B: b | 0.0407 | 0.040735 | True |
| Poisson, B: SE | 0.0584 | 0.058360 | True |
| Poisson, B without row 2.7: b | -0.01 | -0.010049 | True |
| Poisson, B without row 2.7: SE | 0.0682 | 0.068189 | True |
| additive, B: b | 0.1579 | 0.157853 | True |
| additive, B: SE | 1.3232 | 1.323241 | True |
| additive, B without row 2.7: b | -0.2205 | -0.220487 | True |
| additive, B without row 2.7: SE | 1.3688 | 1.368839 | True |

## 2. Formula check (NOT independent: inputs are src/15's per-stratum counts)
| quantity | src/28 (results/19 at 21d6df9) | this script | equal |
|---|---|---|---|
| combined v0.2 all three: a | 0.5455 | 0.545455 | True |
| combined v0.2 all three: b | 0.1838 | 0.183829 | True |
| combined v0.2 without row 2.7: a | 0.5455 | 0.545455 | True |
| combined v0.2 without row 2.7: b | 0.1092 | 0.109232 | True |
| combined v1 all three: a | 0.5455 | 0.545455 | True |
| combined v1 all three: b | 0.1561 | 0.156074 | True |
| combined v1 without row 2.7: a | 0.5455 | 0.545455 | True |
| combined v1 without row 2.7: b | 0.0472 | 0.047181 | True |
| round 2  v0.2 all three: a | 0.6 | 0.600000 | True |
| round 2  v0.2 all three: b | 0.1189 | 0.118863 | True |
| round 2  v0.2 without row 2.7: a | 0.6 | 0.600000 | True |
| round 2  v0.2 without row 2.7: b | 0.0589 | 0.058940 | True |
| round 2  v1 all three: a | 0.6 | 0.600000 | True |
| round 2  v1 all three: b | 0.1329 | 0.132930 | True |
| round 2  v1 without row 2.7: a | 0.6 | 0.600000 | True |
| round 2  v1 without row 2.7: b | 0.0708 | 0.070771 | True |
| Poisson, B v1: corrected | 0.107 | 0.106775 | True |
| Poisson, B v0.2: corrected | 0.115 | 0.114970 | True |
| Poisson, B without row 2.7 v1: corrected | -0.02 | -0.020066 | True |
| Poisson, B without row 2.7 v0.2: corrected | -0.023 | -0.022920 | True |
| additive, B v1: corrected | 0.405 | 0.405395 | True |
| additive, B v0.2: corrected | 0.437 | 0.436510 | True |
| additive, B without row 2.7 v1: corrected | -0.443 | -0.442501 | True |
| additive, B without row 2.7 v0.2: corrected | -0.505 | -0.505445 | True |

## 3. Arithmetic check on the saved draws (NOT independent; draws not redone)
| quantity | src/28 (results/19 at 21d6df9) | this script | equal |
|---|---|---|---|
| Poisson, B v1: draws a - b <= 0 | 0 | 0.000000 | True |
| Poisson, B v1: failed fits | 0 | 0.000000 | True |
| Poisson, B v1: draws used | 2000 | 2000.000000 | True |
| Poisson, B v1: CI low | -0.23199999999999998 | -0.232193 | True |
| Poisson, B v1: CI high | 0.539 | 0.538916 | True |
| Poisson, B v0.2: draws a - b <= 0 | 1 | 1.000000 | True |
| Poisson, B v0.2: failed fits | 0 | 0.000000 | True |
| Poisson, B v0.2: draws used | 1999 | 1999.000000 | True |
| Poisson, B v0.2: CI low | -0.26 | -0.259849 | True |
| Poisson, B v0.2: CI high | 0.605 | 0.605233 | True |
| Poisson, B without row 2.7 v1: draws a - b <= 0 | 0 | 0.000000 | True |
| Poisson, B without row 2.7 v1: failed fits | 0 | 0.000000 | True |
| Poisson, B without row 2.7 v1: draws used | 2000 | 2000.000000 | True |
| Poisson, B without row 2.7 v1: CI low | -0.29100000000000004 | -0.290608 | True |
| Poisson, B without row 2.7 v1: CI high | 0.29600000000000004 | 0.295810 | True |
| Poisson, B without row 2.7 v0.2: draws a - b <= 0 | 0 | 0.000000 | True |
| Poisson, B without row 2.7 v0.2: failed fits | 0 | 0.000000 | True |
| Poisson, B without row 2.7 v0.2: draws used | 2000 | 2000.000000 | True |
| Poisson, B without row 2.7 v0.2: CI low | -0.34600000000000003 | -0.346447 | True |
| Poisson, B without row 2.7 v0.2: CI high | 0.353 | 0.353189 | True |
| additive, B v1: draws a - b <= 0 | 0 | 0.000000 | True |
| additive, B v1: failed fits | 0 | 0.000000 | True |
| additive, B v1: draws used | 2000 | 2000.000000 | True |
| additive, B v1: CI low | -7.621 | -7.621400 | True |
| additive, B v1: CI high | 9.0 | 9.000292 | True |
| additive, B v0.2: draws a - b <= 0 | 1 | 1.000000 | True |
| additive, B v0.2: failed fits | 0 | 0.000000 | True |
| additive, B v0.2: draws used | 1999 | 1999.000000 | True |
| additive, B v0.2: CI low | -8.409 | -8.408543 | True |
| additive, B v0.2: CI high | 9.963 | 9.963390 | True |
| additive, B without row 2.7 v1: draws a - b <= 0 | 0 | 0.000000 | True |
| additive, B without row 2.7 v1: failed fits | 0 | 0.000000 | True |
| additive, B without row 2.7 v1: draws used | 2000 | 2000.000000 | True |
| additive, B without row 2.7 v1: CI low | -6.408 | -6.407545 | True |
| additive, B without row 2.7 v1: CI high | 5.709 | 5.709422 | True |
| additive, B without row 2.7 v0.2: draws a - b <= 0 | 0 | 0.000000 | True |
| additive, B without row 2.7 v0.2: failed fits | 0 | 0.000000 | True |
| additive, B without row 2.7 v0.2: draws used | 2000 | 2000.000000 | True |
| additive, B without row 2.7 v0.2: CI low | -7.998 | -7.998138 | True |
| additive, B without row 2.7 v0.2: CI high | 6.546 | 6.545669 | True |

All equal: True. Part 1 independent in code, not in library (statsmodels); parts 2 and 3 are formula and arithmetic checks, not independent.
