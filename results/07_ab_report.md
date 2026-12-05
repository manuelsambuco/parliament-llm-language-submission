<!-- tool: Claude Code on the web (CLI 2.1.334); model: claude-opus-5-5 (configured and last served, per get_session; effort high); script: src/15_codebook_v1_ab.py -->

# Codebook version 1: agreement on its domain, and a, b for the correction

Sources: `results/07_v1_agreement.csv`, `results/07_v1_agreement_counts.csv`, `results/07_ab.csv`, `results/07_ab_strata.csv`, all written by `src/15_codebook_v1_ab.py`. We measure the rule's labels against Manuel's hand labels; nothing here says how any speech was written.

Strata. v0.2: pre-registered N_h {'row_2.6': 538, 'row_2.7': 378, 'other_spontaneous': 114, 'prepared': 1674}. v1: post-stratification with the known v1 domain sizes {'row_2.6': 538, 'row_2.7': 378, 'other_spontaneous': 5, 'prepared': 1674} (the domain is a deterministic function of the rule; it is not estimated).

## Part A. Agreement of v1 on its domain (speeches v1 labels prepared or spontaneous)

Manuel's other.unclear counts as disagreement. A1 and A2 are never pooled.

### A1: first round (100)

Flag: OPTIMISTIC (AGENTS.md rule 21): the v1 change was decided on these labels; also mixes the two labelling regimes of the first round (results/04_label_drift.md).

| level | group | n in domain | agree | agreement | 95% | method |
|---|---|---|---|---|---|---|
| stratum (v1 post-stratum) | row_2.6 | 24 | 18 | 0.750 | 0.551–0.880 | Wilson |
| stratum (v1 post-stratum) | row_2.7 | 24 | 11 | 0.458 | 0.279–0.649 | Wilson |
| stratum (v1 post-stratum) | other_spontaneous | 1 | 1 | 1.000 | 0.207–1.000 | Wilson |
| stratum (v1 post-stratum) | prepared | 26 | 17 | 0.654 | 0.462–0.806 | Wilson |
| reweighted, known v1 domain sizes | v1 rule label prepared | 26 | 17 | 0.654 | 0.469–0.839 | stratified normal, FPC; SE = 0.0944 |
| reweighted, known v1 domain sizes | v1 rule label spontaneous | 49 | 30 | 0.632 | 0.502–0.761 | stratified normal, FPC; SE = 0.0660; variance not estimable (n = 1) in: other_spontaneous |
| reweighted, known v1 domain sizes | overall (v1 domain) | 75 | 47 | 0.646 | 0.518–0.774 | stratified normal, FPC; SE = 0.0653; variance not estimable (n = 1) in: other_spontaneous |

### A2: round 2 alone (50)

Flag: not used to decide the change (rule 21: not flagged optimistic); caveats: criterion 'delivery', not the round-1 criterion; Manuel already knew these labels on 2 Dec 2026 when he decided the change; not a test of the change (1 rule label changes).

| level | group | n in domain | agree | agreement | 95% | method |
|---|---|---|---|---|---|---|
| stratum (v1 post-stratum) | row_2.6 | 14 | 9 | 0.643 | 0.388–0.837 | Wilson |
| stratum (v1 post-stratum) | row_2.7 | 9 | 4 | 0.444 | 0.189–0.733 | Wilson |
| stratum (v1 post-stratum) | other_spontaneous | 1 | 1 | 1.000 | 0.207–1.000 | Wilson |
| stratum (v1 post-stratum) | prepared | 25 | 15 | 0.600 | 0.407–0.766 | Wilson |
| reweighted, known v1 domain sizes | v1 rule label prepared | 25 | 15 | 0.600 | 0.405–0.795 | stratified normal, FPC; SE = 0.0992 |
| reweighted, known v1 domain sizes | v1 rule label spontaneous | 24 | 14 | 0.563 | 0.358–0.768 | stratified normal, FPC; SE = 0.1045; variance not estimable (n = 1) in: other_spontaneous |
| reweighted, known v1 domain sizes | overall (v1 domain) | 49 | 29 | 0.587 | 0.442–0.732 | stratified normal, FPC; SE = 0.0740; variance not estimable (n = 1) in: other_spontaneous |

