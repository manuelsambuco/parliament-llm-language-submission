<!-- tool: Claude Code on the web (CLI 2.1.337); model: claude-opus-5-5 (configured and last served, per get_session; effort high); script: src/37_run2_additive.py; run 2 (blind to run 1) -->

# Run 2, stage 6: additive model (markers per 1,000 tokens) and comparison with the prediction

Reported only to compare with results/prediction.md (plan.md Test); the Poisson results of stages 1-2 are the ones that count. Marker vocabulary only; not a measure of AI use.

## Sample B

- Start: speeches in the analysis file (both halves): 12436 (796 deputies)
- Filter: test half (plan.md Measure; the derivation half chose the markers): 12436 -> 6471 speeches (396 deputies)
- Filter: main sample B (plan.md Data): 6471 -> 2197 speeches (57 deputies)
- Filter: speech_type in prepared/spontaneous (procedural and other.unclear excluded, plan.md Test): 2197 -> 1687 speeches (57 deputies)
- Filter: deputies with zero marker words in all kept speeches (fixed effect not identified): 1687 -> 1687 speeches (57 deputies)

### descriptive model, sample B: N = 1687, G = 57

| term | coefficient (markers per 1,000 tokens) | SE | 95% CI |
|---|---|---|---|
| ramp | +0.689 | 0.494 | -0.279 to +1.657 |
| late | +2.817 | 0.778 | +1.293 to +4.341 |
| side_opp | +2.638 | 0.587 | +1.487 to +3.789 |
| side_unk | +2.356 | 1.096 | +0.207 to +4.505 |

### main model, sample B: N = 1687, G = 57

| term | coefficient (markers per 1,000 tokens) | SE | 95% CI |
|---|---|---|---|
| late | +2.829 | 1.429 | +0.029 to +5.629 |
| ramp | +1.171 | 0.904 | -0.600 to +2.942 |
| prep | -2.217 | 0.625 | -3.441 to -0.992 |
| late_x_prep | +0.158 | 1.323 | -2.436 to +2.751 |
| ramp_x_prep | -0.660 | 1.055 | -2.727 to +1.407 |
| side_opp | +1.791 | 0.528 | +0.756 to +2.826 |
| side_unk | +1.832 | 1.179 | -0.479 to +4.143 |

## Sample A

- Start: speeches in the analysis file (both halves): 12436 (796 deputies)
- Filter: test half (plan.md Measure; the derivation half chose the markers): 12436 -> 6471 speeches (396 deputies)
- Filter: main sample A (plan.md Data): 6471 -> 3320 speeches (93 deputies)
- Filter: speech_type in prepared/spontaneous (procedural and other.unclear excluded, plan.md Test): 3320 -> 2595 speeches (93 deputies)
- Filter: deputies with zero marker words in all kept speeches (fixed effect not identified): 2595 -> 2595 speeches (93 deputies)

### descriptive model, sample A: N = 2595, G = 93

| term | coefficient (markers per 1,000 tokens) | SE | 95% CI |
|---|---|---|---|
| ramp | +0.499 | 0.466 | -0.414 to +1.412 |
| late | +3.020 | 0.619 | +1.806 to +4.234 |
| side_opp | +2.645 | 0.578 | +1.513 to +3.777 |
| side_unk | +2.278 | 1.095 | +0.133 to +4.423 |

### main model, sample A: N = 2595, G = 93

| term | coefficient (markers per 1,000 tokens) | SE | 95% CI |
|---|---|---|---|
| late | +3.072 | 1.016 | +1.080 to +5.063 |
| ramp | +0.263 | 0.827 | -1.357 to +1.884 |
| prep | -2.111 | 0.617 | -3.320 to -0.903 |
| late_x_prep | -0.066 | 0.954 | -1.935 to +1.803 |
| ramp_x_prep | +0.327 | 0.848 | -1.335 to +1.989 |
| side_opp | +1.915 | 0.540 | +0.857 to +2.972 |
| side_unk | +1.791 | 1.150 | -0.464 to +4.045 |

## Headline additive numbers (sample B)

