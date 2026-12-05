---
name: checking-results
description: Checks an analysis before it is reported and logs every problem found. Use when asked to check, verify, audit or re-run results, and before writing up any number, table or figure.
---

# Checking results

Run these steps in order. Report what each step found, including "nothing found".

1. Recount the rows after every filter, merge and drop in the script, and compare with the counts the script printed.
2. Run every rule in the "Rules" section of `data/README.md` against the derived data. List each rule as pass or fail with the count of violating rows.
3. Recompute the headline number with a separate short script that shares no code with the original. Report both values and the difference.
4. Shuffle the period labels at random (seed 20595, 500 draws) and confirm the effect disappears. Report where the real estimate falls in the shuffled distribution.
5. Confirm no script printed speech text dated after 29 Nov 2022, and none touched the test half before the marker list was FROZEN in `plan.md`.
6. List every analysis choice in the code that is not written in `plan.md`.
7. For every number in the write-up, name the file in `results/` and the script that made it. Flag any number with no source.
8. Log each problem as a new row in `mistakes.md`, with an error type from `references/error-types.md`.

Never fix a problem silently. Log it first, then propose the fix and wait for Manuel.
Never edit `plan.md` or `references/error-types.md` as part of a check.
