# Codebook v1 (draft) learnings (30 Nov 2026)

Session: Claude Code on the web (CLI 2.1.332), model `claude-opus-5-5`, effort high. Numbers are in `results/04_hand_label_report.md`, `results/04_hand_label_agreement.csv` and `results/04_hand_label_stdout.txt`.

## Pipeline
- Fresh container: `src/04_full_download.py --offline` (exit 1 expected), `05_full_parse.py`, `07_full_build.py`; then `env -u UV_NATIVE_TLS uv run python src/10_hand_label_agreement.py > results/04_hand_label_stdout.txt`. 10 imports `load()` and `draw()` from 09, so it needs speeches.csv built with Step 2 labels equal to v0.2 for rows 2.6 / 2.7 (true for v1).
- If a later codebook version changes the label of row 2.6 or 2.7, 09's Check A and its strata break (strata are defined by the v0.2 label). Pin a copy of the v0.2 Step 2 table in 09 before changing 07.
- Manuel's label files came back with the same BOM, `;` separator, CRLF and identical text (100 of 100 texts equal speeches.csv).

## Results
- Rule labels and Manuel agree on 57 of 100; reweighted 0.636 (95% 0.513–0.759). The prepared stratum carries 1674 of 2704 of the weight.
- Decision rule: row 2.6, 18 of 24 spontaneous, keeps spontaneous; row 2.7, 11 of 24, keeps spontaneous but uncertain. Both sit exactly on a threshold.
- No label changed, so the rebuild is byte-identical; `results/03_power_check.csv` is unchanged.
- Main disagreement pattern (confusion matrix): 29 of 74 speeches the rule calls spontaneous were labelled prepared by Manuel; 7 of 26 rule-prepared were labelled spontaneous.

## Open
- Codebook point 4: Manuel reads the 43 disagreements (`results/04_hand_label_disagreements.csv`) and records a decision; only then is v1 frozen.
- Row 2.7 uncertain: the main test needs each speech's codebook row; speeches.csv does not store it. Recompute it with 09's `codebook_row`, or ask Manuel to add a column.
- Codebook line 30: replace each label's example with a real speech_id.
