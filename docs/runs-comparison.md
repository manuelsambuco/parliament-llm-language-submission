# Runs 1, 2 and 3 compared (4 Dec 2026)

Written by the advisor session (Claude Code on the web, claude-opus-5-5). Every number is copied from the results file named in its row; nothing is recomputed here.

| | Run 1 | Run 2 | Run 3 |
|---|---|---|---|
| Mode | step by step, Manuel approved each stage | autonomous after an approved plan; Manuel answered a couple of its questions | autonomous after an approved plan; Manuel approved each command |
| Model | Claude Code on the web, claude-opus-5-5 | Claude Code on the web, claude-opus-5-5 (effort high) | Codex desktop, GPT-6 family (exact version unavailable) |
| Prompt | advisor session (prompts: run-1 prompt in chat; see results/12 header) | Manuel (prompts/2026-12-04_run2.md) | advisor session (prompts/2026-12-04_run3.md) |
| Data | rebuilt offline (src/04, 05, 07) + analysis file results/12 | rebuilt offline (src/04, 05, 07) + own analysis file | results/12_analysis_test_half.csv of run 1 (no names, no text) |
| Code | src/20-28 | src/30-39, from scratch | src/40_run3_analysis.py, from scratch |
| Blindness | n/a | saw some run-1 numbers in commit messages (mistakes1.md row 1) | no run-1/2 estimates; read the power files beyond their power sections (mistakes3.md row 1) |

## Estimates (main sample B unless stated; 95% CI)

| Quantity | Run 1 | Run 2 | Run 3 |
|---|---|---|---|
| Descriptive, late vs pre (Poisson) | +22.3% (13.4 to 32.0) results/13 | +22.3% (13.4 to 32.0) results/39 | +22.34% (13.37 to 32.03) results/49 |
| **Headline, late × prepared** | **+4.2% (−7.1 to +16.8)** results/14 | **+4.2% (−7.1 to +16.8)** results/39 | **+4.16% (−7.10 to +16.78)** results/49 |
| Without row 2.7 | −1.0% (−13.4 to +13.2) results/14 | −1.0% (−13.4 to +13.2) results/39 | −1.00% (−13.39 to +13.16) results/49 |
| Option A (sensitivity) | −0.1% (−9.2 to +9.9) results/14 | −0.1% (−9.2 to +9.9) results/39 | −0.08% (−9.16 to +9.89) results/49 |
| Pre-trend joint test, p (χ²) | 0.086 results/15 | 0.086 results/39 | 0.0862 results/49 |
| Late minus projected pre trend | +24.5% (−12.8 to +77.7) results/15 | +24.5% (−12.8 to +77.7) results/39 | log +0.2189 (−0.1372 to +0.5751) = +24.5% (−12.8 to +77.7) results/49 |
| Placebo 2019, post × prepared | −4.1% (−14.5 to +7.6) results/16 | −4.1% results/39 | −4.08% (−14.52 to +7.64) results/49 |
| Placebo 2020, post × prepared | −0.2% (−12.0 to +13.2) results/16 | −0.2% results/39 | −0.17% (−11.97 to +13.22) results/49 |
| Permutation p (draws) | 0.432 (2,000) results/16 | 0.427 (2,000) results/39 | 0.430 (4,999) results/49 |
| Majority group | +126.3%, labelled "not informative" (2 within-deputy deputies; rule set before estimates) results/17 | +148.6%, labelled "not usable" results/39 | +171.0% (+70.3 to +331.1), no caveat in the file results/49, results/40_run3_05 |
| Opposition group | +7.2% (−5.2 to +21.3) results/17 | +1.5% (−9.2 to +13.5) results/39 | +0.9% (−9.8 to +12.9) results/49 |
| Without "to verify" | +6.2% (−5.2 to +19.1) results/17 | +6.2% results/39 | +6.24% (−5.20 to +19.06) results/49 |
| Additive late × prepared (per 1,000 tokens) | +0.158 (−2.44 to +2.75) results/18 | +0.158 (90% CI −2.02 to +2.33) results/39 | +0.158 (−2.44 to +2.75) results/49 |
| Corrected, Poisson (v1) | +10.7% (−23.2 to +53.9) results/19 | +10.7% (−20.8 to +56.1) results/39 | +10.68% (−19.75 to +53.34) results/49 |

## Differences and why

1. **Headline and every model with the same specification agree to the printed digits** in all three runs, including run 3 (another model family, other code). The R recompute (results/20) also gives b = 0.04073516. Agreement shows that plan.md is specified tightly enough to be reproduced; it does not show that the design is right (runs 1 and 2 share model, data-building scripts and plan; run 3 shares the analysis file of run 1).
2. **Majority vs opposition differ** because plan.md does not fix the design: run 1 groups deputies by their side in late (Manuel's choice); runs 2 and 3 split by the side of each speech (switchers in both groups). Runs 1 and 2 flag the majority estimate as unusable; run 3 reports +171% with a CI excluding 0 and no caveat. The opposition estimates differ (+7.2%, +1.5%, +0.9%), all with CIs including 0.
3. **Permutation p and bootstrap CIs differ slightly**: different random draws (run 3 also uses 4,999 permutations).
4. **Run 2's additive 90% CI** is the 90% interval; runs 1 and 3 show the 95% one. Run 2 had seen the run-1 additive number in a commit message, so that match is not independent (mistakes1.md row 1).
5. **Extra analyses**: run 2 adds late against the mean of all pre (+7.7%, results/39) and an event-study figure (results/34_run2_event_study.png).
