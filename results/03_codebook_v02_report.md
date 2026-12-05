# tool: Claude Code on the web (CLI 2.1.327); model: claude-opus-5-5 (configured and last served, per get_session; effort high)

# Codebook v0.2 rebuild report (18 Nov 2026)

What this session did: applied Step 2 of `codebook.md` v0.2 (keyword rules, in order, with row 2.0 added by Manuel), rebuilt the speeches with no downloads, and reran the rule checks. It computed no word frequencies, built no marker list, and printed no speech text, names or heading text.

Sources. Each number below comes from one of these files:
- [B] `results/03_build_stdout.txt`: `src/05_full_parse.py`, `src/07_full_build.py`, `src/08_rule_checks.py`, in that order
- [R] `results/03_codebook_rows.csv`, [U] `results/03_unmapped_headings.csv`, [K] `results/03_power_check.csv`: `src/07_full_build.py`
- [C] `results/03_rule_checks.csv`, [W] `results/03_sittings_without_speeches.csv`: `src/08_rule_checks.py`
- v0.1 numbers: `results/03_build_report.md` (commit d9fc5d9)

## 1. What did not change

- The rebuild reproduces Phase 3 exactly, apart from the labels: 57033 turns, 12436 speeches, 796 speakers, 188 speakers in the main sample, with the same period and side counts [B]. A scratch comparison with a build made by the v0.1 script found the same speech_ids in the same order. Every column except `speech_type` was identical. That check is not in a results file.
- `labels/hand_labels_input.csv` was not rewritten. The script now only compares it with the draw: same 150 speech_ids in the same order [B].

## 2. Speeches labelled by each codebook row [R]

Final speeches (at least 150 tokens). In brackets: deputy speeches before the 150-token filter.

| row | label | final speeches |
|---|---|---|
| step 1, first speech on the question | prepared | 1029 (1233) |
| step 1, later speech | spontaneous | 465 (496) |
| 2.0 annunzio | procedural | 0 (1) |
| 2.1 dichiarazioni di voto | prepared | 2495 (2967) |
| 2.2 linee generali | prepared | 1416 (1500) |
| 2.3 pregiudizial | prepared | 105 (119) |
| 2.4 comunicazioni del governo, informativa | prepared (to verify) | 0 (0) |
| 2.5 replic | spontaneous | 14 (61) |
| 2.6 articol, emendament | spontaneous (to verify) | 2234 (4796) |
| 2.7 ordini del giorno | spontaneous (to verify) | 1418 (2859) |
| 2.8 fatto personale | spontaneous | 0 (0) |
| 2.9 votazion, scrutini, … | procedural | 48 (78) |
| 2.10 fine seduta | prepared (to verify) | 0 (0) |
| 2.11 commemora, lutto | prepared (to verify) | 0 (0) |
| 2.12 discussione | prepared | 439 (486) |
| step 3, announcements and house business | procedural | 119 (124) |
| step 3, commemoration | prepared (to verify) | 49 (51) |
| step 3, end-of-sitting interventions | prepared (to verify) | 847 (936) |
| step 3, government communications | prepared | 1 (5) |
| step 3, opening | procedural | 1 (4) |
| step 3, order of business, points of order, minutes | procedural | 948 (1254) |
| step 4, phase heading matched no row | other.unclear | 307 (370) |
| step 4, no phase heading, agenda type not in table | other.unclear | 501 (603) |

## 3. Speeches per label [B]

| label | v0.1 | v0.2 |
|---|---|---|
| prepared | 4583 | 6381 |
| spontaneous | 498 | 4131 |
| procedural | 1070 | 1116 |
| other.unclear | 6285 | 808 |

- 5477 speeches changed label, all of them from other.unclear: 1798 to prepared, 3633 to spontaneous and 46 to procedural. No speech that v0.1 had labelled changed its label [B].
- **Most spontaneous speeches now rest on "to verify" rows.** Rows 2.6 and 2.7 give 2234 + 1418 = 3652 of the 4131 spontaneous speeches [R]. If the hand labels move these rows to prepared, spontaneous speeches drop back to a few hundred. The power check below depends on that decision.
- Rows 2.4, 2.8, 2.10 and 2.11 labelled no speech [R]. I am not sure why 2.4 catches nothing. Speeches after government communications may sit under a plain "discussione" heading (row 2.12) or under no phase heading (step 3). I did not inspect this.

## 4. Still other.unclear [B, U]

- 808 final speeches.
- 307 sit under a phase heading that matched no row, in **9 distinct normalised headings**. The largest holds 262 speeches; the rest hold 20 or fewer each. No row is masked [U].
- 501 have no phase heading and an agenda type that Step 3 does not cover. They fall under 2 agenda types: other.unclear (389) and debate on an item (112) [U].
- `results/03_unmapped_headings.csv` now has 11 rows plus the question-items row, written with the same masking as before. I did not print it; read it for the headings.

## 5. Power check, derivation half [K]

Speeches of at least 150 tokens. In brackets: speakers, then speeches in the main sample.

| period | prepared | spontaneous | procedural | other.unclear |
|---|---|---|---|---|
| pre | 1674 (305; 439) | 1030 (197; 309) | 229 (85; 67) | 152 (86; 51) |
| ramp | 834 (167; 528) | 580 (101; 383) | 142 (51; 120) | 136 (60; 110) |
| late | 605 (159; 363) | 313 (80; 204) | 169 (54; 131) | 101 (57; 66) |

Spontaneous speeches in late: 313 from 80 speakers, 204 of them in the main sample. Under v0.1 the figures were 76, 45 and 48. Section 3 explains why these numbers still depend on the "to verify" rows.

## 6. Checks

- Rule checks [C]: all pass except rule 11. There, 7 sampled sittings have no speech, each listed with a reason [W].
- Rule 12 now excludes `stage_directions` and `phase` (data/README.md, as you decided). It passes with 0 violations. Surname tokens are still counted in the two excluded columns: `stage_directions` 1356 speeches, `phase` 148, the same as before [C].
- One change in [W]: 18-0474 now reads "report not available (missing)" instead of "(failed:403)". `sittings.csv` was rebuilt offline (`src/04_full_download.py --offline`), and that mode does not know the HTTP status of the failed download. Nothing else in [W] changed.
- Step 2 searches the normalised phase heading (brackets removed, text before " - "), as v0.1 did. Searching the raw heading would change the row for 40 deputy speeches (counted before the 150-token filter) [B].
- No speech reaches row 2.6 only because "articol" occurs inside "particol…": 0 [B].
- Changed results files scanned for lookup full names and surname tokens: 0 hits. This check is not in a results file.
