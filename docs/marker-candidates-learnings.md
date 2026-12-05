# Marker candidates for review: learnings (2 Dec 2026)

Session: Claude Code on the web (CLI 2.1.334), model `claude-opus-5-5` (configured and last served, per get_session), effort high, branch `claude/serene-sagan-ohk4qh`. Task: derive the candidate marker list for Manuel's review. Not frozen. Derivation half only.

Numbers come from `results/08_marker_candidates.md`, `results/08_marker_candidates_stdout.txt` (`src/16_marker_candidates.py`) and `results/08_marker_candidates_checks.txt` (`src/16_check_marker_candidates.py`).

## The plan went wrong twice
- Plan v1: a separate review session found 10 problems, which Manuel sent back to me. All are logged in `mistakes.md` (found_by `fresh_session`). The main lessons:
  - A list size ("150") is a selection rule, not a detail. Refilling after exclusions differs from "top 50, then remove".
  - A filter can undo a weighting decision. Equal weights in the excess plus a pooled presence filter is still 71% prepared.
  - Name masking from the lookup alone misses exactly the names that matter: people absent from the sampled sittings rise from zero to present in late. Capitalisation mid-sentence catches them; the lookup is then needed only for ambiguous words.
  - Pre-registered text gets a dated amendment, never a replacement.
  - Recomputing a few values does not check a ranking. Recompute everything and compare set and order.
- Plan v2: Manuel added blinding. Because he chooses the final words, the review file must not show prepared versus spontaneous. I had planned per-type columns in the review file. I did not see that they could bias the main test.

## What was done
1. Merged origin/main (d52bd44). Rebuilt offline: 04 --offline (exit 1, 18-0474 missing, 0 requests), 05, 07. speeches.csv SHA-256 `64b778d4…`, git status clean.
2. `plan.md`: dated amendments under Measure steps 2, 3 and 4, original text unchanged. Models row added.
3. New `src/16_marker_candidates.py` → `labels/marker_review.csv` (150 rows, blinded), `data/derived/marker_candidates_by_type.csv` (gitignored), `results/08_marker_candidates.md`.
4. New `src/16_check_marker_candidates.py`, which shares no code with 16: a pandas recomputation and a shuffle test.

## Results (counts)
- Speeches: 12,436 → derivation 5,965 → prepared or spontaneous 4,809 → pre or late 3,446.
- Words scored: 50,293 (982 types with a digit not scored).
- Proper nouns removed: 4,634 (118 of them would have passed the presence filter).
- Passed the presence filter: 3,981.
- Masked as name tokens: 5 among the words passing presence, 0 in ranks 1–150. 31 lookup tokens stay visible as ordinary words, 1 of them in ranks 1–150.
- Checks, all run:
  - two runs give identical hashes;
  - the pandas recomputation gives the same 150 in the same order, values within 1e-11;
  - 08: 18 rules pass, 0 fail.

## Flags for Manuel, before the review (not acted on)
- **Shuffle test.** With the years shuffled within type, the 150th excess (3.72 pp) is reached or beaten in 88 of 500 draws; the top one (20.06 pp) in 3 of 500. Below the first ranks, the candidates are not distinguishable from what the method gives on random years. Linear extrapolation of four yearly points, three to four years ahead, is noisy, and clipping adds to it.
- **Clipping.** 77 of the 150 have a projection clipped to 0 in at least one type.
- **Speech length.** Median prepared length is 943 tokens in 2025 against 606–860 in 2019–2022. A presence share rises with length for any common word.
- **Composition of the list.** Many candidates are function words and second-person plural forms. I am not sure why. Possible contributors, none tested: speech length; who is in majority or opposition after Oct 2022 (a rival explanation in plan.md, Theory); clipping.
- **Blinding.** It is recorded in mistakes.md but not in plan.md, which was outside the authorised amendments. Decide whether to add it.

## Rule-compliance notes
- No frequency was computed on the test half: 16 and its check filter `half == derivation` first. 07 counts tokens on all speeches, as before.
- No speech text or name was printed.
- I printed the word column of the review file into my own session output, to look for names that got through. These are single words, not speech text, and no per-type value.