Inside the v1 domain the v1 and v0.2 rule labels are identical (asserted), so A1 equals the v0.2 agreement on the same speeches: v1 does not improve agreement inside its domain, it only drops speeches.

### Whole sample: counts only (no rate, AGENTS.md rule 21)

| set | v0.2 stratum | v1 rule label | Manuel label | n |
|---|---|---|---|---|
| first round (100) | row_2.6 | spontaneous | prepared | 5 |
| first round (100) | row_2.6 | spontaneous | spontaneous | 18 |
| first round (100) | row_2.6 | spontaneous | other.unclear | 1 |
| first round (100) | row_2.7 | spontaneous | prepared | 11 |
| first round (100) | row_2.7 | spontaneous | spontaneous | 11 |
| first round (100) | row_2.7 | spontaneous | other.unclear | 2 |
| first round (100) | other_spontaneous | spontaneous | spontaneous | 1 |
| first round (100) | other_spontaneous | other.unclear | prepared | 13 |
| first round (100) | other_spontaneous | other.unclear | spontaneous | 10 |
| first round (100) | other_spontaneous | other.unclear | other.unclear | 2 |
| first round (100) | prepared | prepared | prepared | 17 |
| first round (100) | prepared | prepared | spontaneous | 7 |
| first round (100) | prepared | prepared | other.unclear | 2 |
| round 2 alone (50) | row_2.6 | spontaneous | prepared | 1 |
| round 2 alone (50) | row_2.6 | spontaneous | spontaneous | 9 |
| round 2 alone (50) | row_2.6 | spontaneous | other.unclear | 4 |
| round 2 alone (50) | row_2.7 | spontaneous | prepared | 2 |
| round 2 alone (50) | row_2.7 | spontaneous | spontaneous | 4 |
| round 2 alone (50) | row_2.7 | spontaneous | procedural | 1 |
| round 2 alone (50) | row_2.7 | spontaneous | other.unclear | 2 |
| round 2 alone (50) | other_spontaneous | spontaneous | spontaneous | 1 |
| round 2 alone (50) | other_spontaneous | other.unclear | spontaneous | 1 |
| round 2 alone (50) | prepared | prepared | prepared | 15 |
| round 2 alone (50) | prepared | prepared | spontaneous | 5 |
| round 2 alone (50) | prepared | prepared | other.unclear | 5 |

## Part B. a, b, a − b

a = share Manuel labels prepared among speeches the rule calls prepared; b = the same among speeches the rule calls spontaneous. Bootstrap: 2,000 draws, seed 20595, percentile, hand labels resampled within stratum (label half of the pre-registered bootstrap only). Without row 2.7: follows from codebook.md point 3 (main test with and without row 2.7), added to the plan.md item 6 amendment.

