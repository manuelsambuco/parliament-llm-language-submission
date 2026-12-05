# Phase 3 learnings (17 Nov 2026)

Session: Claude Code on the web (CLI 2.1.326), model `claude-opus-5-5`, effort high. The numbers are in `results/03_build_report.md`. This file records what to remember for the next session.

## Pipeline (rerun in this order)

1. `uv run python src/04_full_download.py`: list pages, frame, draw, reports. Add `--pause 10` for a gentler retry and `--offline` to redraw with no network.
2. `uv run python src/05_full_parse.py > results/03_build_stdout.txt`: turns and the speaker lookup.
3. `uv run python src/06_draft_side_table.py`: never overwrites `data/side_table.csv`.
4. `uv run python src/07_full_build.py >> results/03_build_stdout.txt`
5. `uv run python src/08_rule_checks.py >> results/03_build_stdout.txt`

Scripts 04–08 import the Phase 1 functions from 01–03 with `importlib.import_module("02_parse_sample")` and leave 01–03 unchanged. Prefix commands with `env -u UV_NATIVE_TLS`, otherwise uv writes a deprecation warning into the stdout files above the header line.

## Source

- The list pages are complete for the window: 1352 sittings, none listed twice. The ePub file name is a reliable source of sitting number and date.
- A few `sedNNNN` references on a list page are anchors into a later sitting's report, not extra sittings.
- documenti.camera.it sometimes returns HTTP 403 with 0 bytes: 14 of 306 requests at a 2 s pause. A second pass at a 10 s pause recovered 13. `leg18/sed0474` refused twice.
- 14 `interventoVirtuale` paragraphs follow a heading with no `intervento` before them, so their text is lost. Not inspected.

## Codebook

- With v0.1 about half the speeches are other.unclear. Most of them sit under phase headings that are variants of mapped ones or are missing from the table: final vote declarations, orders of the day, single-article and numbered-article examination, "Ripresa …" forms. Manuel extends the tables, then the power check is redone.
- Spontaneous speeches are rare even before that: about 500 of 12436.

## Privacy

- A name-token mask must exclude Italian function words. Some surnames start with "Dell'" or "Della", so a naive mask hid every "dell'articolo" heading.
- Rule 12 (no names outside `text`) cannot pass while `stage_directions` and `phase` are stored as `data/README.md` defines them: stage directions name deputies, and phase holds question titles. Waiting for Manuel.
- A full-name test alone is too weak for rule 12, because stage directions use surnames only.
- Results files can contain heading text (the unmapped headings, for Manuel). Do not print them; count rows instead.

## Working practice

- Long downloads: run in the background and watch progress with a monitor on the stdout file. The script commits and pushes every 50 files, so a dead container loses at most one batch.
