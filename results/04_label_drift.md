<!-- tool: Claude Code on the web (CLI 2.1.333); model: claude-opus-5-5 (configured and last served, per get_session; effort high); script: src/12_label_drift.py -->

# Agreement with the rule by labelling order

Source: `results/04_label_drift.csv` (`src/12_label_drift.py`). Labels unchanged. Agreement = Manuel's label equals the rule label; other.unclear counts as disagreement. Order: file 1 rows 1–50, then file 2 rows 1–50 (confirmed by Manuel). Expected = agreement predicted by the cell's stratum mix (indirect standardisation with each stratum's agreement over all 100).

## By file

| file | n | agree | agreement (Wilson 95%) | standardised to N_h (95%) | expected | obs − exp | Manuel prepared | rule-spontaneous → Manuel prepared |
|---|---|---|---|---|---|---|---|---|
| 1 | 50 | 30 | 0.600 (0.462–0.724) | 0.743 (0.599–0.886) | 0.570 | +0.030 | 26 | 15 of 37 |
| 2 | 50 | 27 | 0.540 (0.404–0.670) | 0.529 (0.345–0.713) | 0.570 | -0.030 | 20 | 14 of 37 |

## By quarter of each file (labelling order)

| block | file | rows | n | agree | agreement (Wilson 95%) | expected | obs − exp | Manuel prepared | rule-spontaneous → Manuel prepared |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 1-12 | 12 | 8 | 0.667 (0.391–0.862) | 0.601 | +0.065 | 4 | 2 of 9 |
| 2 | 1 | 13-25 | 13 | 7 | 0.538 (0.291–0.768) | 0.590 | -0.052 | 7 | 5 of 10 |
| 3 | 1 | 26-37 | 12 | 7 | 0.583 (0.320–0.807) | 0.517 | +0.067 | 7 | 4 of 9 |
| 4 | 1 | 38-50 | 13 | 8 | 0.615 (0.355–0.823) | 0.570 | +0.046 | 8 | 4 of 9 |
| 5 | 2 | 1-12 | 12 | 3 | 0.250 (0.089–0.532) | 0.574 | -0.324 | 9 | 7 of 9 |
| 6 | 2 | 13-25 | 13 | 9 | 0.692 (0.424–0.873) | 0.563 | +0.130 | 3 | 2 of 10 |
| 7 | 2 | 26-37 | 12 | 7 | 0.583 (0.320–0.807) | 0.525 | +0.058 | 2 | 2 of 10 |
| 8 | 2 | 38-50 | 13 | 8 | 0.615 (0.355–0.823) | 0.615 | +0.000 | 6 | 3 of 8 |

## By file within stratum

| stratum | file 1: agree / n | file 2: agree / n | file 1: Manuel prepared | file 2: Manuel prepared |
|---|---|---|---|---|
| row_2.6 | 8 / 12 | 10 / 12 | 3 | 2 |
| row_2.7 | 6 / 12 | 5 / 12 | 5 | 6 |
| other_spontaneous | 5 / 13 | 6 / 13 | 7 | 6 |
| prepared | 11 / 13 | 6 / 13 | 11 | 6 |

## By quarter within stratum (agree / n; descriptive only, 1–6 speeches per non-empty cell; – = no speech)

| stratum | block 1 | block 2 | block 3 | block 4 | block 5 | block 6 | block 7 | block 8 |
|---|---|---|---|---|---|---|---|---|
| row_2.6 | 3 / 4 | 2 / 4 | 1 / 1 | 2 / 3 | 1 / 3 | 3 / 3 | 2 / 2 | 4 / 4 |
| row_2.7 | 2 / 4 | 3 / 5 | 1 / 3 | – | 0 / 4 | 2 / 4 | 2 / 3 | 1 / 1 |
| other_spontaneous | 1 / 1 | 0 / 1 | 2 / 5 | 2 / 6 | 0 / 2 | 3 / 3 | 3 / 5 | 0 / 3 |
| prepared | 2 / 3 | 2 / 3 | 3 / 3 | 4 / 4 | 2 / 3 | 1 / 3 | 0 / 2 | 3 / 5 |

## Tests (permutation within stratum, 10,000 draws, seed 20595; not adjusted for multiplicity)

| test | statistic | p (two-sided) |
|---|---|---|
| (a) standardised agreement, file 2 minus file 1 | -0.213 | 0.0938 |
| (b) slope of (agree - p_h) on labelling order, per 100 speeches | -0.007 | 0.9667 |
| (c) share Manuel 'prepared' among rule-spontaneous, file 2 minus file 1 | -0.027 | 1.0000 |

<!-- reading: written by hand from results/04_label_drift.csv; kept when the script re-runs -->

## Reading (agent, 1 Dec 2026; every number is in `results/04_label_drift.csv`)

1. **File 1 vs file 2, raw.** Agreement 0.600 in file 1 and 0.540 in file 2. Manuel's `prepared` labels: 26 and 20, as in his notes. The stratum mix is identical by design (12 / 12 / 13 / 13 per file), so the expected agreement is 0.570 in both files.
2. **The file difference sits in the prepared stratum, not in the spontaneous strata.** Rule-prepared speeches: 11 of 13 agree in file 1, 6 of 13 in file 2 (Manuel `prepared`: 11 vs 6). The three spontaneous strata change little (row 2.6: 8 → 10 of 12; row 2.7: 6 → 5 of 12; other spontaneous: 5 → 6 of 13). Among the 37 rule-spontaneous speeches of each file, Manuel labelled 15 `prepared` in file 1 and 14 in file 2. Because the prepared stratum carries most of the pool weight, the standardised agreement falls from 0.743 (95% 0.599–0.886) to 0.529 (0.345–0.713); difference −0.213, permutation p = 0.094 (test a).
3. **What this says about the notes' expectation.** The notes (section 3) expect the drift to add early disagreements of the type "rule spontaneous, Manuel prepared", so that 0.636 is a lower bound. By file, that type does not change (test c: −0.027, p = 1.000). What changes is the opposite type: in file 2 Manuel more often called rule-prepared speeches not prepared. That is what the off-the-cuff convention would also do to rule-prepared speeches delivered a braccio. If the later criterion is the one Manuel wants, agreement in the prepared stratum under a stable criterion could be lower than measured, and the net effect on the overall 0.636 could go either way. I am not sure which; this sample cannot settle it.
4. **Within the files.** No linear trend in agreement over the 100 positions once the stratum mix is accounted for (test b: −0.007 per 100 speeches, p = 0.967). One block stands out: file 2, rows 1–12, agreement 0.250 against 0.574 expected; there 7 of 9 rule-spontaneous speeches were labelled `prepared`, against 2 of 10, 2 of 10 and 3 of 8 in the three later blocks of file 2 and 2 to 5 per block in file 1. This fits "applied consistently only from partway through the second file", but I picked this block after seeing the numbers, the block holds 12 speeches, and no test was set for it in advance: treat it as a lead for Manuel's review, not as a finding.
5. **Uncertainty.** 50 speeches per file and 12–13 per block: every Wilson interval in the block table is at least 0.4 wide. Stratum × block cells hold 1–6 speeches (one is empty) and are descriptive only. Three tests were run and none is adjusted for multiplicity; none has p < 0.05. The permutation keeps each position's stratum, which mirrors the draw (random within stratum, then shuffled), so the p-values are design-based; they assume that position in the file is unrelated to anything but labelling time, which holds because the order was randomised.
6. **What this does not do.** No label was changed, and no estimate of "agreement under a stable criterion" is made: Manuel cannot say which speeches were affected, and any correction chosen after seeing these numbers would no longer be blind.