| set | version | spontaneous strata | a | b | a − b | SE(a − b) | normal 95% | bootstrap 95% a − b | draws a − b ≤ 0 | correction interval |
|---|---|---|---|---|---|---|---|---|---|---|
| combined (part 2 rows 21-50 + round 2, 80) | v0.2 | all three | 0.5455 | 0.1838 | 0.3616 | 0.1016 | 0.162 to 0.561 | 0.157 to 0.555 | 1 / 2000 | bounded (<= 2.5% of draws with a - b <= 0) |
| combined (part 2 rows 21-50 + round 2, 80) | v1 | all three | 0.5455 | 0.1561 | 0.3894 | 0.1032 | 0.187 to 0.592 | 0.187 to 0.583 | 0 / 2000 | bounded (<= 2.5% of draws with a - b <= 0) |
| combined (part 2 rows 21-50 + round 2, 80) | v1, comparison: estimated domain size | all three | 0.5455 | 0.1550 | 0.3905 | 0.1030 | 0.189 to 0.592 | 0.189 to 0.584 | 0 / 2000 | bounded (<= 2.5% of draws with a - b <= 0) |
| combined (part 2 rows 21-50 + round 2, 80) | v0.2 | without row 2.7 | 0.5455 | 0.1092 | 0.4362 | 0.0990 | 0.242 to 0.630 | 0.242 to 0.627 | 0 / 2000 | bounded (<= 2.5% of draws with a - b <= 0) |
| combined (part 2 rows 21-50 + round 2, 80) | v1 | without row 2.7 | 0.5455 | 0.0472 | 0.4983 | 0.0986 | 0.305 to 0.692 | 0.303 to 0.694 | 0 / 2000 | bounded (<= 2.5% of draws with a - b <= 0) |
| combined (part 2 rows 21-50 + round 2, 80) | v1, comparison: estimated domain size | without row 2.7 | 0.5455 | 0.0466 | 0.4988 | 0.0984 | 0.306 to 0.692 | 0.303 to 0.695 | 0 / 2000 | bounded (<= 2.5% of draws with a - b <= 0) |
| round 2 alone (50) | v0.2 | all three | 0.6000 | 0.1189 | 0.4811 | 0.1185 | 0.249 to 0.713 | 0.241 to 0.717 | 0 / 2000 | bounded (<= 2.5% of draws with a - b <= 0) |
| round 2 alone (50) | v1 | all three | 0.6000 | 0.1329 | 0.4671 | 0.1228 | 0.226 to 0.708 | 0.220 to 0.698 | 0 / 2000 | bounded (<= 2.5% of draws with a - b <= 0) |
| round 2 alone (50) | v1, comparison: estimated domain size | all three | 0.6000 | 0.1258 | 0.4742 | 0.1208 | 0.237 to 0.711 | 0.232 to 0.707 | 0 / 2000 | bounded (<= 2.5% of draws with a - b <= 0) |
| round 2 alone (50) | v0.2 | without row 2.7 | 0.6000 | 0.0589 | 0.5411 | 0.1150 | 0.316 to 0.766 | 0.322 to 0.760 | 0 / 2000 | bounded (<= 2.5% of draws with a - b <= 0) |
| round 2 alone (50) | v1 | without row 2.7 | 0.6000 | 0.0708 | 0.5292 | 0.1213 | 0.291 to 0.767 | 0.298 to 0.760 | 0 / 2000 | bounded (<= 2.5% of draws with a - b <= 0) |
| round 2 alone (50) | v1, comparison: estimated domain size | without row 2.7 | 0.6000 | 0.0646 | 0.5354 | 0.1181 | 0.304 to 0.767 | 0.303 to 0.760 | 0 / 2000 | bounded (<= 2.5% of draws with a - b <= 0) |

Variance not estimable (n = 1 labelled speech; term set to 0): v1, combined (part 2 rows 21-50 + round 2, 80): other_spontaneous; v1, round 2 alone (50): other_spontaneous.
Weight of the v1 other-spontaneous post-stratum in b: 5 / 921 with all three strata, 5 / 543 without row 2.7.
Comparison rows ('estimated domain size') use v0.2 N_h × the sample share in the domain; their domain sizes are in the N_b_strata column of `07_ab.csv`. Shown only to make the gap with the known size visible; not used.

### Per stratum

