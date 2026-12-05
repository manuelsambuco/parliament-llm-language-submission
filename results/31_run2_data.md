<!-- tool: Claude Code on the web (CLI 2.1.337); model: claude-opus-5-5 (configured and last served, per get_session; effort high); script: src/31_run2_data.py; run 2 (blind to run 1) -->

# Run 2, stage 0: analysis file and main sample B

We measure marker vocabulary in speeches, not AI use. Counts only; no text is printed.

Frozen marker words read from plan.md: 50 (numbered 1..50, all distinct).

## Data checks (data/README.md rules, run on speeches.csv)

- Speeches in speeches.csv: 12436; deputies (speaker_id): 796
- Rule 1, speech_id unique: True
- Rule 6, n_tokens >= 150: violations 0
- Rule 7, role = deputy: violations 0
- Rule 5, period matches sitting_date (plan.md periods): violations 0
- Rule 8, one half per speaker_id: violations 0
- Rule 9, speech_type one of four labels: violations 0
- side values: majority 4215, opposition 7339, unknown 882

- Tokens recounted (regex \w+ on NFC lower-cased text) equal to n_tokens: 12436 of 12436
- Codebook v1 row re-implemented from codebook.md: label equal to speech_type (src/07) for 12436 of 12436 speeches; mismatches: 0
- Speeches per codebook row (all speeches, both halves): 2.1 2495; 2.12 439; 2.2 1416; 2.3 105; 2.5 14; 2.6 2234; 2.7 1418; 2.9 48; s1 1494; s3:announcements and house business 119; s3:commemoration 49; s3:end-of-sitting interventions 847; s3:government communications 1; s3:opening (before the first agenda item) 1; s3:order of business, points of order, minutes 948; s4:no-row 307; s4:no-table 501
- Speeches on a '(to verify)' mapping (rows 2.4, 2.10, 2.11, Step 3 end-of-sitting and commemoration; Manuel, 4 Dec 2026): 896, of which labelled prepared 896

## Main samples (test half)

- Test half: 6471 speeches, 396 deputies.
- Option B (plan.md Data, amendment of 3 Dec 2026): deputies with >= 1 pre speech in the XVIII legislature (sitting date <= 2022-10-12) and >= 1 late speech, any type: 57 deputies, 2197 speeches (all types).
- Option A (literal: >= 1 speech in pre and in late): 93 deputies, 3320 speeches; equal to the in_main_sample column of speeches.csv: True.
- Check against plan.md: A minus B = 36 deputies (plan.md: 36); B is a subset of A: True.
- Check against plan.md: B pre speeches of the XIX legislature (13 Oct - 29 Nov 2022): 27 (prepared 24, spontaneous 0, other types 3); plan.md: 27 (24, 0, 3).
- Check against plan.md: B deputies with both types in both pre and late: 18 (plan.md: 18).

## Model sample, main sample B (filters, rule 2)

- Start: speeches in the analysis file (both halves): 12436 (796 deputies)
- Filter: test half (plan.md Measure; the derivation half chose the markers): 12436 -> 6471 speeches (396 deputies)
- Filter: main sample B (plan.md Data): 6471 -> 2197 speeches (57 deputies)
- Filter: speech_type in prepared/spontaneous (procedural and other.unclear excluded, plan.md Test): 2197 -> 1687 speeches (57 deputies)
- Filter: deputies with zero marker words in all kept speeches (fixed effect not identified): 1687 -> 1687 speeches (57 deputies)

### Speeches and deputies by period and type (model sample B)

| period | type | speeches | deputies | tokens | markers | markers per 1,000 tokens (pooled) |
|---|---|---|---|---|---|---|
| pre | prepared | 486 | 56 | 472907 | 7592 | 16.054 |
| pre | spontaneous | 288 | 40 | 112843 | 1943 | 17.219 |
| pre | both | 774 | 57 | 585750 | 9535 | 16.278 |
| ramp | prepared | 318 | 53 | 306669 | 5054 | 16.480 |
| ramp | spontaneous | 190 | 34 | 80063 | 1486 | 18.560 |
| ramp | both | 508 | 53 | 386732 | 6540 | 16.911 |
| late | prepared | 267 | 55 | 224591 | 4578 | 20.384 |
| late | spontaneous | 138 | 22 | 53202 | 1146 | 21.541 |
| late | both | 405 | 55 | 277793 | 5724 | 20.605 |

Pooled rates are for reading only; they mix deputies and are not the model estimates.

- Deputies in the model sample: 57; with a kept speech in both pre and late: 55 (Q1).
- Deputies with both types in both pre and late (identify late x prepared within deputy): 18; deputies with a single speech type: 9
- side in the model sample: majority 457, opposition 1124, unknown 106

### Speeches and deputies by half-year (model sample B; Q1)

| half-year | speeches | prepared | spontaneous | deputies |
|---|---|---|---|---|
| 2019H1 | 124 | 53 | 71 | 38 |
| 2019H2 | 89 | 61 | 28 | 33 |
| 2020H1 | 110 | 51 | 59 | 37 |
| 2020H2 | 102 | 90 | 12 | 40 |
| 2021H1 | 110 | 55 | 55 | 33 |
| 2021H2 | 84 | 60 | 24 | 31 |
| 2022H1 | 97 | 70 | 27 | 34 |
| 2022H2 | 58 | 46 | 12 | 33 |
| 2023H1 | 165 | 117 | 48 | 49 |
| 2023H2 | 105 | 59 | 46 | 40 |
| 2024H1 | 67 | 47 | 20 | 35 |
| 2024H2 | 171 | 95 | 76 | 44 |
| 2025H1 | 124 | 63 | 61 | 34 |
| 2025H2 | 116 | 81 | 35 | 42 |
| 2026H1 | 108 | 81 | 27 | 41 |
| 2026H2 | 57 | 42 | 15 | 30 |

Half-year bins: by sitting date; 30 Nov - 31 Dec 2022 (ramp) is in 2023H1 (plan.md Test); 2022H2 holds pre sittings only; 2026H2 is Jul-Sep 2026.

## Option A model sample (sensitivity only)

- Start: speeches in the analysis file (both halves): 12436 (796 deputies)
- Filter: test half (plan.md Measure; the derivation half chose the markers): 12436 -> 6471 speeches (396 deputies)
- Filter: main sample A (plan.md Data): 6471 -> 3320 speeches (93 deputies)
- Filter: speech_type in prepared/spontaneous (procedural and other.unclear excluded, plan.md Test): 3320 -> 2595 speeches (93 deputies)
- Filter: deputies with zero marker words in all kept speeches (fixed effect not identified): 2595 -> 2595 speeches (93 deputies)

Wrote data/derived/run2_analysis.csv (12436 rows, no text column; gitignored).
