# LLM-typical vocabulary in the Italian Chamber of Deputies after ChatGPT

Individual AI project, course 20595 (Business Analytics), Bocconi, December 2026. Manuel Sambuco.

**Question.** After ChatGPT's release (30 Nov 2022), did speeches in the Chamber of Deputies shift towards the vocabulary that rose after 2022, and did it rise more in speeches written in advance than in spontaneous ones? We measure language, not AI use.

**Answer in one line.** The marker words rose (+22.3%, as expected by construction), but the test that could separate drafting with LLMs from a general drift of political language is inconclusive: late × prepared +4.2%, 95% CI −7.1% to +16.8%, against a smallest effect that counts of 8% (`report.md`).

## Where to find each part of the submission

| Part asked for | File |
|---|---|
| Analysis (report) | [`report.md`](report.md) |
| Error analysis | [`error-analysis.md`](error-analysis.md), built on the full log [`mistakes.md`](mistakes.md) (plus `mistakes1.md` and `mistakes3.md`, the logs of runs 2 and 3) |
| Reflection (one page) | [`reflection.md`](reflection.md) |
| Verification (what was checked, how, against what) | [`report.md`](report.md) §5 "Reproduction" and §8; [`error-analysis.md`](error-analysis.md) §6; [`docs/runs-comparison.md`](docs/runs-comparison.md) (runs 1–3 and R); [`docs/critic-report.md`](docs/critic-report.md); hand checks in `labels/` and `results/07_ab_report.md`, `results/22_hand_check_result.md`; data checks in `results/24_idpersona_check.md`, `results/25_rule_checks_17_19.md`, `results/26_main_b_rowcheck.md` |
| Code of the agents | [`AGENTS.md`](AGENTS.md) (the standing instructions every agent session loaded; 27 rules, most added after a mistake), [`.claude/skills/checking-results/`](.claude/skills/checking-results/) (the checking procedure and the fixed list of error types), and the analysis code the agents wrote in [`src/`](src/) |
| This guide | `README.md` |

## Repository structure

| Path | What it holds |
|---|---|
| `plan.md` | Question, theory, falsifier, measure, test, verification, the frozen marker list, every amendment with its date and reason, and the table of models used by each session |
| `codebook.md` | Rules that label a speech prepared, spontaneous, procedural or other (version 1, frozen) |
| `questions.md` | The five questions the project must answer |
| `data/README.md` | Every column, unit and rule of the data |
| `data/raw/` | The stenographic reports, gzipped, exactly as downloaded (public records of the Chamber): 315 report files (the 309 sampled sittings plus reports kept from the phase-1 trial) and, in `data/raw/lists/`, the monthly sitting-list pages from which the sample is drawn offline |
| `data/derived/` | Not included: rebuilt from `data/raw/` by the scripts (see below) |
| `data/side_table.csv` | Majority or opposition of each group under each government |
| `labels/` | Manuel's hand work: blind speech-type labels (100 + 50), the word-by-word review of the marker candidates, the hand check of 15 parsed speeches |
| `src/` | Scripts, numbered in the order they run (table below) |
| `results/` | Every table and figure; almost every file names, in its first line, the tool, the model and the script that made it (a few stdout files start with a title or a tool warning) |
| `docs/` | Session notes ("learnings"), the critic's report, the comparison of the three runs, decisions and the email exchange with the professor |
| `mistakes.md` | Log of every agent mistake: what happened, error type, who found it, how, and the fix |

### Scripts and results by stage

| Stage | Scripts | Results |
|---|---|---|
| Sampling, download, parsing, speeches | `src/01`–`08` | `results/01`–`03` |
| Hand labels, agreement, a and b | `src/09`–`15` | `results/03`–`07` |
| Marker candidates, review, freeze | `src/16`–`18` | `results/08`–`10` |
| Minimum detectable effect | `src/19` | `results/11` |
| **Run 1** (main analysis, step by step) | `src/20`–`28` (`*_check_*` = independent recomputes) | `results/12`–`19` |
| Recompute of the headline in R | `src/r_recompute.R` | `results/20` |
| Hand check of 15 speeches; mistake counts | `src/29`, `29b`, `29c` | `results/21`–`23` |
| **Run 2** (autonomous, from scratch) | `src/30`–`39` | `results/30`–`39` |
| **Run 3** (autonomous, another model) | `src/40_run3_analysis.py` | `results/40`–`49` |

## How the work was done

The professor approved using Claude Code instead of OpenCode and our own dataset (`docs/professor-reply.md`). The work ran on two levels, plus independent checks:

- **Advisor session** (Claude Code on the web, claude-opus-5-5): planned each step, wrote most prompts for the worker sessions, reviewed their plans and reports, kept `mistakes.md` and `docs/`, and merged a worker's branch only after Manuel's approval. It did not run the analysis; it ran only checks and summaries (`src/29`–`29e`: hand-check sample, mistake counts, ID and data checks).
- **Worker sessions** (Claude Code on the web, same model): one task each, started in plan mode; Manuel approved each plan before any code ran. They built the data, the codebook labels, the marker list and run 1.
- **Manuel** made every decision: question, theory, thresholds, all amendments to `plan.md` (pre-registered rules and thresholds are written by him), the hand labels, the review of the marker words, the hand check of 15 speeches, the R recompute, the prompts of run 2 and of the critic, and the review of every plan and report. For some reviews he also used a second chat as support.
- **Independent checks:** run 2 repeated the whole analysis autonomously, with code and analysis file rebuilt from scratch; run 3 repeated it with another model (Codex, GPT-6 family); Manuel recomputed the headline in R with fixest; a critic session (Codex) audited run 1 line by line, and Manuel decided which criticisms hold (`docs/critic-report.md`; all six accepted). All of them give the same headline (`docs/runs-comparison.md`).
- **Who found the mistakes** (164 logged): Manuel by hand 63 (at least 25 of them found by a second chat he used for reviews), fresh agent sessions 50, the agent itself 48, check scripts 3 (`results/23_mistakes_counts.md`). Because most sessions ran the same model, agents checking agents may share blind spots; run 3, the critic and the R recompute were added to reduce that risk.

The model and version of every session are in the "Models" table of `plan.md` and in the first line of every results file.

## Notes for the reader

- **Commit hashes** cited in `plan.md`, `mistakes.md` and `docs/` refer to the history of the working repository, which is not included in this copy at the professor's request.
- **Prompts** given to the sessions were kept in the working repository and are not included; `mistakes.md` and `docs/` refer to them.
- **Privacy:** deputies appear only as pseudonymous ids (`speaker_id`) or file-local indexes (`D001`…); no results file prints a name or the text of a speech after 29 Nov 2022 (`AGENTS.md` rules 8, 10). The raw reports in `data/raw/` are the public records and contain names.

## How to rebuild

Requires [uv](https://docs.astral.sh/uv/). On Windows, run `$env:PYTHONUTF8 = "1"` first.

```
uv sync
uv run python src/04_full_download.py --offline   # uses data/raw/ only; exits 1 because sitting 18-0474 is missing (refused by the server)
uv run python src/05_full_parse.py
uv run python src/07_full_build.py                 # data/derived/speeches.csv
```

Then run any script in `src/` in numeric order; each prints its row counts and writes its file in `results/`. The headline alone: `uv run python src/23_stage2_main_test.py`, or `Rscript --vanilla src/r_recompute.R`.
