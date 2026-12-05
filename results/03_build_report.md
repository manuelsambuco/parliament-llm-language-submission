# tool: Claude Code on the web (CLI 2.1.326); model: claude-opus-5-5 (configured and last served, per get_session; effort high)

# Phase 3 build report: full sample (17 Nov 2026)

> **Note added 18 Nov 2026 (codebook v0.2 rebuild):** the speech_type counts in section 3, all of section 5 and the power check in section 6 describe codebook v0.1 and are superseded by `results/03_codebook_v02_report.md`. Rule 12 in section 4 now passes, because data/README.md now excludes `stage_directions` and `phase` from the check. The other numbers are unchanged. The text below is left as written on 17 Nov.

What this session did: downloaded the sampling frame and the sampled reports, parsed them into speeches by the rules in `plan.md`, `data/README.md` and `codebook.md` v0.1, and ran the checks. It computed no word frequencies, built no marker list, and printed no speech text.

Sources. Each number below comes from one of these files:
- [D] `results/03_download_stdout.txt` and [R] `results/03_download_retry_stdout.txt`: `src/04_full_download.py`
- [F] `results/03_sample_frame.csv`: `src/04_full_download.py`
- [B] `results/03_build_stdout.txt`: `src/05_full_parse.py`, `src/07_full_build.py`, `src/08_rule_checks.py` (in that order)
- [P] `results/03_parse_counts.csv`: `src/05_full_parse.py`
- [C] `results/03_rule_checks.csv` and [W] `results/03_sittings_without_speeches.csv`: `src/08_rule_checks.py`
- [U] `results/03_unmapped_headings.csv`, [A] `results/03_unclear_agenda_items.csv`, [K] `results/03_power_check.csv`, [L] `results/03_label_classes.csv`: `src/07_full_build.py`
- [S] `data/side_table.csv`: `src/06_draft_side_table.py`. This one is a data file, not a results file.

## 1. Frame and sample

- List pages: 94 needed (leg18 Jan 2019 – Oct 2022, leg19 Oct 2022 – Sep 2026), 7 already cached, 87 fetched, 0 failed [D].
- Frame: 1352 distinct sittings. None appears on more than one month's page, none has two dates, none falls outside the study window or its legislature [D].
- Six `sedNNNN` references on list pages carry no ePub date [D]. I checked them by hand: all six are links into a later sitting's report, and each of those sittings is in the frame from its own month's page. This check is not in a results file.
- All 31 quarters 2019Q1–2026Q3 have sittings. Every quarter has at least 10, so 310 sittings were sampled (10 per quarter) [D, F]. The fewest available are in 2022Q3 (23) and the most in 2025Q1 (57) [F].
- Reports: 4 were cached from Phase 1 and 292 downloaded. 14 failed with HTTP 403 and 0 bytes, while other requests to the same host returned 200 [D]. I reran once with a 10 s pause: 13 came back, and `18-0474` (24 Mar 2021, 2021Q1) failed again [R]. **2021Q1 therefore has 9 sittings, not 10.** I am not sure why the server refuses that one report.
- With no network (`--offline`), the script reproduces the same frame file and the same 310 sampled sittings. This was checked in a scratch run and is not in a results file.

## 2. Parsing

- 309 reports parsed into 57033 turns. All 57033 `intervento` paragraphs are accounted for. No sitting lacks a header date, and in all 309 the report date equals the list-page date [B, P].
- 4 turns have a non-numeric idPersona, 0 turns have no link, and in 0 turns does the link's legislature differ from the sitting's [B].
- **14 continuation paragraphs (`interventoVirtuale`) have no preceding turn under the same heading**, so their text is in no speech [B, P]. Phase 1 saw none. I have not inspected them.
- Stage directions: 41273 spans removed. 16 spans have no matching `)` and are removed to the end of the paragraph (326 tokens). 4 italic segments starting with `)` are left in the text [B].
- 912 distinct speaker keys [B].

## 3. Building speeches (rows before → after, with the reason)

From [B]:

| step | removed | rows after |
|---|---|---|
| turns | | 57033 |
| merge A + PRESIDENTE (<30 tokens) + A′, same agenda_id: 5578 merges (0 cross a phase heading; 42 join parts with different labels) | | 45877 |
| drop non-numeric idPersona | 4 | 45873 |
| exclude presiding (link text PRESIDENTE) | 25294 | 20579 |
| exclude government (italic role classed government) | 2307 | 18272 |
| exclude Segretario / Segretaria | 329 | 17943 |
| drop speeches under 150 tokens | 5507 | **12436** |

