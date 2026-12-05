# Hand-label round 2: learnings (1 Dec 2026)

Session: Claude Code on the web (CLI 2.1.333), model `claude-opus-5-5`, effort high, branch `claude/hand-labels-round2-prep-9xvhuk`. Numbers come from `results/05_hand_label_round2_stdout.txt` and `results/05_hand_label_round2_strata.csv` (`src/13_hand_label_round2.py`).

## Order of events (pre-registration first)
1. Offline rebuild: `env -u UV_NATIVE_TLS uv run python src/04_full_download.py --offline` (exit 1 expected, 18-0474 missing, 0 requests), `05_full_parse.py`, `07_full_build.py`. speeches.csv SHA-256 `c2eba8ec…`, as on 30 Nov; `09 --check` True; `git status` clean.
2. Pre-registration written in `plan.md` (Verification, item 6) and `codebook.md` ("Hand-label round 2"), committed **and pushed** as 7125774 before `src/13` existed. The git history is the proof of the order.
3. `src/13` written and run; label file, strata file and stdout committed afterwards.

## Pipeline
- `src/13_hand_label_round2.py` imports `load()`, `stratum_of`, `STRATA`, `write_file`, `check_file` from 09. 09 is untouched, because 10, 11 and 12 import its `draw()`.
- It repeats 09.draw()'s calls for parts 1 and 2, asserts they equal `09.draw()` and both committed files, then continues the same `random.Random(20595)`.
- `uv run python src/13_hand_label_round2.py --check` checks all three label files against the draw (True). A plain re-run never rewrites the round-2 file. Deleting it and re-running gives the same SHA-256 (checked).
- The quotas are computed by largest remainder from the pool left after the 100 and asserted equal to the pre-registered 14 / 9 / 2 / 25. If the pool ever changes, the script stops instead of drawing.

## Numbers
- Pool: 2704 → 2604 after excluding the 100 already labelled. Left per stratum: row 2.6 514, row 2.7 354, other spontaneous 88, prepared 1648.
- Exact shares of 25: 13.441 / 9.257 / 2.301 → 14 / 9 / 2 (no tie).
- 3 round-2 speeches are also in `labels/hand_labels_input.csv` (never labelled; not excluded, as before).
- Longest text 22,849 characters, under Excel's cell limit.

## Blinding
- The label file has only `speech_id;text;label`. Stratum, rule label, heading and speaker of each round-2 speech are written nowhere and were never printed. `draw_round2()` rebuilds them in memory for the later analysis.
- Name check: 0 lookup-name tokens in the new stdout and strata files; in src/13 the only one is "manuel" (from "Ask Manuel." in the STOP messages), as in earlier sessions.

## Mistakes in this session (logged in `mistakes.md`)
- While planning, I sent a command that would have printed the start of a speech text from `labels/hand_labels_input.csv`. The permission check blocked it; nothing was printed. Lesson: to inspect a label file, print `list(row.keys())` and counts only, never `head`.
- The first version of the strata file had round-2 weights computed from the pool left after the 100, against the pre-registered N_h = full pool. I caught it before committing and fixed it. Lesson: after writing any weight, re-read the pre-registration line by line.

## For the analysis session (not done here)
- a and b use the 50 new labels plus rows 21–50 of `labels/hand_labels_50_part2.csv`. Stratum counts in rows 21–50 are random (part 2 was shuffled), so n_h of the combined set must be computed, not assumed.
- With 2 "other spontaneous" speeches in round 2, that stratum's share in b rests mostly on rows 21–50 of part 2 (weight 114 of 1030 among the spontaneous strata). b alone from the 50 new labels will be noisy there.
- a − b near zero makes the corrected estimate explode. That is why the bootstrap counts draws with a − b ≤ 0 (plan.md item 6).
- `src/10` should not be re-run just to check: it rewrites committed results.

## Open (for Manuel)
- Label `labels/hand_labels_round2.csv` under the delivery criterion only, top to bottom, without going back. Save as "CSV UTF-8".
- Review the choices marked pending in `mistakes.md` (end of file).
