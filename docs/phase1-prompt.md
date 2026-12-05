# Opening prompt for the Phase 1 session

Paste this as the first message of a new local session, in plan mode, opened in `my-analysis/`.

---

Task: feasibility check of the data source. Nothing else in this session.

Read `AGENTS.md`, `plan.md` and `data/README.md` first. Then propose a plan and wait for my approval before any download or file change.

What I already checked by hand in the browser (17 Nov 2026):

- The per-sitting HTML pattern works for both legislatures: `https://documenti.camera.it/leg18/resoconti/assemblea/html/sed0220/stenografico.htm` and `https://documenti.camera.it/leg19/resoconti/assemblea/html/sed0005/stenografico.htm`.
- The sitting page offers HTML, PDF and ePub. I saw no XML link.
- Each turn starts with the speaker in capitals followed by a label in brackets, e.g. `SURNAME NAME (ABBREVIATION)`. The label is usually a parliamentary group, but sometimes a role such as Questore. The presiding officer appears as `PRESIDENTE` with no name.
- Every speaker name is a link to the deputy's personal page.
- Debate phases have clear headings, such as "Discussione sulle linee generali" and "Dichiarazioni di voto".

Do not take my notes as proven: if what you find differs, say so.

What I need:

1. Download 5 sittings of the XVIII legislature (dates in 2019–2021) and 5 of the XIX legislature dated 29 Nov 2022 or earlier. No sitting after that date. Use the sitting lists to get dates: `https://www.camera.it/leg18/207?annomese=2019%2C7` and `https://www.camera.it/leg19/207?annomese=2022%2C11` (change year and month as needed).
2. Make one request to check whether an XML version exists at the same path with `xml` in place of `html`. If it does not, use the HTML. Do not search further for XML.
3. Download `seduta-19.rdf.zip` from `https://dati.camera.it/en/dataset/5315` and tell me whether it holds speech text or only metadata.
4. Write `src/01_download_sample.py` and `src/02_parse_sample.py`. For each turn, extract: the speaker link URL, the label in brackets, the agenda heading the turn falls under, and the text.
5. Speaker identity: extract the identifier from the speaker link. Check whether a deputy who sat in both legislatures has the same identifier in both. If not, tell me what would link them. Store identifiers and names only in `data/derived/speaker_lookup.csv`; never print them.
6. Classify each bracket label as `group`, `role` (e.g. Questore), `government` (minister, undersecretary) or `other.unclear`. Print the list of distinct labels with their counts and your proposed class, so I can correct it.
7. Print the list of distinct phase headings across the 10 sittings, with the number of turns under each. I will use it to write the speech-type rule in `codebook.md`.
8. Write `results/01_feasibility_report.md`: for each of the 10 sittings, the number of turns, of distinct speakers, of `PRESIDENTE` turns, of turns with no bracket label, and the token count; plus what failed. Every number names the script that made it.
9. Tell me which lines of `data/README.md` are wrong given what you saw.

Constraints: one request at a time with a 2-second pause; save each report gzipped as `data/raw/leg{NN}/sed{NNNN}.html.gz` and commit them; print counts only, no speaker names and no speech text; list every choice you make that `plan.md` does not cover.

Stop when the report is written. I will check three of its claims by hand against the original pages, so do not tell me which ones are safe.

Done means: 10 gzipped raw files committed and pushed, the report written, the bracket-label list and the heading list printed, the list of unasked choices given, and nothing else changed.
