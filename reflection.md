# Reflection

## What I did

I asked whether speeches in the Italian Chamber of Deputies shifted towards the vocabulary that rose after ChatGPT. A plain rise was guaranteed by how the words were chosen, so the real test was whether it was larger in prepared than in spontaneous speeches of the same deputies. The answer is inconclusive (+4.2%, 95% CI −7.1% to +16.8%), as I had written down before seeing any estimate: the test had 80% power only for gaps above about 26%, against the 8% I had decided counts.

## How I worked, and why

An advisor session planned each step and wrote the prompts; worker sessions each ran one task, in plan mode, after I approved their plan. Each layer answered one risk. Approving plans before code stopped the agent from making analysis choices silently: a choice is cheap to change in a plan. A second, autonomous run tested whether `plan.md` alone could reproduce the analysis. A run with another model was there because sessions of one model share blind spots that their agreement cannot reveal. I wrote the R recompute of the headline myself so that one check owed nothing to an agent's code. A critic audited the first run, and my hand checks covered what no agent could judge for me: whether labels and parser match the pages.

## What went wrong

- `plan.md` defined the main sample twice. Three sessions, the advisor included, used it without noticing; I found it reviewing stage 0, and the sample changed.
- The blind runs were not fully blind: run 2 read earlier results in commit messages.
- I erred too: my labelling criterion drifted around speech 60–70.

## Why it went wrong

Agents write with more confidence than their evidence: overstated claims are the largest category in the log. My instructions left room: a plan that said two things, prompts that bundled tasks. And agents act on what is in front of them, not on what they should check. Behind these is one pattern: the agents found almost all their code errors themselves, because running code exposes them, but only 15 of 88 errors of judgement (`results/23_mistakes_counts.md`). The advisor, which directed the others, caught few of its own: supervising did not make it a better judge of its own work. At least 25 of the 63 errors counted as found by me were found by a second chat I used for reviews.

## What it implies for relying on the agent next time

- I would trust an agent with code that it runs and checks with separate code, not with judgement: every claim, method and choice needs a reader who did not write it, whatever the model.
- I would put every rule and threshold in the plan, defined once, before any data.
- I would enforce the isolation of blind runs rather than request it.
- I would hold myself to the rule I set the agents and write my own criteria down before starting.

## How I connect the dots

The research design and the supervision of the agents had the same trap. A rise guaranteed by construction says nothing about ChatGPT; four runs that agree say little about correctness when they share one plan and, three of them, one input file. In both cases the only evidence that counts is a check that could have failed: the prepared–spontaneous gap for the question, a reader who did not write the text for the agents. I expected the mistakes to be in the code; most were in the words, and fixing them meant editing out a confident fluency, in a project about whether fluent machine-written language is spreading.
