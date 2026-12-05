# Session log

Which agent session did what, under which level of human oversight. Input for the verification and reflection sections of the write-up.
Written by the advisor session on 2026-12-01 from the conversation record and Manuel's answers. Model names per session are in the Models table of `plan.md`.

Tool: **Claude Code on the web** (claude.ai/code), cloud sessions on the environment `parliament-llm-language` (network limited to the package registries and `www.camera.it`, `documenti.camera.it`, `dati.camera.it`), except where stated. In the write-up, name the tool as "Claude Code on the web", not just "Claude Code", and say that the course brief's tool is OpenCode and that the switch was approved by the professor (`docs/professor-reply.md`).

## Sessions

Oversight: **manual** = Manuel approved the plan, then every action one by one. **auto** = Manuel approved the plan, then the session ran in auto mode (actions not approved one by one).

| Date | Session | Branch | Oversight |
|---|---|---|---|
| 16 Nov | Setup check, local (Claude Code on Windows) | none | manual |
| 16 Nov – | Advisor session: design review, `plan.md` and `codebook.md` drafts, merges into `main`, side table rows, these notes. Not on the project environment (camera.it blocked). Its changes to `plan.md` and `codebook.md` went through a review branch and Manuel's approval, except small record-keeping commits | `claude/peaceful-meitner-5qwxk6` and `main` | auto |
| 17 Nov | Phase 1 feasibility (10 sittings) | `claude/jolly-allen-t3jd15` | manual |
| 17 Nov | Same session: save `uv sync --locked` as the environment's setup script | none (no repository change) | manual |
| 17 Nov | Prediction before analysis (`results/prediction.md`), fresh session, read only `plan.md`, `questions.md`, `codebook.md` | `claude/serene-maxwell-xvbzq2` | manual |
| 17 Nov | Full sample build (310 sittings drawn, 309 downloaded) | `claude/zen-feynman-87pqq7` | auto |
| 18 Nov | Codebook v0.2 (keyword rules) and rebuild | `claude/codebook-v0.2-rebuild-9b9olp` | auto |
| 18 Nov | Hand-label file, 50 stratified speeches | `claude/happy-noether-mxnt41` | auto |
| 19 Nov | Hand-label file, 50 more (100 in total) | `claude/happy-noether-mxnt41` | auto |
| 30 Nov | Agreement with hand labels, decision rule, codebook v1 draft | `claude/cool-babbage-cqijse` | auto |

## Things to report

1. **An incomplete instruction caught by the agent (17 Nov, Phase 1).** The advisor asked the Phase 1 session to remove stage directions from the text. Before acting, the session found that "stage directions" was ambiguous in the source (827 italic segments opening with "(", 800 italic segments without brackets, 608 brackets in plain text) and asked which to remove. The instruction was incomplete; the agent's question, not a later check, prevented a wrong removal.
2. **Two actions blocked by the session's safety check (advisor session, 18 Nov).**
   - Reading `results/03_unmapped_headings.csv`: blocked because heading text can contain deputies' names (AGENTS.md rule 19). The codebook was extended with keyword rules instead, written without reading that file, and coverage was then checked by a project session.
   - Changing the pre-set decision threshold for codebook rows 2.6 and 2.7 on Manuel's request: blocked as an agent changing a pre-registered threshold. Manuel made the change himself, before seeing any label (logged in `mistakes.md`).
3. **Hand-label sample size history.** Planned 200 (16 Nov), reduced to 150 for time (17 Nov), replaced by 50 stratified blind speeches (18 Nov), raised to 100 at the professor's request (19 Nov).
4. **What was cut, and why (decided 30 Nov).** First cut to fit a 3 December deadline; when the deadline turned out to be 6 December, everything was restored except:
   - a second, independent labeller (dropped for time; the person who wrote the speech-type rule is the only labeller);
   - hand labels for the codebook rows still marked "to verify" other than 2.6 and 2.7 (low value: the main test is also reported without them);
   - the hand check of parsed speeches on the full sample, reduced to 15 speeches (the Phase 1 checks covered 10 sittings only).
   Restored: the permutation test, three separate analysis runs (step by step, autonomous, fresh session with another model), and a critic session that audits the analysis.
5. **Sessions in auto mode.** The full build, the codebook v0.2 rebuild, both hand-label sessions and the agreement session ran in auto mode after Manuel approved their plans. Their actions were not approved one by one; what they did is known from their own reports, the committed files, and the checks in `results/`. Phase 1 and the prediction ran with every action approved by hand.

## Commitments for the remaining work (Manuel, 2026-12-01)

To keep Manuel's own oversight visible and to limit correlated errors between agents running the same model:

1. **Write-up:** describe the harness openly as two levels, an advisor agent session and worker agent sessions; say which errors were found by whom (Manuel, a worker session itself, the advisor, a fresh session); discuss the risk that agents checking agents of the same model share blind spots.
2. **Recomputation in R:** Manuel recomputes the headline number himself in R on his PC, with no agent.
3. **Autonomous run (run 2):** Manuel writes a short prompt himself, without the advisor's help, and the session decides on its own; compared with the step-by-step run (run 1).
4. **Run 3 with another model** (e.g. Sonnet), to introduce a different model.
5. **Critic session:** Manuel writes its prompt himself; the advisor may look at it afterwards.

## Plan reviews by a separate session (Manuel, from 2026-12-02)

From the codebook-freeze session on, Manuel had a separate session review each worker session's plan before approving it, checked the points against the committed files and code, and sent them to the worker session himself. Errors found this way are logged with found_by = fresh_session (or manuel_by_hand where he found them himself); where a point traced back to the advisor's prompt, the advisor logged its own part.
