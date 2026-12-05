# Run 1 learnings (AGENTS.md rule 13)

Tool: Claude Code on the web (CLI 2.1.336); model: claude-opus-5-5 (configured and last served, per get_session; effort high).
Run 1 covers the test half, main sample B, stages 0–7, one commit and report per stage. Every number below sits in the named `results/` file. This note adds no number of its own.

## What run 1 produced (pointers, not results)
| stage | script | results |
|---|---|---|
| 0 data | src/21_stage0_data.py | results/12_analysis_test_half.csv, 12b |
| 1 descriptive | src/22 | results/13_descriptive.md |
| 2 headline | src/23_stage2_main_test.py | results/14_main_test.md (check: 14_main_test_check.md; skill check: 14b_*) |
| 3 event study | src/24_stage3_event_study.py | results/15_event_study.md (check 15_*_check.md) |
| 4 placebo, permutation | src/25_stage4_placebo.py | results/16_placebo_permutation.md (check 16_*_check.md) |
| 5 robustness | src/26_stage5_robustness.py | results/17_robustness.md (check 17_*_check.md) |
| 6 additive, prediction | src/27_stage6_additive.py | results/18_additive_prediction.md (check 18_*_check.md) |
| 7 misclassification correction | src/28_stage7_correction.py | results/19_misclass_correction.md (check 19_*_check.md) |

The headline stays the stage-2 estimate on B, read from its CI (results/14_main_test.md). Everything after it is secondary.

## What went wrong, by type (mistakes.md)
**Counts.** 25 rows whose session task names run 1, follow-up rows included and the last row, about this note's own draft, also included. They were counted with awk on the table rows dated 3–4 Dec 2026, not from memory.

| error_type | rows |
|---|---|
| claim.overstated | 8 |
| method.wrong | 4 |
| choice.unasked | 3 |
| rule.broken | 3 |
| other.unclear | 3 |
| code.runs_but_wrong | 2 |
| number.invented | 2 |

| found_by | rows |
|---|---|
| fresh_session | 10 |
| manuel_by_hand | 8 |
| agent_itself | 6 |
| check_script | 1 |

A first draft of this note listed the mistakes from memory and left out the stage-0 and stage-2 rows. The counts above replace it.

**Patterns**
- **Plans written from memory of plan.md and of the data.** The stage-5, stage-6 and stage-7 method.wrong rows:
  - unknown-side speeches kept;
  - sample-size predictions scored on B instead of A;
  - a count of speeches under 150 tokens, which is 0 by construction (src/21 asserts it);
  - the 8% comparison on the corrected scale, which counts the dilution twice;
  - round-2-alone a and b omitted.

  In each case the clause or assertion that settles the point was already in the repository.
- **Sentences that claim more than the table** (claim.overstated, the largest group). Stage 0 has several. Later examples:
  - stage 2;
  - stage 4: "few deputies" (48 of 57 had both types);
  - stage 6: "underestimated levels and variability" (one cause: the level of the rate).
- **Numbers without a file:** 17.6% and 15.9% were hard-coded. They are now read from results/12b by `power_values()`.
- **A check that read the wrong file:** the stage-2b rule-2 check.

Only 1 of the 25 rows was found by a check script. The independent recomputations confirm numbers; they cannot see a wrong definition, a wrong reference sample or an overstated sentence. Those were found by a fresh session or by Manuel.

## What to keep for run 2
1. **Before writing a plan,** quote the plan.md clause each step implements (line number), and grep the code for assertions that already settle a data property. Two stage-7 mistakes and the stage-5 mistake would have been caught this way.
2. **For every comparison with a threshold or a prediction,** write down which sample and which scale the threshold was set on (A vs B; observed vs corrected) before scoring.
3. **Name checks by what they are.**
   - Independent in code: the model refit with statsmodels formula.
   - Formula check: the inputs are another script's outputs.
   - Arithmetic check: on saved draws.

   Only the first one recomputes a result independently.
4. **Keep numbers out of the code.** Every threshold or bound a script prints is read from a results file.
5. **Time a few draws before any bootstrap or permutation and say the estimate.** Stage 7: 0.15 s per draw, about 5 minutes (stdout of the timing run, reported in chat).
6. **Chat summaries follow the same rule as results files:** each number has a file, each verdict has a CI, and no sentence claims more than the table.
7. **Summaries of the mistakes log are counted from the file,** not recalled.

## Open items for Manuel
- Choices listed under "Choices the agent made without asking" in mistakes.md, stages 2b–7, all "kept: pending Manuel".
- Run 2 (fresh session, plan.md "Verification" item 5): compare with run 1 and explain each difference.