- Descriptive, late: +2.817 markers per 1,000 tokens (95% CI +1.293 to +4.341).
- Main test, late × prepared: +0.158 per 1,000 (95% CI -2.436 to +2.751; SE 1.323).

## Comparison with results/prediction.md (90% predictive intervals)

The prediction was written on 17 Nov 2026, before the switch to Poisson and before the amendment of the main sample to B; it describes the literal main sample (A). Both are shown; inside/outside is judged on B, the sample that counts, and on A in brackets. Working assumptions of the prediction have a plausible range, not a 90% interval; they are scored against that range and marked as assumptions.

| item | prediction | observed B (A) | B inside? (A) | source |
|---|---|---|---|---|
| 1. descriptive, late (per 1,000) | +1.5 (90%: +0.4 to +3.5) | +2.817 (+3.020) | inside (inside) | this file, OLS FE |
| 2. main test, late × prepared (per 1,000) | +0.4 (90%: −0.7 to +1.6) | +0.158 (-0.066) | inside (inside) | this file, OLS FE |
| 1. 90% CI of late excludes 0 | probability about 90% | +2.817, 90% CI +1.538 to +4.096: positive, 90% CI excludes 0 (+3.020, 90% CI +2.001 to +4.039: positive, 90% CI excludes 0) | probability statement, not scorable as inside/outside | this file |
| 2. outcome class (90% CI) | ≤0: 25%; positive, CI incl. 0: 50%; positive, CI excl. 0: 25% | +0.158, 90% CI -2.019 to +2.334: positive, 90% CI includes 0 (-0.066, 90% CI -1.634 to +1.502: estimate ≤ 0) | probability statement, not scorable as inside/outside | this file |
| 2. SE of late × prepared (per 1,000) | about 0.5–0.7 | 1.323 (0.954) | outside (outside) | this file |
| 1. descriptive, ramp (per 1,000) | about +0.7 (point only) | +0.689 (+0.499) | no interval: not scorable | this file |
| 1. late rise relative to the pre rate | about +25% (point only) | +17.5% (+18.8%) | no interval: not scorable | this file (additive late / mean pre speech rate) |
| 5. spontaneous late speeches, test half, main sample | about 150 (90%: 60–300) | 138 (291) | inside (inside) | results/31_run2_data.md |
| 5. deputies with spontaneous late speeches | about 50–80 (range) | 22 (45) | outside (outside) | this file |
| 5. spontaneous late speeches without the 'to verify' mappings | about 40 (90%: 15–90) | not scored: the prediction meant dropping the amendment speeches (row 2.6, then 'to verify'); the run-2 check drops only prepared mappings (Manuel, 4 Dec 2026), so spontaneous counts do not change | not scorable | results/36_run2_robustness.md |
| assumption: pre marker rate (mean of speech rates, per 1,000) | about 6 (plausible 3–12) | 16.11 (16.09) | outside (outside) | this file |
| assumption: deputies in the main sample, per half | about 75–100 | 57 (93) | outside (inside) | results/31_run2_data.md |
| assumption: share of kept speeches labelled spontaneous | about 25–30% | 36.5% (37.9%) | outside (outside) | this file (model sample) |
| assumption: speech-level SD of the rate after deputy FE (per 1,000) | about 4–5 | 8.27 (8.19) | outside (outside) | this file (rate minus deputy mean) |
| assumption: sampled sittings pre / ramp / late | about 155 / 85 / 70 | 156 / 84 / 70 (all sampled sittings, by list-page date) | inside/inside/inside against ±10% of the guess (run-2 band; the prediction gives no range) | data/derived/sittings.csv |
| assumption: deputy speeches ≥ 150 tokens per sampled sitting | about 30 (plausible 15–50) | 40.1 (both halves, all types) | inside | data/derived/sittings.csv, analysis file |
| 4. permutation p | about 0.15–0.5 | see results/35_run2_placebo.md | scored in the summary | results/35_run2_placebo.md |
| 4. fake-date placebos, CIs include 0 | probability about 75% that neither is significant at 10% | see results/35_run2_placebo.md (95% CIs, Poisson) | not scored here: different scale and level | results/35_run2_placebo.md |

Items of the prediction not listed (event-study shapes, reasons, ways the result could mislead) are qualitative and are not scored.
