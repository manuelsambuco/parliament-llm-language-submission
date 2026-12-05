# data/README.md

Status: describes the full build (309 parsed sittings, `results/03_build_report.md`). Schema planned on 17 Nov 2026 and corrected after Phase 1 (`results/01_feasibility_report.md`, 10 sample sittings); no item is open. Updated on 5 Dec 2026 after Manuel's review of this file (points listed in `mistakes.md`).

## Source format (checked in Phase 1)

- One HTML stenographic report per sitting: `https://documenti.camera.it/leg{NN}/resoconti/assemblea/html/sed{NNNN}/stenografico.htm`, UTF-8. There is no XML version at the same path (404). The dati.camera.it sitting dump holds metadata only.
- Paragraph classes:
  - `titolo`: agenda item heading
  - `sottotitolo`: phase heading within an item; under question items it holds the question's title instead
  - `intervento`: first paragraph of a turn
  - `interventoVirtuale`: further paragraphs of the same turn
  - `avviso`, `presidenza`: notices, not speech
- Every turn opens with a link to a personal page: `...getDocumento.ashx?...&idLegislatura=NN&idPersona=NNNNN...`. The link's `title` attribute contains the full name, so it is never printed.
- After the link, the speaker is shown in one of three ways:
  - `(GROUP)` in brackets: deputies speaking for a group;
  - `, Role` in italics, no brackets: government members, rapporteurs, secretaries;
  - nothing: `PRESIDENTE`.
- `PRESIDENTE` turns: the visible text has no name, but the link points to the presiding officer's own page, so their `idPersona` is a real deputy's.
- Stage directions and interjections are italic segments starting with `(`, e.g. "(Applausi …)". Some brackets close outside the italics.
- The sitting date is printed in the report header, e.g. "Seduta n. 551 di domenica 1° agosto 2021". Note the ordinal "1°".

## Files

- `data/raw/leg{NN}/sed{NNNN}.html.gz`: stenographic reports, gzipped, with content byte-identical to the download. One file per sitting. Never edited; committed.
- `data/raw/lists/leg{NN}_{YYYY}_{MM}.html.gz`: monthly sitting-list pages, gzipped, never edited, committed. The draw is reproduced from them offline. They are the sampling frame.
- `data/derived/sittings.csv`: one row per sitting in the sampling frame.
- `data/derived/speeches.csv`: one row per speech.
- `data/derived/speaker_lookup.csv`: speaker_id, speaker_key (`idPersona` from the link) and name. Never printed, never committed.
- `data/side_table.csv`: majority or opposition of each parliamentary group under each government (group × government → side), built from the table in `plan.md` (Data) and checked by Manuel; used for the column `side`.
- `data/derived/run1_index.csv`: links the file-local indexes of `results/12_analysis_test_half.csv` (`row`, `dep`) to `speech_id` and `speaker_id`. Gitignored, rebuilt by `src/21_stage0_data.py`.
- `results/12_analysis_test_half.csv`: the analysis file of the test half used by runs 1 and 3 and by the R recompute (columns below).
- `labels/`: Manuel's hand work: blind speech-type labels (`hand_labels_50.csv`, `hand_labels_50_part2.csv`, `hand_labels_round2.csv`; `hand_labels_input.csv` is the superseded first draw), the review of their disagreements (`disagreements_review.csv`), the word-by-word review of the marker candidates (`marker_review.csv`) with the second-person marks (`second_person_marks_v2.csv`, comma-separated, unlike the others), and the hand check of 15 parsed speeches (`hand_check_15.csv`).
- All `data/derived/*.csv` files are gitignored and rebuilt by the scripts from `data/raw/`. Phase 1 also writes `sample_sittings.csv`, `sample_turns.csv` and `download_log.csv`.

## Columns of speeches.csv

