# tool: Claude Code on the web; model: claude-opus-5-5 (advisor session, 5 Dec 2026); script: src/29f_main_b_rowcheck.py; inputs: data/derived/speeches.csv, results/12_analysis_test_half.csv

# Main sample B checked row by row

- test-half rows of sample A rebuilt from speeches.csv: 3320; rows in results/12: 3320
- rows whose period, speech_type or n_tokens differ after alignment by speech_id order: 0 (pass if 0)
- deputies in B by definition (pre speech in legislature 18 and a late speech): 57; rows with main_B = 1 in results/12: 2197
- rows whose main_B differs from B recomputed by definition: 0 (pass if 0)
- rows whose `dep` differs from the index of sorted speaker_id: 0 (pass if 0)

Run, not traced (AGENTS.md rule 20). Independent of the run-1 code; it shares data/derived/speeches.csv with run 1, so an error in the build itself would not show here.
