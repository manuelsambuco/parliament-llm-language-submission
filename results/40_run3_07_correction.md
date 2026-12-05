tool: Codex desktop; model: Codex (GPT-6 family, exact model ID and version unavailable); date: 2026-12-04; script: src/40_run3_analysis.py

# Correction for speech-type misclassification

| Quantity | Estimate or count | 95% CI |
| --- | ---: | --- |
| v1, all three · a | +0.5455 | [+0.3636, +0.7273] |
| v1, all three · b | +0.1561 | [+0.0513, +0.2630] |
| v1, all three · a − b | +0.3894 | [+0.1775, +0.5922] |
| v1, all three · draws with a − b ≤ 0 | 0 | — |
| v1, all three · share of draws with a − b ≤ 0 | 0.0000% | — |
| v1, all three · Poisson corrected interaction | +10.6775% | [-19.7530%, +53.3428%] |
| v1, all three · Additive corrected interaction | +0.4054 | [-7.1226, +8.4768] |
| v0.2, all three · a | +0.5455 | [+0.3636, +0.6970] |
| v0.2, all three · b | +0.1838 | [+0.0909, +0.2859] |
| v0.2, all three · a − b | +0.3616 | [+0.1713, +0.5546] |
| v0.2, all three · draws with a − b ≤ 0 | 2 | — |
| v0.2, all three · share of draws with a − b ≤ 0 | 0.1000% | — |
| v0.2, all three · Poisson corrected interaction | +11.4970% | [-20.9408%, +59.8203%] |
| v0.2, all three · Additive corrected interaction | +0.4365 | [-7.6555, +9.0546] |
| v1, without row 2.7 · a | +0.5455 | [+0.3939, +0.7273] |
| v1, without row 2.7 · b | +0.0472 | [+0.0000, +0.1415] |
| v1, without row 2.7 · a − b | +0.4983 | [+0.3130, +0.6970] |
| v1, without row 2.7 · draws with a − b ≤ 0 | 0 | — |
| v1, without row 2.7 · share of draws with a − b ≤ 0 | 0.0000% | — |
| v1, without row 2.7 · Poisson corrected interaction | -2.0066% | [-28.3591%, +32.1102%] |
| v1, without row 2.7 · Additive corrected interaction | -0.4425 | [-6.1224, +6.0941] |
| v0.2, without row 2.7 · a | +0.5455 | [+0.3636, +0.7273] |
| v0.2, without row 2.7 · b | +0.1092 | [+0.0350, +0.2096] |
| v0.2, without row 2.7 · a − b | +0.4362 | [+0.2322, +0.6309] |
| v0.2, without row 2.7 · draws with a − b ≤ 0 | 0 | — |
| v0.2, without row 2.7 · share of draws with a − b ≤ 0 | 0.0000% | — |
| v0.2, without row 2.7 · Poisson corrected interaction | -2.2920% | [-33.4860%, +38.5884%] |
| v0.2, without row 2.7 · Additive corrected interaction | -0.5054 | [-7.3574, +7.3047] |
| Bootstrap draws per model and calibration | 2000 | — |

Additive results are in markers per 1,000 tokens. The Poisson correction divides the proportional change by a − b and is approximate. Calibration uses the combined hand labels with the prepared count and population-weighted spontaneous strata. The reconstructed unrounded a and b reproduce the published rounded inputs. The v1 other-spontaneous stratum has one hand label, so that stratum contributes no empirical bootstrap variance. Each bootstrap resamples deputy clusters with replacement and independently resamples binary hand labels within each stratum. The correction assumes classification errors are unrelated to marker use and any LLM-associated effect is confined to truly prepared speeches. The Poisson approximation also assumes a small effect and similar baseline marker rates.
