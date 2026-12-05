# Codebook version 1, session 2: agreement and a, b (2 Dec 2026)

Session: Claude Code on the web (CLI 2.1.334), model `claude-opus-5-5` (configured and last served, per get_session), effort high, branch `claude/focused-pasteur-cewoof`. Session 2 of 2 of the codebook-v1 work. No label, rule or threshold changed; no word frequencies; no speech text or names printed.

Every number below comes from `results/07_v1_agreement.csv`, `results/07_v1_agreement_counts.csv`, `results/07_ab.csv`, `results/07_ab_strata.csv` or `results/07_ab_stdout.txt`, all written by `src/15_codebook_v1_ab.py`.

## The plan went wrong first
Manuel had a separate session review my first plan and sent me 7 points (all logged in `mistakes.md`, found_by `fresh_session`). Lessons:
- **A domain that the rule defines is known, not estimated.** I planned to estimate the v1 size of the other-spontaneous stratum from the sample (11.4 or 57 instead of 5). Post-stratify with the known size.
- **"Not a test of the change" is not a reason to drop a sample.** Round 2 is the only v1 agreement on labels not used to decide the change, so it is the only non-optimistic figure (rule 21).
- **"Exploratory" is a claim.** The without-row-2.7 version follows from codebook point 3, fixed in advance. Check what is already pre-registered before labelling something exploratory, even when an earlier message says to.
- **A circular assert is not a check** (rule 20). The real check was against src/14's file, built from an independent v0.2 build.
- **Say which N goes in the FPC** when weights and sampling frame differ.
- **Check file numbering against parallel sessions.**

## What was run
1. Offline rebuild: `env -u UV_NATIVE_TLS uv run python src/04_full_download.py --offline` (exit 1, 18-0474 missing, 0 requests), `05_full_parse.py`, `07_full_build.py`. speeches.csv SHA-256 `64b778d4…`, as in the freeze session. `09 --check`, `13 --check` True; git status clean.
2. `uv run python src/15_codebook_v1_ab.py > results/07_ab_stdout.txt`. Run twice: all six outputs byte-identical.
3. Checks that ran (not traced only): domain counts per set and stratum equal `06_label_changes_hand_label_sets.csv` (all 20 rows); first-round agreement in rows 2.6, 2.7 and prepared equals `04_hand_label_agreement.csv`; inside the v1 domain v1 and v0.2 labels are identical; a(v1) = a(v0.2) in every cell and draw. Hand check: combined set, v0.2 b = (538·1/21 + 378·5/16 + 114·4/10) / 1030 = 0.1838; v1 b = (538·1/21 + 378·5/16 + 5·0/1) / 921 = 0.1561; a = 18/33 = 0.5455. Lookup-name tokens in the outputs: only "manuel" (column names).

## Results

### Agreement of v1 on its domain (`results/07_v1_agreement.csv`)
| set | in domain | agree | reweighted agreement | 95% (stratified normal, FPC) | flag |
|---|---|---|---|---|---|
| A1 first round | 75 of 100 | 47 | 0.646 | 0.518–0.774 | optimistic (rule 21); two labelling regimes |
| A2 round 2 | 49 of 50 | 29 | 0.587 | 0.442–0.732 | not optimistic; criterion "delivery"; labels known to Manuel when he decided |

- Per v1 rule label, A1: prepared 0.654, spontaneous 0.632. A2: prepared 0.600, spontaneous 0.563.
- Inside the domain v1 = v0.2, so A1 is the v0.2 agreement on the same 75 speeches: v1 does not improve agreement inside its domain, it only drops speeches.
- The v1 other-spontaneous post-stratum has 1 labelled speech in each set; its variance is not estimable (term 0) and it weighs 5 / 921 of the spontaneous label.
- Whole samples: counts only, `results/07_v1_agreement_counts.csv`.

### a, b, a − b (`results/07_ab.csv`)
| set | version | strata | a | b | a − b | bootstrap 95% a − b | draws a − b ≤ 0 |
|---|---|---|---|---|---|---|---|
| combined 80 | v1 | all three | 0.5455 | 0.1561 | 0.3894 | 0.187 to 0.583 | 0 / 2000 |
| combined 80 | v0.2 | all three | 0.5455 | 0.1838 | 0.3616 | 0.157 to 0.555 | 1 / 2000 |
| combined 80 | v1 | without 2.7 | 0.5455 | 0.0472 | 0.4983 | see file | 0 / 2000 |
| combined 80 | v0.2 | without 2.7 | 0.5455 | 0.1092 | 0.4362 | see file | 0 / 2000 |
| round 2 50 | v1 | all three | 0.6000 | 0.1329 | 0.4671 | see file | 0 / 2000 |
| round 2 50 | v0.2 | all three | 0.6000 | 0.1189 | 0.4811 | see file | 0 / 2000 |

- Every cell: ≤ 2.5% of draws with a − b ≤ 0, so the correction interval is bounded under the pre-registered rule. That is the label half only; the deputy half of the bootstrap is not done yet.
- v1 b is lower than v0.2 b in the combined set because 4 of the 10 other-spontaneous speeches there were labelled prepared, all Step 1 replies, now out of the domain. In round 2 v1 b is slightly higher because v0.2's other-spontaneous stratum (0 of 2 prepared) carried weight 114 / 1030 and now 5 / 921.
- Comparison rows (estimated domain size) differ little here only because the one in-domain speech is labelled not prepared.

## Pipeline notes
- src/15 imports 09 (`load`, `draw`, `read_file`, `stratum_of`, `STRATA`) and 13 (`draw_round2`, `OUT3`); neither was modified.
- src/10 was not re-run (it rewrites committed results).
- The combined set is treated as a simple random sample within stratum of the pool minus the first 70 labels (FPC frame 521 / 361 / 96 / 1656); argument in src/15's docstring.

## Open (for Manuel)
- Choices marked `pending Manuel` at the end of `mistakes.md`.
- The corrected estimate (ratio) and the deputy half of the bootstrap: need the test half and the frozen marker list.
- codebook.md examples still not replaced by real speech_ids (carried over).