| Column | Meaning | Unit or values |
|---|---|---|
| speech_id | unique ID of the speech: `sitting_id` + `-` + the 4-digit number of the speech's first turn in the sitting, e.g. `18-0443-0191` | text |
| sitting_id | legislature and sitting number, e.g. `19-0005` | text |
| legislature | legislature of the sitting | 18 or 19 |
| sitting_date | date of the sitting, from the report header | YYYY-MM-DD |
| period | pre, ramp or late, as defined in `plan.md` | pre / ramp / late |
| speaker_id | stable pseudonymous ID of the speaker, derived from `idPersona` | text |
| paren_label | text in brackets after the speaker's link, as printed; empty when there is none | text |
| role_label | italic role after a comma, e.g. "Sottosegretario di Stato per …", as printed; empty when there is none | text |
| paren_type | what the label is: classified from `paren_label`, or from `role_label` when there is no bracket | group / role / government / other.unclear |
| group | parliamentary group at the time of the speech. When paren_type is group: the bracket label. Otherwise (deputy turns with no bracket label, e.g. relatori): the group of the same deputy's nearest turn with a bracket group label in the same legislature, searched among all turns of the sampled sittings; nearest = smallest date distance, then smallest turn distance within the same sitting; ties go to the earlier turn. Empty when the deputy has no such turn | text |
| side | majority or opposition at the time of the speech, from `data/side_table.csv` (group × government on the sitting date); `unknown` when it cannot be established: the group's cell in the side table is empty (e.g. Misto components), there is no government in office (13–21 Oct 2022), or the speech has no group | majority / opposition / unknown |
| role | capacity in which the speaker talks. `presiding`: the link text is exactly `PRESIDENTE` (not decided by speaker_id). `government`: the italic role is classed as government (minister, vice-minister, undersecretary, Presidente del Consiglio). `secretary`: the italic role is `Segretario` or `Segretaria`. `deputy`: everyone else, relatori included | deputy / government / secretary / presiding |
| agenda_id | code of the `titolo` agenda item the speech falls under, unique within the sitting: `A000` before the first item, then `A001`, `A002`, … in document order. The heading text is never stored (AGENTS.md rule 19) | text |
| agenda_type | class of that agenda item, from keyword rules on the heading | opening (before the first agenda item) / end-of-sitting interventions / order of business, points of order, minutes / commemoration / questions (interpellanze / interrogazioni) / government communications / election inside the Chamber / debate on an item / announcements and house business / other.unclear |
| phase | the `sottotitolo` heading the speech falls under; empty when there is none; under question items it is the question's title | text |
| speech_type | label from `codebook.md` | prepared / spontaneous / procedural / other.unclear |
| n_tokens | number of word tokens (regex `\w+`) in `text`, stage directions excluded. For the marker counts the text is also NFC-normalised and lower-cased (`plan.md`, Measure, amendments) | count, >= 150 (shorter speeches are dropped) |
| half | the deputy's half: parity of SHA-256 of `'20595:half:' + idPersona` (`src/07_full_build.py`). Deterministic and fixed per idPersona; not drawn with a seeded random generator, as the wording "at random (seed 20595)" of `plan.md` suggests | derivation / test |
| in_main_sample | speaker has speeches in both pre and late. This is main sample A of `plan.md`; since the amendment of 3 Dec 2026 the main sample is B, which exists only as the column `main_B` of `results/12_analysis_test_half.csv` | true / false |
| text | the speaker's words: turn text with stage directions removed | Italian text |
| stage_directions | the removed spans, each from the `(` that opens an italic segment to its matching `)`, joined with ` \| ` | text |
| marker_rate | never filled: `src/07_full_build.py` always writes it empty, also after the list was frozen. The analysis uses `marker_count` and `n_tokens` of `results/12_analysis_test_half.csv` | empty |

An empty cell means missing, not zero.

Decided (Manuel, 17 Nov 2026):
- **Speech unit.** A speech is one turn. Consecutive turns of the same deputy split only by a PRESIDENTE turn of fewer than 30 tokens, within the same `agenda_id`, are merged into one speech, before the 150-token filter. Chains merge into one speech, which keeps the first part's labels. Known limit: turns are not merged across a change of chair (a `presidenza` line); the hand check found this in 1 of 15 speeches (`results/22_hand_check_result.md`).
- **Stage directions.** The whole span from the `(` that opens an italic segment to its matching `)` is removed, whatever the formatting of the closing bracket. Inside such an italic segment, a later `(` opens a new span. A span with no matching `)` in its paragraph is removed to the end of the paragraph.
- **Broken speaker link.** Turns whose `speaker_key` (`idPersona`) is not numeric are dropped before building speeches and counted per sitting (full build: `results/03_parse_counts.csv`, column `n_turns_non_numeric_idpersona`; phase-1 sample: `results/02_speech_build_counts.csv`, column `dropped_non_numeric_idpersona`).

Handled (18 Nov 2026; codebook version 1 since 2 Dec 2026):
- **Phase headings.** Their wording varies, e.g. "Discussione" and "Discussione sulle linee generali". Now handled by the keyword rules of `codebook.md` version 1, Step 2 (FROZEN, 2 Dec 2026).

## Things

- Legislature: number, start date, end date (empty for the XIX, which is still in office).
- Sitting: sitting_id, date, legislature.
- Deputy: speaker_id, speaker_key (`idPersona`), half. In the phase-1 sample, `idPersona` was the same in both legislatures for all 15 deputies seen in both. Checked on the full build on 5 Dec 2026: no person in speeches.csv appears under two speaker_ids by name (`results/24_idpersona_check.md`, `src/29d_idpersona_check.py`; different spellings of one name would not be caught).
- Group: name. Its side is not a property of the group alone: it depends on the government in office (group × government → side, `data/side_table.csv`).
- Government: name, dates in office (table in `plan.md`, Data).
- Agenda item: agenda_id, agenda_type (heading text never stored).
- Speech: speech_id, text, n_tokens, speech_type.

