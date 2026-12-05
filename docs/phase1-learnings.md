# Phase 1 learnings (17 Nov 2026)

Session: Claude Code on the web (CLI 2.1.326), model `claude-opus-5-5`. Numbers and evidence are in `results/01_feasibility_report.md`. This file records what to remember for the next session.

## Source structure (HTML stenographic report)

- URL `https://documenti.camera.it/leg{NN}/resoconti/assemblea/html/sed{NNNN}/stenografico.htm` works for both legislatures. UTF-8.
- The same path with `xml` in place of `html` returns 404. Use HTML.
- Sitting lists `https://www.camera.it/leg{NN}/207?annomese=YYYY%2CM`: each sitting's ePub file name carries its number and date (`leg.NN.sedNNNN.dataYYYYMMDD.epub`).
- Paragraph classes:
  - `titolo`: agenda item
  - `sottotitolo`: phase, or, under question items, the title of the question
  - `intervento`: first paragraph of a turn
  - `interventoVirtuale`: further paragraphs of the turn
  - `avviso`: sitting opens, is suspended or closes
  - `presidenza`: who is presiding
- Speaker link: `getDocumento.ashx?...&idLegislatura=NN&idPersona=NNNNN...`. The link's `title` attribute contains the full name, so never print it.
- How speakers are labelled:
  - Deputies: `(<span>GROUP</span>)`.
  - Government members, rapporteurs and secretaries: `, <em>Role</em>`, with no brackets.
  - `PRESIDENTE` has no label, but its link points to the presiding person's own page.
- The report header date can be written as "1° agosto". Parse the ordinal.
- One link in the sample had `idPersona=xxx` (a source defect).

## Identity

`idPersona` was the same in both legislatures for every deputy seen in both (small sample). The dati.camera.it sitting dump (`seduta-19.rdf.zip`) is N-Triples metadata only: no text and no deputy links.

## Open decisions for Manuel

- Turn versus speech: a speech is often split by a short PRESIDENTE interjection. Decide whether to merge.
- How to exclude PRESIDENTE turns: by link text, since their identity is a real deputy.
- `paren_label` only covers brackets. Italic roles need their own column.
- Phase headings vary in wording and, under question items, hold question titles. The codebook rule needs a mapping.
- Placeholder `idPersona` values: drop the turn, or keep it with a missing speaker.
- Proposed new AGENTS.md rule on probe output (see `mistakes.md`).

## Working practice

- Name scratch scripts so they do not shadow stdlib modules: `inspect.py` broke the `bs4` import.
- List pages are saved in `data/raw/lists/` and never fetched twice. The online mode still repeats the XML check request on every run; use `--offline` to redraw.

## Revision after Manuel's review (17 Nov 2026)

- Stage directions are `<em>` segments starting with `(` (most common first words: Applausi, Commenti, Vedi). Some open in italics and close in plain text or in a later italic `)`, with the interjected words in plain text in between. The agreed rule removes only the italic `(` segments, so those leftovers stay in the text; they are counted in `results/01_parse_stdout.txt`.
- List pages live in `data/raw/lists/`. `uv run python src/01_download_sample.py --offline` reproduces the draw with no network. The full-sample frame will need every month's list page.
- A deputy's turn is often split by a short PRESIDENTE interjection (149 cases in 10 sittings). Not merged yet.


## Decisions applied (17 Nov 2026, later)

- Stage directions: the whole span from the italic `(` to its matching `)` is removed. One italic segment can hold two brackets. One source bracket never closes (18-0551).
- `src/03_build_sample_speeches.py` builds speeches:
  1. merge A + PRESIDENTE (<30 tokens) + A' within the same agenda heading;
  2. drop non-numeric idPersona;
  3. exclude presiding, government and secretary turns;
  4. drop speeches under 150 tokens.
  Counts are in `results/02_speech_build_counts.csv`.
- Agenda headings can contain deputies' names (motion titles). Never print heading text; print types or counts only.
