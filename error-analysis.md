# Error analysis

How the agents' errors were found, what kinds they were, why they happened, what they changed, and what that implies for relying on agents. `mistakes.md` is the log, one row per error; this file is the analysis. The logs of runs 2 and 3 (`mistakes1.md`, `mistakes3.md`) are also copied into `mistakes.md`.

Drafted by the advisor session and rewritten by a separate review session (Claude Code on the web, claude-opus-5-5), for Manuel to check. Counts come from `results/23_mistakes_counts.md` (`src/29c_mistakes_counts.py`, run on `mistakes.md` at 164 errors) and change with every new row. Commit hashes cited in `mistakes.md` and `docs/` refer to the working repository and do not exist in the submission copy.

## 1. The harness: who did what

| Role | Who | Model | Task |
|---|---|---|---|
| Owner | Manuel | — | Every decision in `plan.md`; approved every plan before it ran; hand labels, marker review, hand check, R recompute |
| Advisor | one long-running Claude Code session, renewed when its context filled | claude-opus-5-5 | Planned each step, wrote the workers' prompts, reviewed their plans and reports, kept `mistakes.md` and `docs/` |
| Workers | one session per task (data build, codebook, markers, power, run 1 stage by stage) | claude-opus-5-5 | Wrote and ran the code, in plan mode, one task per session |
| Run 2 | autonomous session, prompt written by Manuel | claude-opus-5-5 | Whole analysis again, code rewritten |
| Run 3 | autonomous session on Manuel's PC | Codex, GPT-6 family | Whole analysis again, on run 1's analysis file |
| Critic | separate session, prompt written by Manuel | Codex, GPT-6 family | Independent review of run 1 (`docs/critic-report.md`) |
| Review sessions | fresh sessions, and a second chat Manuel used for some reviews | claude-opus-5-5 | Reviews of plans, of the draft report, of `data/README.md`, of this file |

Claude Code on the web was used with the professor's approval (`docs/professor-reply.md`). 157 of the 164 logged errors were made by claude-opus-5-5 sessions and 7 by Codex sessions; most checks also ran on claude-opus-5-5. Errors that one model makes systematically could therefore pass every check except run 3, the critic, the R recompute and Manuel's own reading.

## 2. Method

- **What counts as an error.** Any wrong output, overstated claim, unasked choice or broken rule, logged when found, whether or not it reached a file. One row is Manuel's own error (his labelling criterion changed during labelling); 7 rows only record Manuel's approval of a fix and are not counted. Rows are never rewritten: corrections are new rows.
- **What is not an error.** A choice not covered by `plan.md` that the agent noticed and listed (AGENTS.md rule 4) goes to the section "Choices the agent made without asking" of `mistakes.md` (187 entries) and is not counted; 118 of them were still marked "pending Manuel" until Manuel reviewed them in a block on 5 Dec. `choice.unasked` is a choice that was not listed.
- **How each error is described.** Date, session, model, one type from the fixed list in `.claude/skills/checking-results/references/error-types.md`, what happened, who found it, how it was detected, the fix, the new rule if any.
- **Who found it.** `agent_itself` is the session that made the error, including errors it disclosed when Manuel asked. `fresh_session` is any other agent session: a worker reviewing another's work, the prediction session, the critic, a review session. Findings of the second chat Manuel used for some reviews count as `manuel_by_hand`, at his choice (convention of 5 Dec, recorded in `mistakes.md` and applied by `src/29c` to the 20 rows of the reviews of the two drafts, which were logged as `fresh_session`). The split between Manuel and fresh sessions is therefore approximate.
- **Who made it.** A row counts as the advisor's if its session field names the advisor. Three more rows say the cause is also in an advisor prompt but are counted to the worker.
- **Limits of the counts.** They measure what was looked at and logged, not how often agents err. How finely an error is split is a choice: the 13 problems of the draft report are 13 rows, the 18 problems of `data/README.md` are one row. Errors are not weighted: a Windows command that was too long counts as much as a wrong main test. `other.unclear` (42) is a mixed category: blinding breaches, Git and Windows slips, omissions in plans and write-ups, the labelling drift.

## 3. What the counts show

| Error type | n | Manuel | Fresh session | Check script | Agent itself |
|---|---|---|---|---|---|
| claim.overstated | 48 | 22 | 16 | 0 | 10 |
| other.unclear | 42 | 22 | 11 | 1 | 8 |
| method.wrong | 27 | 9 | 13 | 0 | 5 |
| code.runs_but_wrong | 13 | 0 | 1 | 0 | 12 |
| rule.broken | 13 | 1 | 2 | 0 | 10 |
| choice.unasked | 13 | 7 | 6 | 0 | 0 |
| number.invented | 6 | 0 | 1 | 2 | 3 |
| data.changed_silently | 1 | 1 | 0 | 0 | 0 |
| data.parse_error | 1 | 1 | 0 | 0 | 0 |
| **total** | **164** | **63** | **50** | **3** | **48** |

