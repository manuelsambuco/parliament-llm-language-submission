# Run 2: what I learned (4 Dec 2026)

Session: Claude Code on the web (CLI 2.1.337), claude-opus-5-5 (configured and last served, per get_session; effort high). Branch `claude/hopeful-turing-vsrfbh`. Numbers are in results/39_run2_summary.md; this file holds only lessons.

## About blinding
- `git log --oneline` is not blind-safe in this repository: run-1 commit messages quote results. A blind re-run should list commits with `git log --format=%h`, or not at all. The run-2 prompt did not name git history; prompts/2026-12-04_run2.md had already noted it. Proposed rule for AGENTS.md (for Manuel to decide): "Commit messages never quote estimates; blind sessions never print commit messages."
- The only run-1 number that run 2 reproduced exactly is one it had seen: the additive late × prepared. That agreement is therefore not evidence of independence. The Poisson numbers, event study, placebos, robustness checks and the correction were never visible.

## About the data and the plan
- The offline rebuild (src/04, 05, 07) reproduces every committed phase-3 file byte for byte. src/04 exits with code 1 because report 18-0474 is missing; this is known.
- Every count that plan.md states for sample B was reproduced from scratch: A − B = 36 deputies; 27 XIX pre speeches (24 / 0 / 3); 18 identifying deputies.
- The codebook v1 rule can be re-implemented from codebook.md alone (plus the heading normalisation that src/03 does). It matches src/07 on all 12,436 speeches.
- The pre marker rate is about 16 per 1,000 tokens. The prediction's working assumption was about 6, with a plausible range of 3–12.
- The event study is sensitive to its reference: 2022H1 has a lower prepared-minus-spontaneous gap than most pre half-years, so every later interaction looks positive against it. Reporting "mean late minus mean pre" next to the reference-based numbers makes this visible.
- The majority/opposition split cannot identify the majority side in late: almost no spontaneous speeches by majority deputies. Its estimate looks large and "significant", which is a trap; it needs the count printed next to it.

## About my own errors (mistakes1.md)
- Three of the five rows are errors in reporting or checking code, not in the estimates. One reversed the reading of a p-value in the summary draft. Re-reading every sentence of a write-up against the printed test is worth doing.
- In pandas, a None inside an object column comes back as NaN; test with `pd.isna`, never with `is None`.
- A check that reports FAIL needs the same scrutiny as one that passes: the rule-11 FAIL was the check looking in the wrong file.
