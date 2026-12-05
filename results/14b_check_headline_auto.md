# tool: Claude Code on the web (CLI 2.1.336); model: claude-opus-5-5 (configured and last served, per get_session; effort high); script: src/23b_check_headline.py; MIXED FILE: the '## Step 2' section and the 'step 2 failing rules' count in the Summary line are from a re-run of step 2 alone on 4 Dec 2026 (--step2-only, after the rule-2 fix); every other line is kept unchanged from this file at commit b579576 (full run of 3 Dec 2026)
Run 1, stage 2b: checking-results skill on the headline (late x prepared, main sample B). Steps 1-5 by this script; steps 6-8 in results/14b_check_headline.md.

## Step 1. Recount every filter (plain csv code, not src/20) vs the printed counts
| filter (stage 0, src/21) | recount | printed in results/12 at a3cd4cd | equal |
|---|---|---|---|
| half = test | [12436, 6471] | [12436, 6471] | True |
| in_main_sample (A) | [6471, 3320] | [6471, 3320] | True |
| main sample B | [3320, 2197, 93, 57] | [3320, 2197, 93, 57] | True |

| model (stage 2, src/23) | recount: file -> sample -> model sample (speeches) | printed in results/14 at a86bb8a | equal | period x type cells equal |
|---|---|---|---|---|
| 1. Main sample B | [2197, 1687] | [2197, 1687] | True | True |
| 2. Main sample B without | [2197, 1976, 1466] | [2197, 1976, 1466] | True | True |
| 3. Main sample A | [3320, 2595] | [3320, 2595] | True | True |
Step 1 result: all counts equal.

## Step 2. data/README.md Rules on data/derived/ (own code)
| rule | check | result | violating rows | note |
|---|---|---|---|---|
| 1 | speech_id unique | pass | 0 |  |
| 2 | speaker_id and sitting_id non-empty | pass | 0 |  |
| 2 | non-numeric idPersona turns reported per sitting (results/03_parse_counts.csv, full build) | pass | 0 | turns with non-numeric idPersona in turns.csv: 4 in 4 sittings; in the per-sitting file: 4 in 4 sittings, file covers 309 sittings; sittings whose count differs or is missing: 0 |
| 3 | sitting_id of every speech exists in sittings.csv | pass | 0 |  |
| 4 | sitting_date inside its legislature's dates | pass | 0 |  |
| 4 | sitting_date equals the list-page date (sittings.csv sitting_date_list) | pass | 0 |  |
| 5 | period matches sitting_date | pass | 0 |  |
| 6 | n_tokens >= 150 | pass | 0 |  |
| 7 | role = deputy | pass | 0 |  |
| 8 | each speaker_id has one half | pass | 0 |  |
| 9 | speech_type one of the four labels | pass | 0 |  |
| 10 | marker_rate empty or >= 0 | pass | 0 | non-empty marker_rate cells: 0 (the column is never filled; run 1 keeps marker counts in results/12) |
| 11 | every sampled sitting has >= 1 speech, or is listed with a reason (results/03_sittings_without_speeches.csv) | pass | 0 | sampled sittings 310; without a speech 7; listed with a reason 7 |
| 12 | no speaker name (full name, or a name token of >= 4 characters) in columns other than text, stage_directions, phase | pass | 0 | rows with a hit by column: none |
| 13 | paren_type one of group / role / government / other.unclear | pass | 0 |  |
| 13 | every distinct label of turns.csv classified in data/derived/label_classes.csv | pass | 0 | distinct labels 237 |
| 14 | speaker_id <-> speaker_key one-to-one in the lookup | pass | 0 |  |
| 15 | speaker_key numeric | pass | 0 |  |

## Step 3. Headline recomputed by a script that shares no code (src/23_check_main_test.py)
| quantity | src/23 (via src/20), full precision | src/23_check_main_test.py (results/14_main_test_check.md at b3a38a0, 6 decimals) | difference |
|---|---|---|---|
| b of late x prepared | 0.04073516 | 0.040735 | 1.57e-07 |
| SE, G/(G-1) | 0.05836008 | 0.058360 | 8.46e-08 |
| exp(b) - 1 | 4.1576% | 4.1576% | |
Caveat: independent in code, not in library: both use statsmodels' Poisson GLM.

## Step 4. Period labels shuffled across the model speeches of B (500 draws, seed 20595)
Draws: 500; failed fits: 0; used: 500. Shuffled b of late x prepared: mean -0.0035, SD 0.0587, 2.5% -0.1200, 97.5% 0.1042.
Real b = 0.0407: share of shuffled b below it 0.766; two-sided p = (1 + #|b_shuf| >= |b_real|) / (1 + draws) = 0.501.
Reading: the shuffle breaks any link between period and the outcome; the shuffled distribution is centred near 0 if the model code introduces no artefact. The real estimate is not significant on the clustered SE either, so there is no effect here that should 'disappear'; the step checks the code, not the effect.

## Step 5. Post-cutoff text in committed files; test half before FROZEN
(a) turns.csv: 28099 turns dated after 2022-11-29, 28934 on or before (text and stage directions, every role); distinct 10-token sequences after the cutoff 4990439, of which never seen before it 4971996.
    committed text files scanned: 149 (data/raw excluded); files containing a post-cutoff-only 10-token sequence: 1: results/03_label_classes.csv (17 sequences)
(b) scripts in src/ at 57c5ecb^ (before the marker list was FROZEN) that read the speech text, and whether they filter half = derivation (mechanical listing):
| script | reads a text field | mentions half / derivation |
|---|---|---|
| src/02_parse_sample.py | True | False |
| src/03_build_sample_speeches.py | True | False |
| src/07_full_build.py | True | True |
| src/08_rule_checks.py | True | True |
| src/09_hand_label_sample.py | True | True |
| src/10_hand_label_agreement.py | True | False |
| src/11_disagreement_review.py | True | False |
| src/13_hand_label_round2.py | True | True |
| src/16_marker_candidates.py | True | True |
| src/16_marker_candidates_v2.py | True | True |

Summary: step 1 differences 0; step 2 failing rules 0; step 3 equal within 5e-6: True; step 4 draws used 500; step 5 files with post-cutoff-only sequences 1.
