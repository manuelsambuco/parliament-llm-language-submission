# tool: Claude Code on the web (CLI 2.1.336); model: claude-opus-5-5 (configured and last served, per get_session; effort high); script: src/21_stage0_data.py
Inputs
- data/derived/speeches.csv SHA-256 64b778d4d5a328af3dc8aa67c7c714be1536583de6cf39a74ce04464faaed18a
  first 16 characters equal 64b778d4d5a328af (docs/mde-learnings.md at commit c2f2edf, the longest value recorded in any commit; no commit holds the full hash): True
- frozen marker words read from plan.md at HEAD: 50 (FROZEN, numbered 1..50)
- consistency check (run), not a correctness check: codebook v1 label recomputed by src/09's function differs from speech_type (built by src/07 with the same rules): 0 of 12436 speeches (circular for Step 1, as noted in src/09)
- reproducibility check (run), not a correctness check: codebook rows whose speech count differs from results/03_codebook_rows.csv at commit d17e904 (src/07's own output from the same raw files): 0 of 23 rows compared

Filters (rows before -> after, reason)
1. half = test: 12436 -> 6471 speeches
   consistency check (run), circular: half recomputed from speaker_key with src/07's own half_of() for 396 speakers; not in the test half: 0 (shows the column was not altered, not that the split is right)
2. in_main_sample (>= 1 speech in pre and >= 1 in late, any type; plan.md Data): 6471 -> 3320 speeches
   consistency check (run), circular: deputies of the test half with a speech in pre and in late, recomputed with src/07's definition: 93; distinct speakers in the main sample: 93; equal: True (it does not test the definition: see results/12b_main_sample_options.md)
3. main sample B (>= 1 pre speech in the XVIII legislature, before 2022-10-13, and >= 1 in late; plan.md Data amendment): 3320 -> 2197 speeches; deputies 93 -> 57. Not a filter of the file: rows of A are kept and flagged main_B = 0 or 1 (A is the sensitivity superset).
   XIX pre speeches (13 Oct - 29 Nov 2022) of B deputies, kept in pre (plan.md amendment, limit): 27; prepared 24, spontaneous 0, procedural 0, other.unclear 3; expected from the amendment text 27 = 24 prepared, 0 spontaneous, 3 other: True
   consistency check (run), circular: token count equal to n_tokens: 3320 of 3320 (same \w+ tokeniser that built n_tokens in src/02; it shows only that the text was read whole)
Wrote results/12_analysis_test_half.csv (3320 rows, 93 deputies) and data/derived/run1_index.csv (not committed)
   check (run): every row and every column except main_B equal to results/12_analysis_test_half.csv at commit fe66e61: True

Analysis file, counts. No marker rate is printed in stage 0, but the file holds marker_count and n_tokens for every speech: the test-half outcome is computable from the commit that added this file (9c5e6c9) on.

### main sample B (main_B = 1), the main sample
| period | prepared | spontaneous | procedural | other.unclear | all |
|---|---|---|---|---|---|
| pre | 486 | 288 | 68 | 68 | 910 |
| ramp | 318 | 190 | 83 | 103 | 694 |
| late | 267 | 138 | 97 | 91 | 593 |
| all | 1071 | 616 | 248 | 262 | 2197 |

| period | side majority | side opposition | side unknown |
|---|---|---|---|
| pre | 228 | 465 | 81 |
| ramp | 133 | 370 | 5 |
| late | 96 | 289 | 20 |
(prepared and spontaneous speeches only)
Codebook flags, prepared and spontaneous speeches: row27 = 1: 221 (all spontaneous); to_verify = 1: 115 (all prepared); by period, row27 {'pre': 111, 'ramp': 82, 'late': 28}, to_verify {'pre': 35, 'ramp': 43, 'late': 37}
Deputies: 57; with a prepared or spontaneous speech: 57; with both types in both pre and late: 18 (before the zero-marker filter of the models)

### main sample A (all rows), sensitivity superset
| period | prepared | spontaneous | procedural | other.unclear | all |
|---|---|---|---|---|---|
| pre | 524 | 288 | 68 | 72 | 952 |
| ramp | 613 | 404 | 117 | 175 | 1309 |
| late | 475 | 291 | 155 | 138 | 1059 |
| all | 1612 | 983 | 340 | 385 | 3320 |

| period | side majority | side opposition | side unknown |
|---|---|---|---|
| pre | 243 | 488 | 81 |
| ramp | 210 | 802 | 5 |
| late | 144 | 602 | 20 |
(prepared and spontaneous speeches only)
Codebook flags, prepared and spontaneous speeches: row27 = 1: 358 (all spontaneous); to_verify = 1: 198 (all prepared); by period, row27 {'pre': 111, 'ramp': 189, 'late': 58}, to_verify {'pre': 39, 'ramp': 85, 'late': 74}
Deputies: 93; with a prepared or spontaneous speech: 93; with both types in both pre and late: 18 (before the zero-marker filter of the models)

Deputies with both types in both pre and late: A 18, B 18; same set: True
Cross-check (run) of main_B against option B of results/12b_main_sample_options.md at commit fe66e61 (deputies, speeches all types, prepared or spontaneous, six period x type cells, deputies with both types in pre and late): equal: True (57 deputies, 1687 prepared or spontaneous, 18 with both types in pre and late). Not independent: same definition, src/20 and src/16.

questions.md Q1: speeches and deputies per half-year (counts only)
| half-year | all: speeches | all: deputies | test half: speeches | test half: deputies | main A: speeches | main A: deputies | main A prepared: speeches / deputies | main A spontaneous: speeches / deputies |
|---|---|---|---|---|---|---|---|---|
| 2019H1 | 921 | 304 | 474 | 156 | 142 | 38 | 53 / 26 | 71 / 23 |
| 2019H2 | 784 | 329 | 413 | 167 | 109 | 36 | 61 / 30 | 28 / 13 |
| 2020H1 | 749 | 273 | 343 | 129 | 131 | 37 | 51 / 32 | 59 / 22 |
| 2020H2 | 733 | 307 | 365 | 155 | 119 | 41 | 90 / 38 | 12 / 8 |
| 2021H1 | 937 | 306 | 484 | 156 | 135 | 36 | 55 / 27 | 55 / 14 |
| 2021H2 | 697 | 260 | 348 | 136 | 100 | 32 | 60 / 28 | 24 / 12 |
| 2022H1 (ref.) | 903 | 274 | 448 | 142 | 108 | 36 | 70 / 32 | 27 / 15 |
| 2022H2 | 459 | 267 | 223 | 134 | 108 | 69 | 84 / 62 | 12 / 9 |
| 2023H1 | 1023 | 279 | 562 | 146 | 388 | 84 | 223 / 80 | 88 / 39 |
| 2023H2 | 867 | 245 | 432 | 127 | 288 | 73 | 114 / 55 | 106 / 39 |
| 2024H1 | 542 | 205 | 284 | 106 | 188 | 67 | 92 / 53 | 35 / 23 |
| 2024H2 | 1166 | 259 | 628 | 136 | 445 | 79 | 184 / 68 | 175 / 44 |
| 2025H1 | 643 | 202 | 354 | 97 | 272 | 66 | 114 / 54 | 111 / 30 |
| 2025H2 | 882 | 242 | 478 | 119 | 322 | 73 | 147 / 67 | 92 / 25 |
| 2026H1 | 743 | 227 | 416 | 113 | 301 | 71 | 144 / 62 | 47 / 19 |
| 2026H2 | 387 | 165 | 219 | 88 | 164 | 60 | 70 / 41 | 41 / 23 |
| total | 12436 | 796 | 6471 | 396 | 3320 | 93 | 1612 | 983 |
Deputies counted once per half-year; the total row counts distinct deputies over the whole window. Main A = literal main sample (sensitivity superset).

Main sample B (the main sample), test half:
| half-year | speeches | deputies | prepared: speeches / deputies | spontaneous: speeches / deputies |
|---|---|---|---|---|
| 2019H1 | 142 | 38 | 53 / 26 | 71 / 23 |
| 2019H2 | 109 | 36 | 61 / 30 | 28 / 13 |
| 2020H1 | 131 | 37 | 51 / 32 | 59 / 22 |
| 2020H2 | 119 | 41 | 90 / 38 | 12 / 8 |
| 2021H1 | 135 | 36 | 55 / 27 | 55 / 14 |
| 2021H2 | 100 | 32 | 60 / 28 | 24 / 12 |
| 2022H1 (ref.) | 108 | 36 | 70 / 32 | 27 / 15 |
| 2022H2 | 66 | 33 | 46 / 29 | 12 / 9 |
| 2023H1 | 213 | 52 | 117 / 49 | 48 / 23 |
| 2023H2 | 152 | 42 | 59 / 31 | 46 / 20 |
| 2024H1 | 104 | 40 | 47 / 30 | 20 / 16 |
| 2024H2 | 225 | 46 | 95 / 37 | 76 / 22 |
| 2025H1 | 153 | 38 | 63 / 30 | 61 / 16 |
| 2025H2 | 166 | 45 | 81 / 41 | 35 / 12 |
| 2026H1 | 182 | 43 | 81 / 38 | 27 / 10 |
| 2026H2 | 92 | 37 | 42 / 25 | 15 / 11 |
| total | 2197 | 57 | 1071 | 616 |

Deputies with >= 1 speech in pre and >= 1 in late (literal, A): all speeches 188 of 796 speakers; test half 93 of 396; derivation half 95 of 400.
Deputies with >= 1 pre speech in the XVIII and >= 1 speech in late (B): all speeches 118; test half 57; derivation half 61.

Choices plan.md does not cover (listed for Manuel)
- The file keeps all speech types and the ramp period; the models filter to prepared and spontaneous (plan.md Test), so R can reproduce every filter.
- No speech_id, speaker_id or sitting_date in the committed file (Manuel, run 1 plan). This is NOT anonymisation: row follows speech_id order, and halfyear + n_tokens + speech_type identify most speeches in the public record (2,569 of 3,320 rows are unique on halfyear + n_tokens alone, counted in the stage-0 review); speaker_id, an unsalted truncated SHA-256 of the public idPersona, would be reversible. The two placebo stages need the date only through two cut-offs, so two 0/1 flags replace it (1 for every sitting on or after the fake launch date, also outside pre; stage 4 uses pre rows only).
- to_verify = codebook v1 rows 2.4, 2.10, 2.11 and Step 3 end-of-sitting interventions and commemoration (Manuel). Step 3 'government communications' is labelled prepared without '(to verify)' in codebook v1, the same situation as row 2.4: not flagged; a limit of the to-verify robustness check.
- halfyear: calendar half-year of the sitting date, except ramp sittings of 30 Nov - 31 Dec 2022, which go to 2023H1 (plan.md Event study); 2026H2 holds Jul - Sep 2026 only.
- Q1 counts are given for all speeches (both halves), the test half, main sample A (sensitivity superset) and main sample B (the main sample), with prepared / spontaneous within A and B. Deputies 'in both pre and late' are counted with the literal definition (>= 1 final speech in pre and in late, as in_main_sample of src/07) and with the definition of B (>= 1 pre speech in the XVIII and >= 1 speech in late).
- One file for both samples: the rows are main sample A (needed for the stage-2 sensitivity line) and the 0/1 column main_B marks main sample B (plan.md Data amendment); every model filters main_B = 1 except the A sensitivity line. main_B is appended as the last column; every other column and row is unchanged from the file at commit fe66e61.
- main_B: the deputy has >= 1 pre speech with legislature = 18 (asserted equal to sitting date before 13 Oct 2022) among the final speeches (>= 150 tokens, any type) and is in A (>= 1 speech in late). Option B counts are checked against results/12b_main_sample_options.md at commit fe66e61, written by src/21b in this session from the same definition and shared code: a cross-check between two scripts, not an independent test.
