# 01 — Feasibility check of the data source

- Tool: Claude Code on the web (CLI 2.1.326). Model: `claude-opus-5-5` (configured and last served, per the session's `get_session` record). Date: 17 Nov 2026.
- Scripts: `src/01_download_sample.py` (download), `src/02_parse_sample.py` (parse, counts, RDF inspection).
- Source files for every number below:
  - [D] = `results/01_download_stdout.txt`, made by `src/01_download_sample.py`
  - [C] = `results/01_sitting_counts.csv`, made by `src/02_parse_sample.py`
  - [P] = `results/01_parse_stdout.txt`, made by `src/02_parse_sample.py`
  - [O] = `results/01_download_offline_stdout.txt`, made by `src/01_download_sample.py --offline`
- Revised on 17 Nov 2026 after Manuel's review: stage directions are now removed from the text and tokens, the sitting-list pages are saved as raw files, and the interjection count was added.
- Revised again on 17 Nov 2026 (Manuel's decision 3): a stage direction is now the whole span from the italic `(` to its matching `)`. The table below and section 7b reflect this.
- Speech building (merges, exclusions, 150-token filter) and the heading-type counts are in `results/02_*`, made by `src/03_build_sample_speeches.py`.
- No speaker names and no speech text appear in this report or in the files above.

## 1. Sample

Drawn with seed 20595 [D]. XVIII: 5 months drawn from Jan 2019 – Dec 2021, then 1 sitting per month. XIX: 5 sittings drawn from the 15 listed sittings dated 13 Oct – 29 Nov 2022. The Oct and Nov 2022 lists showed 16; 1 was dropped as outside that window [D]. All 10 reports were downloaded with HTTP 200 and saved as `data/raw/leg{NN}/sed{NNNN}.html.gz` [D]. For all 10 sittings, the date on the list page matches the date printed in the report [P].

The 7 list pages used for the draw are saved in `data/raw/lists/leg{NN}_{YYYY}_{MM}.html.gz`. Re-run with `--offline` and no network (proxy variables removed), the script redraws from these files, makes 0 requests and gets the same 10 sittings as the reports in `data/raw/leg*/` [O]. Provenance caveat: `leg19_2022_11` is the copy I fetched with a manual `curl` while inspecting the page format, before the script existed. The other 6 were fetched by the script [D]. All 7 were saved without changes.

## 2. Per-sitting counts

All columns come from [C] (`src/02_parse_sample.py`).

| sitting_id | date | turns | distinct speakers (all turns) | distinct speakers (excl. PRESIDENTE turns) | PRESIDENTE turns | turns with no bracket label | of which not PRESIDENTE | tokens (excl. stage directions) | stage directions | stage-direction tokens | speaker → short PRESIDENTE → same speaker |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 18-0236 | 2019-10-10 | 119 | 31 | 30 | 64 | 77 | 13 | 25670 | 95 | 848 | 18 |
| 18-0291 | 2020-01-20 | 33 | 14 | 13 | 20 | 23 | 3 | 16464 | 8 | 70 | 0 |
| 18-0314 | 2020-03-03 | 85 | 35 | 33 | 46 | 50 | 4 | 37618 | 41 | 409 | 3 |
| 18-0455 | 2021-01-22 | 54 | 13 | 12 | 31 | 39 | 8 | 14191 | 14 | 75 | 0 |
| 18-0551 | 2021-08-01 | 380 | 61 | 59 | 196 | 211 | 15 | 57971 | 165 | 1385 | 82 |
| 19-0001 | 2022-10-13 | 21 | 2 | 0 | 21 | 21 | 0 | 8783 | 46 | 254 | 0 |
| 19-0004 | 2022-10-25 | 187 | 51 | 50 | 96 | 100 | 4 | 59722 | 379 | 6275 | 36 |
| 19-0005 | 2022-10-26 | 14 | 4 | 2 | 12 | 13 | 1 | 2271 | 8 | 46 | 0 |
| 19-0006 | 2022-11-07 | 14 | 2 | 1 | 13 | 14 | 1 | 1743 | 5 | 34 | 0 |
| 19-0015 | 2022-11-29 | 139 | 49 | 47 | 77 | 84 | 7 | 51956 | 69 | 562 | 10 |

Definitions:
- **Turn**: one `<p class="intervento">` (it opens with the speaker link) plus every `<p class="interventoVirtuale">` after it, until the next turn or heading.
- **Distinct speakers**: distinct numeric `idPersona` values in the speaker links.
- **PRESIDENTE turn**: a turn whose link text is exactly `PRESIDENTE`.
- **Tokens**: regex `\w+` over the turn text after stage directions are removed, for all turns including PRESIDENTE turns. Tokens plus stage-direction tokens equal the totals before any removal, for every sitting (scratch recount, not committed).
- **Stage direction**: the whole span from the `(` that opens an italic segment (`<em>`) to its matching `)`, whether that bracket is in italics or plain text. Inside such an italic segment, a later `(` opens a new span. It is removed from `text` and kept in the column `stage_directions`; the column "stage directions" counts spans. Italic text without a bracket, and brackets in plain text not opened in italics, stay in the text.
- **Speaker → short PRESIDENTE → same speaker**: three consecutive turns A, P, A′.
  - A is not a PRESIDENTE turn and has a valid `idPersona`.
  - P is a PRESIDENTE turn with fewer than 30 tokens, counted after stage directions are removed.
  - A′ has the same `idPersona` as A.
  - All three fall under the same agenda heading and the same phase heading.
  - Overlapping chains count each triple. The turns are not merged.

19-0001 is the opening sitting of the XIX legislature: all of its 21 turns are PRESIDENTE turns [C].

## 3. XML version

One request was made to `https://documenti.camera.it/leg19/resoconti/assemblea/xml/sed0005/stenografico.xml`. It returned HTTP 404 with content-type `text/html` and an empty body [D]. As instructed, I made no further search, so HTML is used.

## 4. `seduta-19.rdf.zip` (dati.camera.it dataset 5315)

File record [P]:
- URL: `https://dati.camera.it/ocd/dump/seduta-19.rdf.zip`
- Downloaded 2026-11-17 at 11:46:31 UTC (HTTP 200)
- Size: 707376 bytes
- SHA-256: `661195976e391eb18c95218ca806bc46e7f89e2da6b0b57faf29071f56139b5d`

The download time comes from `data/derived/download_log.csv`, which is not committed. It is preserved in [P].

It holds **metadata only, no speech text** [P]:
- 1 file, despite the `.rdf` name in N-Triples format, with 73741 triples.
- The longest literal is 177 characters, and no literal is longer than 1,000 characters.
- Predicates: title, label, date, relation (links), modified, type, identifier, and links to organ, legislature, bulletin and assembly.
- 0 objects point to persona or deputato resources.
- 8016 resources are typed as sittings, but only 634 triples link a sitting to an assembly resource (`rif_assemblea`). **I am not sure** what the other sittings are; their organ links suggest committees.

The zip was kept in the session scratchpad, not in the repository. **I am not sure** whether this dump could serve as the sampling frame for plenary sittings, because I did not check it against the list pages.

## 5. Parsing and speaker identity

Opening of a turn [P]:

| how the speaker is shown | turns |
|---|---|
| speaker link + `(LABEL)` (bracket) | 414 |
| speaker link + `, <em>Role</em>` (italic role after a comma, no brackets) | 52 |
| speaker link only | 580 |

- PRESIDENTE turns: 576 in total ("One-word speaker anchors: PRESIDENTE=576"), none of them with a bracket label [P].
- Every turn opens with a link to a personal page (1046 of 1046) [C, P].
- Link pattern [P]: `//documenti.camera.it/apps/commonServices/getDocumento.ashx?sezione=deputati&tipoDoc=schedaDeputato&idLegislatura=<NN>&idPersona=<ID>&webType=Normale`.
- The identifier used is `idPersona`. In 0 turns does the link's legislature differ from the sitting's legislature [P].
- **Same identifier across legislatures:** 15 normalised names appear in both legislatures, and all 15 have the same `idPersona` in both. No key has more than one name and no name has more than one key [P]. With a sample this small, this supports but does not prove that `idPersona` is stable across legislatures.
- **PRESIDENTE turns are linked to a real person:** the link behind `PRESIDENTE` points to the presiding officer's own page. 8 distinct persons sit behind the PRESIDENTE turns, and 3 of them also speak as ordinary speakers in the sample [P]. Identity alone therefore cannot separate presiding turns from speeches; the link text has to.
- Speaker → short PRESIDENTE (under 30 tokens) → same speaker: 149 in total [P], per sitting in the table above [C]. Some are probably one speech cut by a short interjection, others may be a new speech. **I am not sure** of the split. This replaces the earlier count with no token threshold (153, matching agenda heading only), which is superseded.
- `speaker_lookup.csv` (speaker_id, speaker_key = idPersona, name) is written to `data/derived/`. It is not committed and not printed.

## 6. Bracket labels and roles

There are 25 distinct bracket labels, all of them group abbreviations. In the 10 sittings, no role (e.g. Questore) and no government title appears in brackets [P].

Government members, rapporteurs and secretaries appear instead as `NAME, <em>Role</em>`, with 18 distinct role texts [P]. The full lists, with the proposed classes, are in [P] under "Bracket labels" and "Italic role labels".

## 7. Phase headings

The source has two heading levels: `<p class="titolo">`, the agenda item (58 distinct with at least one turn), and `<p class="sottotitolo">`, the phase within it (33 distinct raw texts) [P]. 275 turns fall under no phase heading and 24 under no agenda heading [P]. The list of normalised phase headings with turn counts is in [P].

Two observations, both my own reading of the heading texts:
1. The same phase is worded differently: "Discussione" (178 turns, 2 sittings) versus "Discussione sulle linee generali" (319 turns, 4 sittings) [P].
2. Seven sub-headings are titles of individual questions ("Iniziative …", "Chiarimenti …", "Intendimenti …"), not debate phases [P].

## 7b. Stage directions: removal and leftovers

Diagnostics on the source, before removal [P]:
- 827 italic segments open with `(`. None of their first words matches a token of a speaker name. The first words, with counts, are in [P].
- In 45 of them the bracket does not close inside the same italics.
- Under the first rule (remove only the italic segment), 62 plain-text tokens and 8 italic segments starting with `)` stayed in `text`.

After removal of the whole span (Manuel's decision 3) [P]:
- **Leftovers:** 0 italic segments starting with `)` and 0 starting with `(` remain in `text`.
- **Number of spans:** 830, more than 827 because 3 italic segments each hold two brackets, "(…) (…)".
- **Unclosed span:** 1, in 18-0551. The source never closes that bracket, so it is removed up to the end of its paragraph (23 tokens).
- **Kept:** 1 bracket in plain text starts with a stage word, "Segue", in 19-0004.

Independent check [S] = `results/02_stage_direction_check.csv`, made by `src/03_build_sample_speeches.py`. A second, string-based implementation of the rule, run on the raw HTML, finds 830 spans and 9958 stage-direction tokens. That matches the parser in every sitting, and it also finds 0 leftovers.

## 8. What failed or needed a fix

| what | effect | status |
|---|---|---|
| XML URL returned 404 | HTML used | as expected |
| 1 speaker link in 18-0236 has `idPersona=xxx` and an empty name in its title | 1 turn with no speaker identity; treated as missing and not added to the lookup | open: source defect, needs a rule |
| The first parser run did not read the date of 18-0551, because the report writes "1° agosto" | the date column was empty; the cutoff assertion still passed on the empty string | fixed: date regex and assertion; logged in `mistakes.md` |
| The first run counted `xxx` as a speaker | 18-0236 showed 1 speaker too many | fixed; logged |
| The first label classifier marked `MISTO-L'A.C'È` as other.unclear | wrong proposed class | fixed; logged |
| A scratch inspection script printed deputy names to the agent's own tool output (`title` attribute of links, "PRESIDENZA DEL …" line) | breach of AGENTS.md rule 8 | logged in `mistakes.md`; later probes masked text |

Checks run before writing this report:
- An independent regex recount of turns, PRESIDENTE turns, no-bracket turns and distinct speakers in the raw HTML matched [C] for all 10 sittings. That recount was a scratch script and is not committed.
- `02_parse_sample.py` was run twice, and the CSV outputs were byte-identical.
- No lookup name, full or surname, appears in any file in `results/`.
- After the revision:
  - a regex count of `<em>(` in the turn paragraphs of the raw HTML matched `n_stage_directions` for all 10 sittings;
  - a pandas recount from `sample_turns.csv` matched the interjection count for all 10 sittings;
  - turn, label, phase and identity results are unchanged.
  These checks were scratch scripts, not committed.
- In a scratch check, not committed, the only `<p>` elements without a class, which the parser skips, were voting boilerplate after the last turn.
