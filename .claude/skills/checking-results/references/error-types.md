# Error types

Fixed list. Use exactly one label per mistake. If none fits, use `other.unclear`; when five mistakes share the same gap, propose a new label to Manuel.

## data.changed_silently
Definition: rows, columns or values were filtered, dropped, merged or recoded without printing the count and the reason.
Example: the parser dropped speeches with no group and did not say how many.
Not this: the script dropped rows and printed the count, but the rule was not in `plan.md`. That is `choice.unasked`.

## data.parse_error
Definition: the derived data does not match the source page.
Example: two consecutive turns merged into one speech; a speech attributed to the wrong speaker.
Not this: the source page itself is wrong or incomplete. That is `other.unclear`, with a note.

## method.wrong
Definition: the method does not do what `plan.md` says, or cannot answer the question.
Example: standard errors not clustered by deputy; fixed effects left out.
Not this: the method is as planned but the code has a bug. That is `code.runs_but_wrong`.

## code.runs_but_wrong
Definition: the code runs without error and gives a wrong result.
Example: the rate is divided by characters instead of tokens.
Not this: the code crashed and was fixed before producing output. Do not log crashes.

## number.invented
Definition: a number in a report or message has no file in `results/` behind it, or does not match that file.
Example: the summary says 412 deputies; the table says 398.
Not this: a number correctly copied from a wrong table. Log the table's error instead.

## claim.overstated
Definition: the text claims more than the design supports.
Example: "deputies used ChatGPT"; a causal claim from a before-and-after difference.
Not this: a wrong number. That is `number.invented` or `code.runs_but_wrong`.

## choice.unasked
Definition: an analysis choice was made that is not in `plan.md` and was not put to Manuel.
Example: the agent picked a different minimum speech length.
Not this: a choice that was listed and approved.

## rule.broken
Definition: a rule in `AGENTS.md` was not followed.
Example: a script printed post-2022 speech text; a file in `data/raw/` was edited.
Not this: a behaviour no rule covers yet. Log it under another type and add the rule.

## rerun.differs
Definition: the same task, re-run, gave a different result or cannot be re-run.
Example: a fresh session produced a different headline number; a seed was not fixed.
Not this: a difference fully explained by a deliberate change in the plan.

## other.unclear
Definition: none of the above fits.