## Relations

- A Sitting belongs to one Legislature.
- A Speech is given in one Sitting by one Deputy.
- A Speech belongs to one Agenda item of its Sitting.
- A Speech gets one Group, taken speech by speech (own bracket label, else the nearest labelled turn of the same deputy). That a Deputy sits in one Group at a time is not checked: group changes and Misto components can break it.
- A Group under a Government has one side (`data/side_table.csv`); a Speech's side is that of its Group under the Government in office on its date.
- A Speech is labelled as one speech_type.

## Rules (each is a check to run)

1. `speech_id` is unique.
2. Every speech has exactly one `speaker_id` and one `sitting_id`, neither empty. Turns whose `idPersona` is not numeric (e.g. the placeholder `xxx`) are dropped before building speeches, and their number is reported per sitting (full build: `results/03_parse_counts.csv`, column `n_turns_non_numeric_idpersona`; phase-1 sample: `results/02_speech_build_counts.csv`).
3. Every `sitting_id` in speeches.csv exists in sittings.csv.
4. `sitting_date` lies inside its legislature's dates (for the XIX: on or after its start date), and equals the date shown for the sitting on the list page.
5. `period` matches `sitting_date`.
6. `n_tokens` >= 150.
7. Every speech has `role` = deputy: presiding, government and secretary turns are excluded. Relatori (italic role Relatore/Relatrice …) have `role` = deputy and are kept.
8. Each `speaker_id` has exactly one value of `half`.
9. `speech_type` is one of the four labels.
10. `marker_rate` is empty or >= 0 (the column is always empty, so this check is trivially true).
11. Every sampled sitting has at least one speech; if not, it is listed with a reason.
12. No speaker name appears in any column of speeches.csv other than `text`, `stage_directions` and `phase`. The last two are excluded like `text` because they hold names by construction: stage directions name deputies (e.g. who interrupts), and under question items `phase` is the question's title, which can name a person. Like `text`, both stay in `data/derived/`, which is gitignored, and no script prints them.
13. `paren_type` is one of the four values; every distinct `paren_label` and `role_label` is classified in a table in `data/derived/`.
14. Each `speaker_id` maps to exactly one `speaker_key` in the lookup, and vice versa.
15. `speaker_key` is numeric.
16. Added 5 Dec 2026, not yet run: `side` equals the value of `data/side_table.csv` for the speech's group and government, or `unknown` for the documented reasons.
17. Added 5 Dec 2026: the number of speeches with an empty `group` is reported. Run 5 Dec 2026: 13 of 12,436 (11 pre in the XVIII, 2 late) (`results/25_rule_checks_17_19.md`, `src/29e_rule_checks_17_19.py`).
18. Added 5 Dec 2026: `agenda_id` matches `A` followed by three digits. Run 5 Dec 2026: 0 violations (`results/25_rule_checks_17_19.md`).
19. Added 5 Dec 2026: `in_main_sample` is true exactly for speakers with at least one pre and one late speech. Run 5 Dec 2026: 0 violations (`results/25_rule_checks_17_19.md`).
20. Added 5 Dec 2026, not yet run: rebuilding `speaker_lookup.csv` from `data/raw/` twice gives the same file (AGENTS.md rule 16).

## Analysis file of the test half: `results/12_analysis_test_half.csv`

Written by `src/21_stage0_data.py` (run 1). First line: rule-15 header (read with `skip = 1`). One row per speech of the test half, literal main sample A, all speech types and periods; no text, no names, no speech_id or speaker_id. Not anonymised: row order follows speech_id, and half-year, tokens and type identify most speeches in the public record.

| Column | Meaning |
|---|---|
| row | 1..N in speech_id order (link to speech_id in `data/derived/run1_index.csv`) |
| dep | file-local deputy index `D001`… in sorted speaker_id order |
| period | pre / ramp / late |
| halfyear | calendar half-year of the sitting, except that ramp sittings of 30 Nov – 31 Dec 2022 go to 2023H1; 2022H2 holds only pre sittings; 2026H2 is July–September |
| placebo_post_2019, placebo_post_2020 | 1 if the sitting is on or after 30 Nov 2019 (2020) |
| speech_type | codebook version 1 label |
| row27 | 1 if the speech is labelled by codebook row 2.7 |
| to_verify | 1 if the speech is labelled by a mapping marked "(to verify)" in codebook version 1 (rows 2.4, 2.10, 2.11, Step 3 end-of-sitting and commemoration) |
| side | majority / opposition / unknown |
| n_tokens | as in speeches.csv |
| marker_count | occurrences of the 50 frozen marker words (regex `\w+`, NFC, lower-case) |
| main_B | 1 if the deputy is in main sample B (a pre speech in the XVIII and a late speech) |
