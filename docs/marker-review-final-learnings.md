# Marker review: final state and what was learned (3 Dec 2026)

Session: Claude Code on the web, model claude-opus-5-5. Branch `claude/relaxed-mccarthy-tnewd3`, started from `main` at 2758675 (Manuel's commit: grazie = no, andava = yes).

## Final state of `labels/marker_review.csv`

- 50 rows keep = yes; the 50th is at rank 76 (competitività). 27 rows keep = no. Every row up to rank 76 is filled; after 76 only rank 81 (vedete, second-person form excluded by rule) is filled.
- Changed in this session, keep / reason only: rank 69 colleghe -> no, "fixed procedural phrase: colleghe e colleghi (amendment 6, R1, R2)"; rank 76 competitività -> yes.
- Checked (run, not traced) against commit 2758675: no column other than keep / reason changed in any of the 201 rows; BOM and CRLF line endings kept.
- genere (rank 34) stays yes (Manuel's decision, see below).
- The list is **not frozen**. Freezing is the next session (plan.md step 4.5).

## plan.md

- Sixth amendment to Measure step 4, text written by Manuel, committed in 16353f8 before row 69 was edited: courtesy and address formulas ("grazie Presidente", "colleghe e colleghi") count as fixed procedural phrases under R2 when they hold more than 50% of the word's occurrences (R1); R4 does not exempt them from R2. Decided after reviewing ranks 1-76.
- grazie's reason still cites "amendment 5, R1, R2", as committed by Manuel; colleghe cites amendment 6. Both rows fall under the sixth amendment.

## Learned

1. **Neighbour shares pool both sides.** In `src/16_marker_candidates_v2.py` a neighbour is counted when it is the word's left or right neighbour, and divided by the word's occurrences. A cell like "di (54,7%)" therefore does not say how often the word follows "di". The shares of one word can sum to more than 100%. Any rule that needs a directed phrase ("di genere" vs "genere di") cannot be read from the review file.
2. **genere.** The previous advisor's two rule versions both rested on reading "di (54,7%)" as "di genere" (logged in mistakes.md, method.wrong, found_by fresh_session). Manuel applied R1 as written ("read from its neighbour shares"): no single neighbour forms a topic or procedural phrase above 50%, and "di" is a function word, the same case as realtà, ambito, rischia, continua. No new rule, no new count, no speech text read. The decision was taken after seeing genere's neighbour shares.
3. **Yes rows with a top neighbour above 50%** are all function-word neighbours: realtà (in 52,8%), genere (di 54,7%), ambito (nell 59,1%), rischia (di 77,8%), continua (a 62,5%), competitività (la 52,1%). None is a courtesy or address formula, so the sixth amendment hits no other yes row.
4. **Reading sentences to classify a word's sense** would print late speech text (AGENTS.md rule 10) and departs from R1's "read from its neighbour shares"; avoid such rules.
5. **Check the base commit is on the remote before planning edits against it.** 2758675 was not on GitHub when the session started; Manuel pushed it on request.

## Next step

Freeze session: take the first 50 keep = yes rows in rank order, check rank and word against a commit that the freeze step cannot have changed (rule 22: the commit of this session that last touched `labels/marker_review.csv`), write the list in plan.md under "Frozen marker list", mark it FROZEN, then move the per-type columns to `results/`.
