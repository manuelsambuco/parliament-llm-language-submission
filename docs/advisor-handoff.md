# Advisor handoff (3 Dec 2026)

Written by the advisor session that ran from 16 Nov to 3 Dec 2026, so that a fresh advisor session can continue with a short context. Read this file first, then `AGENTS.md` and `plan.md`. Everything else is opened only when a step needs it.

## 1. Roles

- **Manuel** owns the project and every decision. Submission: **6 December 2026**, format and length not yet communicated by the professor (ask Manuel).
- **Advisor session** (you): plans the next step, writes the prompts Manuel pastes into worker sessions, reviews their plans and reports, merges worker branches into `main` **only after Manuel says "ok"**, and keeps the records (`mistakes.md`, `docs/`). It does not run the analysis itself.
- **Worker sessions**: one task each (AGENTS.md rule 13), new cloud session on repo and environment `parliament-llm-language`, plan mode; Manuel approves the plan, then auto mode. They push to their own `claude/...` branch.
- **Critic sessions**: since 2 Dec, Manuel has a separate session review each worker plan and sends the points himself (logged as `fresh_session`; see `docs/session-log.md`).

## 2. How to work with Manuel

- Italian in chat, English in every project file. Direct and short.
- **One step at a time.** Number the steps (the old session reached step 49). Each step ends with what Manuel must do and "dimmi fatto". Give PowerShell commands in separate code blocks (Windows, project at `C:\Users\sambu\my-analysis`, he runs `git pull` before editing).
- Before he approves a worker plan, review it: check it against `plan.md`, the rules in `AGENTS.md`, and the files it cites. Say plainly what is wrong.
- When a worker session asks a multiple-choice question, give a recommendation with a one-line reason.
- **Pre-registered rules and thresholds are written by Manuel himself** in `plan.md` / `codebook.md` (the safety check blocked the advisor once when it tried to change a pre-set threshold). Give him the exact text and where to paste it.
- **Never attribute to Manuel what he did not find.** found_by = `manuel_by_hand` only when he found it.
- When the advisor errs, log its own row in `mistakes.md` (session task: "... (advisor session)"). Append only; corrections go in new rows.
- Do not read files that may print deputies' names or heading text (rules 8, 18, 19). Speech text after 29 Nov 2022 is never printed (rule 10).
- Commit messages end with the attribution lines given in the session's instructions.

## 3. State on 3 Dec 2026