- Relatore speeches kept as deputies: 930 before the 150-token filter [B], 364 in the final file [C, rule 7].
- An independent pandas reimplementation of the merge and filters gave the same counts (5578 merges, 45877 rows, 12436 speeches) and the same token total. That was a scratch script, not committed.
- Group (your new rule), on the 17943 deputy speeches before the 150-token filter: 16960 had their own bracket label; 349 took it from the deputy's nearest labelled turn in the same sitting and 608 from another sitting; 26 found none and have no group [B].
- Final file: 12436 speeches by 796 speakers. Halves (seeded hash): 400 derivation and 396 test speakers [B].
- Period: pre 6183, ramp 3598, late 2655 [B].
- speech_type (codebook v0.1): prepared 4583, spontaneous 498, procedural 1070, other.unclear 6285 [B]. **About half the speeches are other.unclear**, mostly because their phase heading is not in the step 2 table (see section 5).
- side (from the *draft* side table, provisional): opposition 6978, majority 4191, unknown 1267 [B].
- Main sample (at least one speech in pre and one in late): 188 speakers, 6091 speeches; 95 derivation and 93 test speakers [B].

## 4. Rule checks [C]

The rules of `data/README.md` pass except these two:
- **Rule 11.** 7 sampled sittings have no speech, each listed with a reason [W]: 6 contain only presiding, government or secretary turns, and 1 is `18-0474` (report not downloaded).
- **Rule 12 FAILS.** No full name appears outside `text`, but 1488 speeches have a deputy surname token in another column: `stage_directions` 1356, `phase` 148. This is an upper bound, because surnames that are also common words count too. Stage directions name deputies by design, and `phase` holds the question title under question items. Both columns are defined this way in `data/README.md`, so the conflict is in the schema, not the parser. **Decision for you:** what to do with these two columns. I changed nothing.
- My first version of the rule 12 check matched full names only and reported a pass. I tightened it before writing this report (logged in `mistakes.md`).

Rule 6b (an extra check) recounts `\w+` tokens in `text`: it matches `n_tokens` for every speech [C].

## 5. Headings the codebook rule does not cover [U, A]

- 99 normalised phase headings outside question items are not in the step 2 table. They cover 5784 final speeches, all labelled other.unclear [U].
- 1 heading row is masked as a possible proper noun or name token (1 speech) [B].
- With no phase heading, two agenda types are not in the step 3 table: other.unclear (389 speeches) and debate on an item (112) [U].
- Question items: 1494 speeches, all under a question-title heading. Step 1 covers them; the titles are not written [U].
- 110 agenda items typed other.unclear have at least one final speech (844 speeches) [A]. They are listed by sitting_id and agenda_id so you can look them up in the source; I did not print their headings.
- The largest uncovered rows hold 1379, 850, 567, 387 and 381 speeches [U]. Read the file for the headings themselves; I do not repeat them here.

## 6. Power check, derivation half [K]

Speeches of at least 150 tokens. In brackets: speakers, then speeches in the main sample.

| period | prepared | spontaneous | procedural | other.unclear |
|---|---|---|---|---|
| pre | 1232 (296; 339) | 114 (77; 34) | 207 (82; 58) | 1532 (229; 435) |
| ramp | 560 (152; 337) | 55 (36; 39) | 136 (51; 115) | 941 (140; 650) |
| late | 430 (144; 247) | 76 (45; 48) | 169 (54; 131) | 513 (118; 338) |

Spontaneous speeches are few: 76 in late from 45 speakers, of which 48 are in the main sample. These counts are **provisional**. Many other.unclear speeches will move once you extend the step 2 table, and some of them may become spontaneous. I am not sure whether the gap can be estimated. Read this table again after the codebook is extended, and before setting the smallest effect in `plan.md`.

## 7. Inputs for your checks

- `data/side_table.csv` [S]: 84 rows (group label × government); 23 majority, 15 opposition, 46 empty. Every Misto component is empty, except the Misto component of Noi Moderati under Meloni, which I set to majority because `plan.md` names Noi Moderati. Rows to look at in particular:
  - LEU-ART 1-SI under Draghi (set to majority by the rule "all groups except FdI"); and
  - the Misto components left empty, which hold many turns, e.g. MISTO-L'A.C'È under Draghi (370 turns) and MISTO-AVS under Meloni (12).
  No row has the "none" government, because none of the 13–21 Oct 2022 sittings was drawn. This was checked against `data/derived/sittings.csv` and is not in a results file.
- `labels/hand_labels_input.csv`: 150 speeches drawn from 3085 derivation-half pre-period speeches [B], in random order, with columns speech_id, text and an empty label column.
- `results/03_label_classes.csv` [L]: 237 distinct labels with their class (55 bracket group, 115 italic government, 67 italic role). The government class decides which turns are excluded, and it was approved on only 10 sittings, so it is worth a read.
