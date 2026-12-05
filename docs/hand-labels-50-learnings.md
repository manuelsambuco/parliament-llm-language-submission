# Hand labels, 50 speeches: learnings (18 Nov 2026)

Session: Claude Code on the web (CLI 2.1.327), model `claude-opus-5-5`, effort high. Numbers are in `results/03_hand_label_stdout.txt` and `results/03_hand_label_strata.csv`.

## Pipeline
- Fresh container: `src/04_full_download.py --offline` (exit 1 is expected), `src/05_full_parse.py`, `src/07_full_build.py`, stdout to the scratchpad. Committed files stay byte-identical, so nothing in `results/` needs re-committing.
- Then `uv run python src/09_hand_label_sample.py > results/03_hand_label_stdout.txt`. It refuses to overwrite `labels/hand_labels_50.csv`; `--check` confirms the file equals the draw (True on 18 Nov). Rebuilding the file after deleting it gives the same SHA-256.
- `unset UV_NATIVE_TLS` before `uv run`, or its deprecation warning lands in captured output.

## Draw
- Pool 2704 = 3085 derivation-half pre speeches minus 381 procedural / other.unclear. Strata: row 2.6: 538; row 2.7: 378; other spontaneous: 114; prepared: 1674. Weights per sampled speech range from 8.8 to 128.8, so the reweighted agreement is dominated by the 13 prepared speeches.
- `speeches.csv` does not store the codebook row. 09 recomputes it with 07's functions and checks it against `speech_type` and `results/03_codebook_rows.csv`. A future agreement script should import `draw()` from 09 rather than copy it.

## For the agreement script
- Read the file with `encoding="utf-8-sig"` and `delimiter=";"`. If Manuel re-saves it from Excel, check the encoding and separator again before reading.
- Decision rule for rows 2.6 / 2.7: at least 9 of 12 labelled spontaneous. With 12 speeches it is noisy: at a true share of 75%, P(at most 8 of 12) is about 35%.

## Checks
- An f-string with `b'\\x..'` inside the braces compares with literal backslashes; the first BOM check printed False on a correct file (logged in mistakes.md).
- The name-token check of the new files has 1 hit, in the script: Manuel's own first name in a STOP message, which is also a deputy's first-name token. Not a deputy reference.

## Part 2 (19 Nov 2026)

Session: Claude Code on the web (CLI 2.1.328), model `claude-opus-5-5`, effort high. Numbers in `results/03_hand_label_part2_stdout.txt` and `results/03_hand_label_strata.csv`.

- Check `origin/main` before starting: the session branch can be behind it (this time by Manuel's decision-rule commit and an advisor commit). The branch was fast-forwarded.
- In this container `data/derived/` was still there from the previous day; it was rebuilt offline anyway, and `git status` stayed clean.
- `src/09_hand_label_sample.py` now draws both parts from one RNG stream: part 1 calls first, unchanged; part 2 continues the stream on the speeches not in part 1. A plain run writes missing files and checks existing ones; `--check` covers both (True). Rebuilding part 2 after deleting it gives the same SHA-256.
- Weights for the 100: row 2.6: 22.4; row 2.7: 15.75; other spontaneous: 4.4; prepared: 64.4. The prepared stratum still dominates the reweighted agreement.
- An agreement script must read both files and use `draw()` for strata; per-row counts for the decision rule are now out of 24, while codebook point 3 still says 12 (Manuel to change).
