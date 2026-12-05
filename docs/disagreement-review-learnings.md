# Disagreement review and labelling drift: learnings (1 Dec 2026)

Session: Claude Code on the web (CLI 2.1.333), model `claude-opus-5-5`, effort high, branch `claude/brave-cannon-xfa104`. Numbers come from `results/04_label_drift.csv`, `results/04_label_drift_stdout.txt` and `results/04_disagreement_review_stdout.txt`.

## Pipeline
- Fresh container: `env -u UV_NATIVE_TLS uv run python src/04_full_download.py --offline` (exit 1 expected, 18-0474 missing, 0 requests), `05_full_parse.py`, `07_full_build.py`; `09_hand_label_sample.py --check` → True. speeches.csv SHA-256 `c2eba8ec…`, the same as on 30 Nov.
- `src/11_disagreement_review.py` writes `labels/disagreements_review.csv`. It never overwrites that file: on a re-run it only checks that every column except `decision` / `note` is unchanged. Re-running it after Manuel fills in the file is safe.
- `src/12_label_drift.py` writes `results/04_label_drift.csv` and the tables of `results/04_label_drift.md`. It keeps the hand-written "Reading" section below the marker line. A re-run gives byte-identical files (checked).
- Do not re-run `src/10` just to check: it rewrites committed results. `src/11` asserts that its 43 disagreements equal `results/04_hand_label_disagreements.csv`.
- Name check: the only lookup-name token in the new outputs is "MANUEL" (also part of a deputy's name). It appears because Manuel is named in the headers, so no deputy name leaked.

## Review file
- 43 rows: 20 from file 1, 23 from file 2. Sorted by codebook row: step 1 (17 rows, 13 of them rule spontaneous / Manuel prepared), 2.1 (4), 2.2 (2), 2.6 (6), 2.7 (13), step 3 (1).
- `row_in_file` is the data row (1–50). In Excel it is one row lower on screen (row_in_file + 1).
- The phase heading is empty for the 17 question-item speeches (question titles) and for the step 3 speech (it has none).

## Drift
- The file difference is in the **prepared stratum** (agree 11 / 13 → 6 / 13), not in rule-spontaneous speeches labelled prepared (15 / 37 → 14 / 37). This goes against the expectation in `docs/hand-labelling-notes.md` §3 that the drift mainly added "rule spontaneous, Manuel prepared" disagreements early on. The "lower bound" reading of 0.636 is therefore not supported. The net direction is unknown.
- Standardised agreement: file 1 0.743, file 2 0.529, difference −0.213, permutation p = 0.094. No linear trend over the 100 positions (p = 0.967).
- Block 5 (file 2, rows 1–12) stands out (agreement 0.250, expected 0.574; 7 of 9 rule-spontaneous speeches labelled prepared). I picked it out post hoc and did not test it. It is a lead for the review.

## Open (for Manuel)
- Fill in `decision` / `note` in `labels/disagreements_review.csv` (codebook point 4); then the codebook can be corrected and frozen (point 5).
- 18-0243-0173 (row 2.6, relatore reading committee opinions on amendments) is in the review file. The notes suggest a rule for this genre.
- Decide whether the "lower bound" sentence in the notes should be corrected and logged as a mistake (`mistakes.md`, last line of this session).
- The choices of this session are logged in `mistakes.md` as pending.