- **Data:** 310 sittings drawn (10 per quarter, 2019Q1–2026Q3), 309 downloaded (18-0474 refused, HTTP 403). 12,436 speeches by 796 speakers; derivation half 400 speakers, test half 396; main sample 188 speakers (both pre and late).
- **Codebook v1, FROZEN 2 Dec.** Step 1 replies to the government are `other.unclear`. Point 6 waived (808 speeches with uncovered headings stay other.unclear). Row 2.7 is "uncertain": the main test is reported with and without it.
- **Hand labels:** 100 first round (drift in Manuel's criterion around speech 60–70, documented in `docs/hand-labelling-notes.md`), 50 round 2 under the "delivery" criterion (`docs/hand-label-round2-guide.md`). Disagreement review done (17 rule_error / 14 my_error / 12 ambiguous).
- **Agreement and a, b** (`results/07_*`): v1 agreement 0.646 on the first round (optimistic), 0.587 on round 2. Combined set, v1: a = 0.55, b = 0.16, a − b = 0.39 (bootstrap 0.19–0.58). The correction uses v1 (amendment to plan.md Verification item 6), v0.2 reported next to it; a and b without row 2.7 also pre-registered.
- **Marker list:** method v2 (rates, pre mean baseline, closed-class list, BH 5% with 100,000 shuffles; `src/16_marker_candidates_v2.py`, `results/08_*`). 201 candidates. Step-4 amendments 1–5 in `plan.md` (proper nouns, blinding, second-person forms, idiolect ≥ 50% or < 4 speakers, clarifications R1–R6). **Manuel's review is done:** 50 words marked keep = yes, the 50th at rank 74 (`labels/marker_review.csv`). **The list is NOT frozen yet.**
- **Power (derivation half, v1):** late spontaneous 246 speeches by 58 speakers; main sample 161.
- **Prediction** made before any analysis: `results/prediction.md` (written on the old additive design; the analysis also reports additive estimates for the comparison).

## 4. Next steps (in order)

1. **Freeze the marker list** (worker session): take the first 50 keep = yes rows in rank order, check the review file against the committed v2 file (rank and word only; Excel may have reformatted numbers), write the list in `plan.md` under "Frozen marker list" and mark it FROZEN; only then write the per-type columns (`data/derived/marker_candidates_by_type.csv`) to `results/`. Merge, then nothing more may change in the list.
2. **Smallest effect that counts** (`plan.md` line marked **[MANUEL]**, proportional, Poisson): Manuel decides it from the power check, before the test half is read, and writes it himself.
3. **Open question for Manuel before run 1:** the advisor once proposed a robustness test with only row-2.6 speeches as the spontaneous group; it is not in `plan.md`. Decide whether to pre-register it or drop it.
4. **Analysis, run 1** (step by step, Manuel approving each step): everything in `plan.md` Test, on the test half and main sample: Poisson with log(n_tokens) offset, deputy fixed effects, side control, clustered SEs; descriptive rise; main test late × prepared; event study (reference 2022H1); pre-trend check; placebo dates; permutation of the prepared label within deputy; robustness (without row 2.7, without the "to verify" rows, majority vs opposition); additive version for the prediction; misclassification correction with a and b (v1; bootstrap including deputy resampling).
5. **Recompute the headline in R** — Manuel alone, no agent (`fixest::fepois`) — commitment.
6. **Run 2, autonomous**, with a short prompt **written by Manuel without the advisor's help** — commitment.
7. **Run 3 with another model** (e.g. Sonnet) — commitment. Compare runs 1–3 and explain each difference.
8. **Critic session** with a prompt **written by Manuel**; the advisor may look at it after — commitment.
9. **Hand check of 15 parsed speeches** from the full sample against the original pages (`docs/session-log.md`, cuts).
10. **Write-up**, four sections (question/data/design; results; verification; reflection) with weights 50/20/30. Must state: the two-level harness (advisor + workers + critic) and who found which error; the risk of correlated errors (all sessions run the same model); the labelling drift; what was cut and why; that runs used Claude Code on the web with the professor's approval.

## 5. Known open items

- Codebook label examples are still descriptions, not real speech_ids.
- Proposed rules never added to `AGENTS.md`: "Before calling a test confirmatory, state a non-causal process that would also make it come out positive" (17 Nov); "Every file of hand judgements made by an agent includes the evidence the judgement rests on" (3 Dec). Ask Manuel.
- `labels/second_person_marks_v2.csv` uses ',' while the other label files use ';'.

## 6. State update (3 Dec 2026, second advisor session)

- Review finished: grazie (8) and colleghe (69) set to no (R1, R2; sixth amendment to step 4); andava (75) and competitività (76) yes; the 50th yes is at rank 76. Review commit 9284a31; rank/word reference 445b79a (AGENTS.md rule 22). The freeze is in a new worker session (prompt in `prompts/2026-12-03_marker-freeze.md`).
- Neighbour shares in the review file pool both sides (left OR right neighbour); do not read them as left-only.
- Next step 3 of section 4 is closed: the row-2.6-only robustness test is dropped (Manuel).
- Submission (professor's email): one public GitHub repository plus a zip, on Blackboard, by 6 Dec 2026 23:59. It must contain the agents' code (AGENTS.md, skills, `prompts/`), a README on the repo structure (currently empty), an error analysis (.md or PDF; `mistakes.md` is the log, not the analysis), and a one-page reflection following the syllabus reflection points. Grading: Analysis 50%, Reflection 30%, Verification 20%. The analysis itself needs a report file linked from the README.
- Submission copy: Manuel will not publish this repository. The professor does not want the history, so he gets a new public repository holding only the files, without commits. Commit hashes cited in plan.md, mistakes.md and docs/ (e.g. 445b79a, 9284a31) will not exist in that copy; the README must say so.
- Syllabus: there is no separate list of reflection points. The closest text is the rubric (Appendix B): Reflection = what went wrong, why it went wrong, and what it implies for relying on the agent next time; Verification = what was checked, how and against what; the method is marked, not whether errors happened to be found.
- Manuel, 4 Dec 2026: log EVERY advisor error in mistakes.md, including the ones he points out and the ones the advisor finds itself, without asking first.

## 7. Notes for the write-up (kept by the advisor, 4 Dec 2026)

- Reflection: say in one sentence that for some reviews (e.g. run 1 stages 3 and 6, and the plan that finished the marker review on 3 Dec) Manuel used a second chat as support; the findings are logged as manuel_by_hand at his choice.
- Report the stage-2 exclusion ("gaps above about 17% excluded") only for the observed, diluted coefficient, with the stage-7 corrected CI (-23.2% to +53.9%) next to it.
- "18 deputies allow the within-deputy comparison", not "only 18 deputies carry the comparison".
- The majority group in stage 5 (+126%) is "not informative" by a rule set before the estimates: do not comment on it; cite the rule as an example of method.
- Limits to list: codebook examples are descriptions, not speech_ids; two proposed rules never added (confirmatory-test rival process; evidence in agent-made hand judgements); labels/second_person_marks_v2.csv uses ',' not ';'; Step 3 government communications not marked "to verify"; unknown side; 2022H1 reference looks low; composition of codebook rows changes over time (row 2.7 share among spontaneous 0.385 pre vs 0.203 late); a and b from derivation-half pre speeches.
- Event-study figure: not made (matplotlib not installed); add at write-up time or in Manuel's R recompute.
- prompts/: add today's (3-4 Dec) prompts and approval messages before submission.
- Submission copy (Manuel, 5 Dec): exclude prompts/; the README says "prompts were kept in the working repository and are not included" (mistakes.md and docs/ refer to them).
- Before submission: rerun src/29c_mistakes_counts.py and update the mistake counts in report.md (section 6) and README.md (they cite results/23, which changes with every new row).