1. **Agents find their own code errors, seldom their own errors of judgement.** 12 of 13 code errors were found by the session that made them, because running the code exposed them (one of the 12 is a crash, which `error-types.md` says not to log). Of the 88 overstated claims, wrong methods and unasked choices, 15 (17%) were found by the session that made them. The 0 of 13 for unasked choices is partly built into the definition (section 2): what agents did not do is notice when a choice went beyond what they had been asked.
2. **Many errors are in what was said about the numbers.** 48 overstated claims and 11 omissions in plans and write-ups (59 of 164) concern the text; 19 concern the numbers themselves (13 code errors, 6 numbers with no source or a wrong one). The headline was computed four times with the same result (run 1, run 2, run 3, R); three of the four used the same analysis file, so this shows that the computation is reproducible, not that its input is right.
3. **Errors were caught by sessions that had not written the work, more than by a different model.** 69 errors are the advisor's; 24 of them come from reviews of three drafts (14 from the draft report, 2 from the README, 8 from this file). The advisor found 9 of its own 69 (13%); the workers found 27 of their 82 errors other than code (33%). The rest of the advisor's errors were found by Manuel (44, at least 24 of them by the second chat) and by fresh sessions (16), 15 of them by sessions other than the critic, i.e. of the same model. A supervisor that writes plans, prompts and drafts is an author, and needs a reviewer like any author.

By date of logging: 16 on 17 Nov, 9 from 18 Nov to 1 Dec, 39 on 2 Dec, 31 on 3 Dec, 26 on 4 Dec, 43 on 5 Dec. The date is when a row was written, not when the error was made: of the 43 rows of 5 Dec, 24 come from the reviews of three drafts and 6 from the critic's findings on run 1.

## 4. Why the errors happened

Each cause is read from the rows of `mistakes.md`; one error can have more than one.

1. **Language stronger than the evidence** (the 48 overstated claims). Verdicts read from the sign of a point estimate whose interval contains 0 and 8%; a correction called "exact"; four forecast misses attributed to "one cause"; "only 18 deputies carry the comparison"; checks called verification when they compared a file with itself.
2. **Ambiguous or under-specified instructions.** `plan.md` defined the main sample twice, and three sessions used it before anyone noticed; prompts bundled four tasks in one session, or set a filter against a decision taken an hour before; three worker errors name an advisor prompt as a cause.
3. **Acting on what was in the context, not on what should have been checked.** Blinding was broken by what a session happened to print: run 2 by commit messages quoting run 1's results, run 3 by reading the power files beyond their power sections, the critic by listing file names. Parallel sessions chose the same script numbers. A session called a branch "ahead" from a stale reference.
4. **Rules known but checked after acting** (rule.broken, 10 of 13 found by the agent itself). Inspection commands printed names, headings or the start of a speech; the session saw the rule break only once the output was on screen.
5. **Memory instead of the source.** A number copied from a message without recounting; the advisor's list of mistakes by type and its attribution of who found two errors, both written from memory; this review's own claim about how one row was attributed, made without reading the logging convention.
6. **Saving time.** The advisor proposed cutting the planned permutation test and a partial rerun that would have mixed two runs in one results file; both were stopped by Manuel.
7. **Human error.** Manuel's labelling criterion drifted around speeches 60–70 of the first round (`docs/hand-labelling-notes.md`). It was found by comparing labels by order and led to a second round under one fixed criterion.

## 5. The errors that changed the project

