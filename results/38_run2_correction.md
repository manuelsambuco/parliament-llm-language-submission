<!-- tool: Claude Code on the web (CLI 2.1.337); model: claude-opus-5-5 (configured and last served, per get_session; effort high); script: src/38_run2_correction.py; run 2 (blind to run 1) -->

# Run 2, stage 7: correction for the rule's labelling errors (secondary analysis)

Reported next to the main test, never instead of it (plan.md Verification item 6). Marker vocabulary only; not a measure of AI use, and the hand labels judge delivery, not authorship.

## Strata (pool: derivation half, pre period, deputy speeches >= 150 tokens)

- v1 N_h: row_2.6 538, row_2.7 378, other_spontaneous 5, prepared 1674 (expected from results/07_ab.csv: 538, 378, 5, 1674)
- v0.2 N_h: row_2.6 538, row_2.7 378, other_spontaneous 114, prepared 1674 (expected from results/03_hand_label_strata.csv: 538, 378, 114, 1674)
- Hand-labelled set: rows 21-50 of hand_labels_50_part2.csv (30) + hand_labels_round2.csv (50) = 80; all in the pool.
- v1: labelled speeches outside the domain (rule label other.unclear): 9; n_h: row_2.6 21 (prepared 1), row_2.7 16 (prepared 5), other_spontaneous 1 (prepared 0), prepared 33 (prepared 18)
- v0.2: labelled speeches outside the domain (rule label other.unclear): 0; n_h: row_2.6 21 (prepared 1), row_2.7 16 (prepared 5), other_spontaneous 10 (prepared 4), prepared 33 (prepared 18)

## a, b, a − b (check: results/07_ab.csv at commit debe707, before run 2)

| version | spontaneous strata | a | b | a − b | 07_ab.csv a / b / a − b | equal to 4 decimals |
|---|---|---|---|---|---|---|
| v1 | all three | 0.5455 | 0.1561 | 0.3894 | 0.5455 / 0.1561 / 0.3894 | True |
| v1 | without row 2.7 | 0.5455 | 0.0472 | 0.4983 | 0.5455 / 0.0472 / 0.4983 | True |
| v0.2 | all three | 0.5455 | 0.1838 | 0.3616 | 0.5455 / 0.1838 / 0.3616 | True |
| v0.2 | without row 2.7 | 0.5455 | 0.1092 | 0.4362 | 0.5455 / 0.1092 / 0.4362 | True |

The correction uses v1 (plan.md amendment of 2 Dec 2026); v0.2 is shown as pre-registered.

Model samples: main B N = 1687, G = 57; without row 2.7 N = 1466, G = 57 (same filters as results/33 and the row-2.7 model there).

## Bootstrap: 2000 draws, seed 20595; draws with a singular fit (skipped and counted): 0; used: 2000

| model | scale | a − b (v1) | observed | bootstrap 95% (observed) | corrected | bootstrap 95% (corrected) | draws a − b ≤ 0 |
|---|---|---|---|---|---|---|---|
| main test, B | Poisson, exp(b) − 1 (%) | 0.3894 | +4.16 | -7.61 to +17.25 | +10.68 | -20.76 to +56.06 | 0 / 2000 |
| main test, B | additive, per 1,000 tokens | 0.3894 | +0.16 | -2.44 to +3.05 | +0.41 | -6.70 to +8.97 | 0 / 2000 |
| main test, B without row 2.7 | Poisson, exp(b) − 1 (%) | 0.4983 | -1.00 | -13.29 to +14.68 | -2.01 | -28.03 to +32.30 | 0 / 2000 |
| main test, B without row 2.7 | additive, per 1,000 tokens | 0.4983 | -0.22 | -3.03 to +2.69 | -0.44 | -6.50 to +5.86 | 0 / 2000 |

- main test, B, Poisson corrected: +10.7% (bootstrap 95% -20.8% to +56.1%). Against 8%: inconclusive: the CI includes 0 and 8%; gaps from -20.8% to +56.1% are not excluded.
- main test, B without row 2.7, Poisson corrected: -2.0% (bootstrap 95% -28.0% to +32.3%). Against 8%: inconclusive: the CI includes 0 and 8%; gaps from -28.0% to +32.3% are not excluded.

Assumptions (plan.md): (1) the rule's errors are unrelated to the marker words; (2) any LLM effect is only in truly prepared speeches; (3) for Poisson the correction holds only approximately (small effect, similar baseline marker rates in truly prepared and other speeches). a and b come from derivation-half pre-period speeches and are applied to test-half speeches of all periods: this assumes the rule's error rates are the same in the test half and after 2022 (not testable here). The percentile interval of the corrected value includes every draw (none is dropped for a − b ≤ 0 unless the count above exceeds 2.5%).
