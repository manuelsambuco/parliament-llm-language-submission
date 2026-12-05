# AGENTS.md

Project: did speeches in the Italian Chamber of Deputies shift towards LLM-typical vocabulary after ChatGPT? Course 20595, individual AI project. Half the grade is about catching the agent's mistakes, so never hide, smooth over or silently fix one.

Talk to Manuel in the language he writes in. Write every project file in English.

## Where things are

- `plan.md`: question, theory, test, falsifier, frozen marker list. Read it before any analysis.
- `data/README.md`: every column, thing, relation and rule. Read it before touching data.
- `codebook.md`: speech-type labels. Read it before classifying speeches.
- `mistakes.md`: log of agent errors. Append to it; never rewrite old rows.
- `questions.md`: the five questions this project must answer.

## Rules

1. Never modify anything in `data/raw/`. Derived files go in `data/derived/`.
2. After every filter, merge or drop, print the number of rows before and after, and the reason.
3. Every number in a write-up comes from a file in `results/`; name the script that made it.
4. Follow `plan.md`. Ask before changing anything in it, and list every analysis choice you make that it does not cover.
5. Fix random seeds. Log the prompt, output, model name and version of every model call.
6. No causal claims unless the design supports them. Say "I am not sure" when you are not.
7. We measure language, not AI use. Never write that a speech, a deputy or a share of speeches "was written by AI".
8. Never print or report an individual deputy's name. Use `speaker_id`; report at group or aggregate level.
9. Never ask a model whether a text was written by AI.
10. Scripts must never print the text of any speech dated after 29 Nov 2022. Print counts and structure only.
11. Until the marker list in `plan.md` is marked FROZEN, no script may compute word frequencies on the test half.
12. Download politely: one request at a time, a pause between requests, never re-download a cached file, log failures. Save each report gzipped as `data/raw/leg{NN}/sed{NNNN}.html.gz` and commit `data/raw/` after each download batch.
13. Start every task in plan mode. One task per session. Before ending, write what you learned into a file.
14. When you make a mistake or Manuel finds one, add a row to `mistakes.md` with an error type from `.claude/skills/checking-results/references/error-types.md`.
15. Record at the top of every file in `results/` the tool (Claude Code on the web or local) and the model name and version of the session that produced it.
16. Never commit `data/derived/speaker_lookup.csv`. The script that makes it must rebuild it deterministically from `data/raw/`, so every speaker_id is the same in every session.
17. Commit and push before ending a session: the cloud container is deleted afterwards.
18. Inspection code prints tag/class counts or masked text only; never print link `title` attributes or `presidenza` lines.
19. Agenda headings can contain deputies' names: never print heading text; print types or counts only.
20. Before saying a check passes or fails, trace the code path or run it, and say which.
21. After a rule change, agreement is reported only on the speeches the new rule labels prepared or spontaneous, flagged if the change was decided on the same labels.
22. A check against a reference file must name a version that the step under check cannot have changed (a commit hash).
23. When plan.md defines the same thing twice in different ways, list the conflict and ask Manuel before applying either definition.
24. Never report which deputy-name token a check matched, not even when it equals another person's name; report counts only.
25. Never compare a point estimate with the falsifier or the threshold without its CI; a verdict needs the CI.
26. No estimates or results in commit messages; a session that must not see earlier results does not print commit messages.
27. A write-up lists every plan.md Test item and every questions.md question, with its result or the reason it is missing.

Add a rule here each time a mistake should not be repeated.