| Where | Error | Found by | What it changed |
|---|---|---|---|
| Design | The main test was first additive, which widens the gap mechanically in the type with the higher rate; the event-study reference was a thin, partly post-launch half-year | the prediction session, which read only the plan | Poisson with a log-token offset; reference 2022H1 (`plan.md`, Test) |
| Design | The split-sample test was called "confirmatory", although a rise was guaranteed by construction | the agent itself | The falsifier became the prepared-versus-spontaneous comparison |
| Labels | Manuel's labelling criterion drifted during the first round | Manuel | Second round of 50 under the "delivery" criterion; a and b from it (`plan.md`, Verification, item 6) |
| Measure | Marker selection was first proposed with no correction for multiple testing (about 39 of 3,900 words would pass by chance) | the marker worker session, which asked before running (logged as `agent_itself`) | Benjamini–Hochberg with 100,000 shuffles (`plan.md`, Measure, step 3) |
| Measure | Review criteria misread ("almost always" for "mostly" inside a phrase); *grazie* ("grazie Presidente") kept | Manuel; a reviewing session | Clarifications R1–R6 and a sixth amendment; two words replaced before the freeze |
| Measure | A check of the frozen list compared a file with itself | Manuel | AGENTS.md rule 22 (reference = a fixed version) |
| Sample | `plan.md` defined the main sample twice; the literal definition let in 36 deputies whose "pre" was the first weeks of the new legislature | Manuel, reviewing stage 0 | Sample B, with A as sensitivity; power updated (MDE 23.4% → 26.1%); rule 23 |
| Verification | Checks presented as verification were circular (token counts against themselves; a script's output against its own earlier output) | a reviewing session (two); the worker (one more) | Renamed consistency or reproducibility checks |
| Verification | Membership of the main sample checked only through counts, not row by row | the critic | Reported as a limit |
| Power | The range "inconclusive between 8% and 20%" had no computation | the advisor itself | Replaced by the computed bound, 17.6% |
| Results | Verdicts read from the sign of a point estimate (worker and advisor) | Manuel; a reviewing session | Rule 25: no verdict without the CI |
| Results | Overstated readings: "large effects excluded", "exact" correction, "one cause", "only 18 deputies carry the comparison" | Manuel, the critic, the advisor itself | Rewritten in `report.md` as the evidence allows |
| Write-up | The draft report omitted planned results (second pre-trend check, additive model and prediction, ramp × prepared) and overstated others ("vocabulary that rose with LLMs", "all intervals contain 0") | a review session | Rule 27: a write-up covers every planned test and every question |
| Blinding | Runs 2 and 3 and the critic saw part of what they should not have | the agents themselves, reported to Manuel | Rule 26; recorded as limits of the independence of the runs |
| Data | A speech not merged across a change of chair; a substantive speech labelled procedural | Manuel's hand check (2 of 15) | Recorded as limits (`results/22_hand_check_result.md`) |
| Code | A sensitivity line printed another sample's power values; a count written as 0; a Windows-only crash | the critic; the agent itself; Manuel | Values corrected in the write-up; count and crash fixed |

None of these errors changed the headline estimate once it was computed. They changed the design, the sample, the measure, the power statement and above all what the report says.

## 6. How the checks compared

| Check | Against what | What it caught | What it could not catch |
|---|---|---|---|
| Manuel reading every plan before approval | `plan.md`, `codebook.md`, AGENTS.md | Conflicts with `plan.md`, unasked choices, wrong criteria, circular checks, verdicts without CIs | Errors inside code he did not trace |
| Check scripts written for each stage (`*_check_*`) | the stage's output, recomputed with separate code | Code and arithmetic errors | Errors shared with the original (same library, same input file) |
| Run 2 (code rewritten, same build scripts), run 3 (other model), R recompute (Manuel, fixest) | run 1's estimates | Implementation errors in run 1; all agree on every model with the same specification | Errors in `plan.md` or in the shared analysis file |
| Critic (Codex) | the code and the results files of run 1 | Six findings, all accepted: membership checked only in aggregate, overstated "exact" correction, stronger null of the permutation, mismatched forecast comparisons, a misattributed cause, a reporting bug | Anything upstream of run 1, outside its scope |
| Hand checks: 150 labels, the marker review, 15 parsed speeches | the original pages and Manuel's judgement | Label error (a − b = 0.39), review errors, two parsing and labelling errors | Errors outside small samples |
| Review sessions of the write-up and of `data/README.md` | `results/`, `plan.md`, `questions.md`, the code | 13 errors in the draft report; 18 problems in `data/README.md`, the most serious an assumption that a deputy keeps the same ID across legislatures, checked only on 15 deputies (checked afterwards on the full build: no person under two IDs, `results/24_idpersona_check.md`) | Errors inside code or results files: they re-ran nothing |

## 7. Rules added after errors

Rules 18–27 of `AGENTS.md` were added after logged errors: no names, link titles or headings printed in inspection (18, 19, 24); say whether a check was traced or run (20); report agreement only on the new rule's domain (21); check against a fixed version (22); list conflicting definitions in `plan.md` and ask (23); no verdict without the CI (25); no results in commit messages (26); a write-up covers every planned test and question (27). The log names rules 22, 23 and 25 directly and the others as proposals, because rows are not rewritten after a rule is approved; rule 26 has no linked row. Two proposed rules were never added: state a non-causal process that would also make a "confirmatory" test come out positive; every file of hand judgements made by an agent includes the evidence the judgement rests on.

## 8. What this implies for relying on agents

- Code: the agent can be trusted to find most of its own code errors if it runs the code and checks the output with separate code; that is where its self-checks worked.
- Judgement: claims, methods and choices need a reader who did not write them: Manuel, or a fresh session given the sources, not the author's summary. The advisor was no better at checking its own judgement than the workers were.
- Plans: every analysis choice must be in `plan.md` before data are read, with dated amendments; most consequential errors were found at plan review, before any code ran.
- Independence: blind runs must not share what they can see (commit messages, file names, results files). A different model (run 3, the critic) mostly confirmed what the same-model reviews had found, and the critic found one gap none of them had (sample membership checked only through counts); it is the only guard against errors one model makes systematically.
- Sources: every number in a text must be copied from a file, never from memory.

## 9. What remains uncovered

- Errors that all claude-opus-5-5 sessions share would not show up as disagreement between them.
- The parser and the codebook were checked on small hand samples (15 speeches, 150 labels); their error rates are known only roughly.
- The stability of the deputy ID across legislatures was checked by name on the full build (`results/24_idpersona_check.md`); a name spelled differently in the two legislatures would not be caught.
- Some errors were never logged: the log records what was found and was split by choice.
