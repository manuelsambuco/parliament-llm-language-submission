# Codebook v0.2 learnings (18 Nov 2026)

Session: Claude Code on the web (CLI 2.1.327), model `claude-opus-5-5`, effort high. The numbers are in `results/03_codebook_v02_report.md`.

## Pipeline in a fresh container

- `data/derived/` is gitignored, so it is empty when a session starts. Before running 07 you must run `src/04_full_download.py --offline` and then `src/05_full_parse.py` (about 1 minute). Offline 04 exits with 1 because 18-0474 is missing; that is expected. It makes 0 requests and leaves `results/03_sample_frame.csv` unchanged.
- Offline 04 writes report_status `cached` / `missing`, not `downloaded` / `failed:403`. The 18-0474 reason in `results/03_sittings_without_speeches.csv` changes accordingly.
- `src/07_full_build.py` no longer rewrites `labels/hand_labels_input.csv` when the file exists. It only checks it against the draw.
- To compare with an earlier build without touching `results/` or `labels/`: copy 07 to the scratchpad and redirect RESULTS, LABELS and the two derived outputs with sed. Point `sys.path` to `src/`.

## Codebook

- Keyword rules cut other.unclear from 6285 to 808 speeches. The rest sits under 9 phase headings and 2 agenda types.
- Spontaneous rose from 498 to 4131, and 3652 of them come from rows 2.6 and 2.7, both "to verify". The hand labels decide whether the prepared-vs-spontaneous test has power.
- Substring keywords need a check for accidental matches ("articol" in "particolare": 0 here). The order of rows needs one too: "annunzio" after "pregiudizial" would have relabelled announcements.
- Rows 2.4, 2.8, 2.10 and 2.11 match nothing in this sample. Not inspected.

## Privacy

- `head` on a results file prints heading rows. To see a file's structure, print its column names, row counts and a masked flag only.