## Version 2, same session (Manuel's method change)

Numbers from `results/08_marker_candidates_v2.md`, `results/08_marker_candidates_v2_stdout.txt` (`src/16_marker_candidates_v2.py`) and `results/08_marker_candidates_v2_checks.txt` (`src/16_check_marker_candidates_v2.py`).

### Why
The shuffle check of version 1 showed that the method did not separate signal from noise below the top ranks. The list was also driven by speech length, closed-class words and second-person forms. Manuel changed the method before any review, on the derivation half only. The change is logged in `mistakes.md` as method.wrong, found_by agent_itself.

### Before the run
- I asked about four points of Manuel's spec, and he decided:
  - p < 0.01 with 1,000 shuffles would let about 38 of 3,827 words pass by chance, against a target of 50. He chose Benjamini–Hochberg at q = 0.05 with 100,000 shuffles.
  - "Late rate" was ambiguous. Late rate = mean of the 2025 and 2026 yearly rates.
  - Homographs of essere and avere (stato, era, fosse, sia, …) are excluded in every use.
  - Second-person forms are flagged by rule, then checked by hand.
- The second amendments, with the full closed-class list, were committed (8aef6fc) before the script was run.

### Results
- Tested: 3,827 words.
- p < 0.01: 352, against about 38 expected by chance.
- Pass Benjamini–Hochberg: **201**. The review file holds the first 150; ranks 151–201 are not in it.
- Masked names: 0 in the file.
- Second-person forms: 4 of 150 (volete, fate, guardate, vedete), 2.7%, not ~0. They are forms of other verbs, so the closed-class list does not cover them.
- Two runs give identical hashes.
- Independent check (`results/08_marker_candidates_v2_checks.txt`, run):
  - the closed-class list in the script equals the one in plan.md (197 forms);
  - same tested set (3,827 words);
  - observed excess equal for all of them (difference exactly 0: both paths divide counts by tokens and then average in the same order);
  - exceedance counts equal for 400 of 400 words recomputed through a separate dense path with the same random stream;
  - Benjamini–Hochberg set (201) and review-file order (150) equal.
  - Limit: the p-values of the other 3,427 words were not recomputed independently.

### Lessons
- When a spec gives a per-test threshold, count the tests first. At 1% over ~3,900 tests, chance alone gives most of a 50-word list.
- With permutation p-values, the number of shuffles bounds the smallest p. With BH over thousands of tests, 1,000 shuffles cannot pass anything unless hundreds of words share the minimum p.
- A word list should be fixed in plan.md and committed before the run that uses it, so the history proves the order.

### Open, for Manuel
- The test shuffles speeches, not deputies. Changes of speakers and topics between the two legislatures also give small p. Only the idiolect columns guard against one deputy's habits.
- Many candidates are topic nouns that step 4 will drop. With the cap at 150 rows, fewer than 50 may be kept, and the list would then be shorter.
- The choices marked pending at the end of `mistakes.md`.

## Version 2, review file (third amendments, same session)

Numbers from `results/08_marker_candidates_v2.md`, `results/08_marker_candidates_v2_stdout.txt` and `results/08_marker_candidates_v2_checks.txt`.

- Manuel's two changes, written as third amendments under steps 3 and 4:
  - the review file holds all 201 Benjamini–Hochberg candidates;
  - second-person verb forms are excluded by rule. The flag endings now include -aste, -este and -iste, at his choice.
- Decided before his review. He had seen only the counts and the 8 words named in my report. I asked instead of writing "before seeing the list" in the log.
- Selection unchanged: the tested-words file has the same SHA-256, and rows 1–150 are identical to 6984ac5 except keep and reason in the 4 excluded rows.
- Second-person flags: 5. Four were marked yes and excluded (ranks 39, 43, 53, 81). "pronunciate" was marked no: its aggregated late neighbours show the past participle ("parole pronunciate da …").
- 197 rows are left for Manuel's review.
- Checks (run): two runs give identical hashes; the check script passes every line (201 rows in order, hand marks consistent with the excluded rows).
- Lesson: a rule that ends in a hand check gives the agent the deciding vote. Keep the marks in a committed file, so the reviewer can see and overturn each one.
