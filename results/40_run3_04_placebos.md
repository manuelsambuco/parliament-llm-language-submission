tool: Codex desktop; model: Codex (GPT-6 family, exact model ID and version unavailable); date: 2026-12-04; script: src/40_run3_analysis.py

# Placebo dates and within-deputy permutation

| Quantity | Estimate or count | 95% CI |
| --- | ---: | --- |
| 30 November 2019 speeches | 774 | — |
| 30 November 2019 deputies | 57 | — |
| 30 November 2019 · post | +5.8990% | [-5.6375%, +18.8459%] |
| 30 November 2019 · post × prepared | -4.0781% | [-14.5165%, +7.6350%] |
| 30 November 2020 speeches | 774 | — |
| 30 November 2020 deputies | 57 | — |
| 30 November 2020 · post | +0.4949% | [-11.5384%, +14.1650%] |
| 30 November 2020 · post × prepared | -0.1664% | [-11.9722%, +13.2227%] |
| Observed interaction used in permutation · late × prepared | +4.1576% | [-7.1002%, +16.7797%] |
| Valid within-deputy permutations | 4999 | — |
| At least as extreme as observed | 2147 | — |
| Two-sided permutation p-value | 0.429600 | — |

The placebo models use the supplied date flags with a post indicator, prepared, and their interaction. The permutation uses the full sample B model including ramp. It compares absolute log-coefficients and preserves each deputy's number of prepared speeches. This check assumes exchangeability of prepared labels within deputy under the permutation null.
