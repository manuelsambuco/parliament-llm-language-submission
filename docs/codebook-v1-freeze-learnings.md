# Codebook version 1 freeze: learnings (2 Dec 2026)

Session: Claude Code on the web (CLI 2.1.334), model `claude-opus-5-5` (configured and last served, per get_session), effort high, branch `claude/blissful-johnson-siu5ix`. Session 1 of 2 (Manuel's split, AGENTS.md rule 13): freeze and rebuild only. Agreement of version 1 and a, b are left to session 2.

Numbers come from `results/06_rebuild_stdout.txt`, `results/06_label_changes.csv`, `results/06_label_changes_hand_label_sets.csv`, `results/06_label_changes_stdout.txt`, `results/03_codebook_rows.csv`, `results/03_power_check.csv`, `results/03_unmapped_headings.csv`.

## The plan went wrong first
Manuel rejected the first plan with 10 errors, all logged in `mistakes.md` (found_by `manuel_by_hand`). The main lessons:
- I said 09's Check A would fail under v1 without tracing the code. It passes, because Step 1 takes its label from `speech_type`. What breaks is `draw()`. New AGENTS.md rule 20: trace or run a check before saying it passes or fails.
- After a rule change, agreement on the whole sample is spurious. It means something only on the new rule's prepared / spontaneous domain, and there it is optimistic if the change was decided on the same labels. New AGENTS.md rule 21.
- Using the v1 a and b for the correction changes plan.md item 6. It is Manuel's decision, not a technical detail.
- A number copied from a message (the "9 of 26" Step 1 replies) must be checked against a results file. It is 9 of **25**; the other-spontaneous stratum has 26 speeches, one of them not a Step 1 reply.

## What was done
1. Branch fast-forwarded to origin/main (05918d3: the advisor's three rows in mistakes.md).
2. Baseline rebuild with the v0.2 code: `env -u UV_NATIVE_TLS uv run python src/04_full_download.py --offline` (exit 1 expected, 18-0474 missing, 0 requests), then `05_full_parse.py` and `07_full_build.py`. speeches.csv SHA-256 `c2eba8ec…`, as on 30 Nov. A copy was kept in the scratchpad (not committed) for src/14.
3. `codebook.md`: Step 1 later speeches → `other.unclear`; status "version 1, FROZEN, 2026-12-02"; point 6 waived by Manuel, with counts; new section "Disagreement review" with the basis of the change; the contradicting `spontaneous` example deleted (Manuel's decision). `data/README.md`: only the codebook version mention.
4. Code changes:
   - `src/07`: Step 1 change; v0.2 → v1 change counts printed; question-items row of `03_unmapped_headings.csv` relabelled; header now names this session.
   - `src/08`: header only.
   - `src/09`: `codebook_row()` pinned to v0.2 (the strata), new `codebook_row_v1()` for Checks A and B.
   - `src/13`: docstring only.
   - New `src/14_label_changes.py`.
5. Rebuild with v1, then 08, 14, `09 --check`, `13 --check`; 10 and 12 re-run byte-identical; 11 re-run without error.

## Results
- speeches.csv SHA-256 `64b778d4…`. Against the v0.2 file: same 12,436 speech_ids, every column except `speech_type` identical. **465 speeches changed, all spontaneous → other.unclear, all on question items.** By period × half: pre 109 derivation / 87 test; ramp 51 / 71; late 67 / 80.
- Totals: spontaneous 4131 → 3666; other.unclear 808 → 1273; prepared 6381 and procedural 1116 unchanged.
- Power check, derivation half, spontaneous speeches: pre 1030 → 921, ramp 580 → 529, late 313 → 246. Late speakers: 80 → 58. Late, main sample: 204 → 161.
- 08: 18 rules pass, 0 fail.
- other.unclear after v1: 465 from Step 1; 307 under 9 phase headings that match no row; 501 under 2 agenda types with no phase heading (point 6 waived).

## For session 2 (agreement, a and b), from `results/06_label_changes_hand_label_sets.csv`
- Hand-label pool, other-spontaneous stratum: 109 of 114 become other.unclear in v1, so the v1 domain of that stratum has **5 speeches** in the pool.
- Hand-labelled speeches in that v1 domain: 1 in part 1 (speeches 1–50, not used for a and b), 0 in rows 21–50 of part 2, 1 in round 2. So b under v1 rests on rows 2.6 and 2.7 plus a single other-spontaneous label. Row 2.6, row 2.7 and prepared do not change.
- Round 2: only 1 of its 50 labels changes rule label between v0.2 and v1.
- Specifications for session 2, from this session's revised plan (summarised here; the plan file is not in the repository):
  - domain agreement as the main result, flagged optimistic; the whole sample reported as counts only;
  - round 2 is not a test of the change;
  - for a and b, v0.2 is the main result; the v1 a and b for the correction need Manuel's approval and an entry in plan.md;
  - proposed weighting: domain estimation with the pre-registered N_h, variance linearised over all n_h units;
  - a, b and a − b also without row 2.7, as exploratory analyses.
  Manuel approves these at the start of session 2.

## Pipeline notes
- To rebuild the v0.2 file that src/14 needs as `--old`: check out `src/07_full_build.py` at da60422, run 04 --offline, 05, 07, then copy speeches.csv (SHA-256 must be `c2eba8ec…`; 14 asserts it), and restore 07.
- src/09's Checks A and B are circular for Step 1; only src/14 checks the change.
- 07's stdout prints the speakers-by-half dicts in an order that changes between runs; the counts are the same.

## Open (for Manuel)
- Choices marked `pending Manuel` at the end of `mistakes.md`.
- codebook.md, line "The examples above are descriptions…": the examples are still not replaced by real speech_ids.