| set | version | strata | stratum | enters | N used | FPC frame | n | Manuel prepared | share | weight |
|---|---|---|---|---|---|---|---|---|---|---|
| combined (part 2 rows 21-50 + round 2, 80) | v0.2 | all three | row_2.6 | b | 538 | 521 | 21 | 1 | 0.0476 | 0.5223 |
| combined (part 2 rows 21-50 + round 2, 80) | v0.2 | all three | row_2.7 | b | 378 | 361 | 16 | 5 | 0.3125 | 0.3670 |
| combined (part 2 rows 21-50 + round 2, 80) | v0.2 | all three | other_spontaneous | b | 114 | 96 | 10 | 4 | 0.4000 | 0.1107 |
| combined (part 2 rows 21-50 + round 2, 80) | v0.2 | all three | prepared | a | 1674 | 1656 | 33 | 18 | 0.5455 | 1.0000 |
| combined (part 2 rows 21-50 + round 2, 80) | v1 | all three | row_2.6 | b | 538 | 521 | 21 | 1 | 0.0476 | 0.5841 |
| combined (part 2 rows 21-50 + round 2, 80) | v1 | all three | row_2.7 | b | 378 | 361 | 16 | 5 | 0.3125 | 0.4104 |
| combined (part 2 rows 21-50 + round 2, 80) | v1 | all three | other_spontaneous | b | 5 | 4 | 1 | 0 | 0.0000 | 0.0054 |
| combined (part 2 rows 21-50 + round 2, 80) | v1 | all three | prepared | a | 1674 | 1656 | 33 | 18 | 0.5455 | 1.0000 |
| combined (part 2 rows 21-50 + round 2, 80) | v0.2 | without row 2.7 | row_2.6 | b | 538 | 521 | 21 | 1 | 0.0476 | 0.8252 |
| combined (part 2 rows 21-50 + round 2, 80) | v0.2 | without row 2.7 | other_spontaneous | b | 114 | 96 | 10 | 4 | 0.4000 | 0.1748 |
| combined (part 2 rows 21-50 + round 2, 80) | v0.2 | without row 2.7 | prepared | a | 1674 | 1656 | 33 | 18 | 0.5455 | 1.0000 |
| combined (part 2 rows 21-50 + round 2, 80) | v1 | without row 2.7 | row_2.6 | b | 538 | 521 | 21 | 1 | 0.0476 | 0.9908 |
| combined (part 2 rows 21-50 + round 2, 80) | v1 | without row 2.7 | other_spontaneous | b | 5 | 4 | 1 | 0 | 0.0000 | 0.0092 |
| combined (part 2 rows 21-50 + round 2, 80) | v1 | without row 2.7 | prepared | a | 1674 | 1656 | 33 | 18 | 0.5455 | 1.0000 |
| round 2 alone (50) | v0.2 | all three | row_2.6 | b | 538 | 514 | 14 | 1 | 0.0714 | 0.5223 |
| round 2 alone (50) | v0.2 | all three | row_2.7 | b | 378 | 354 | 9 | 2 | 0.2222 | 0.3670 |
| round 2 alone (50) | v0.2 | all three | other_spontaneous | b | 114 | 88 | 2 | 0 | 0.0000 | 0.1107 |
| round 2 alone (50) | v0.2 | all three | prepared | a | 1674 | 1648 | 25 | 15 | 0.6000 | 1.0000 |
| round 2 alone (50) | v1 | all three | row_2.6 | b | 538 | 514 | 14 | 1 | 0.0714 | 0.5841 |
| round 2 alone (50) | v1 | all three | row_2.7 | b | 378 | 354 | 9 | 2 | 0.2222 | 0.4104 |
| round 2 alone (50) | v1 | all three | other_spontaneous | b | 5 | 4 | 1 | 0 | 0.0000 | 0.0054 |
| round 2 alone (50) | v1 | all three | prepared | a | 1674 | 1648 | 25 | 15 | 0.6000 | 1.0000 |
| round 2 alone (50) | v0.2 | without row 2.7 | row_2.6 | b | 538 | 514 | 14 | 1 | 0.0714 | 0.8252 |
| round 2 alone (50) | v0.2 | without row 2.7 | other_spontaneous | b | 114 | 88 | 2 | 0 | 0.0000 | 0.1748 |
| round 2 alone (50) | v0.2 | without row 2.7 | prepared | a | 1674 | 1648 | 25 | 15 | 0.6000 | 1.0000 |
| round 2 alone (50) | v1 | without row 2.7 | row_2.6 | b | 538 | 514 | 14 | 1 | 0.0714 | 0.9908 |
| round 2 alone (50) | v1 | without row 2.7 | other_spontaneous | b | 5 | 4 | 1 | 0 | 0.0000 | 0.0092 |
| round 2 alone (50) | v1 | without row 2.7 | prepared | a | 1674 | 1648 | 25 | 15 | 0.6000 | 1.0000 |
