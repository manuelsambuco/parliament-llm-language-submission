<!-- tool: Claude Code on the web (CLI 2.1.332); model: claude-opus-5-5 (configured and last served, per get_session; effort high); script: src/10_hand_label_agreement.py -->

# Hand-label agreement (100 speeches, codebook v0.2 rule)

Sources: `results/04_hand_label_agreement.csv`, `results/04_hand_label_confusion.csv`, `results/04_hand_label_disagreements.csv`, all written by `src/10_hand_label_agreement.py`. Strata: `results/03_hand_label_strata.csv`. Manuel's `other.unclear` counts as disagreement.

## Agreement per stratum

| stratum | rule label | n | agree | agreement | Wilson 95% | N_h | Manuel: spontaneous |
|---|---|---|---|---|---|---|---|
| row_2.6 | spontaneous | 24 | 18 | 0.750 | 0.551–0.880 | 538 | 18 |
| row_2.7 | spontaneous | 24 | 11 | 0.458 | 0.279–0.649 | 378 | 11 |
| other_spontaneous | spontaneous | 26 | 11 | 0.423 | 0.255–0.611 | 114 | 11 |
| prepared | prepared | 26 | 17 | 0.654 | 0.462–0.806 | 1674 | 7 |

## Overall

- Unweighted: 57 of 100 agree (0.570).
- Reweighted to the stratum sizes (N = 2704): 0.636, 95% interval 0.513–0.759 (stratified normal, FPC; SE = 0.0627).
- Per rule label, reweighted: prepared 0.654 (0.469–0.839); spontaneous 0.607 (0.490–0.724).
- The prepared stratum carries weight 1674/2704 of the reweighted figure.

## Confusion matrix (rule label × Manuel label)

| rule label | prepared | spontaneous | procedural | other.unclear |
|---|---|---|---|---|
| prepared (sample n) | 17 | 7 | 0 | 2 |
| spontaneous (sample n) | 29 | 40 | 0 | 5 |
| prepared (weighted, speeches in the pool) | 1094.5 | 450.7 | 0 | 128.8 |
| spontaneous (weighted, speeches in the pool) | 342.3 | 625.0 | 0 | 62.7 |

## Decision rule, rows 2.6 and 2.7 (codebook.md, Before freezing version 1, point 3)

Spontaneous by Manuel, out of all 24: ≥ 18 keeps spontaneous; ≤ 10 changes to prepared; 11–17 keeps spontaneous, uncertain.

- Row 2.6: 18 of 24 → **keeps spontaneous**.
- Row 2.7: 11 of 24 → **keeps spontaneous, uncertain (main test with and without this row)**.

Disagreements: 43 speeches, listed by speech_id in `results/04_hand_label_disagreements.csv`. Codebook point 4 (Manuel reads every disagreement and records a decision) is pending.
