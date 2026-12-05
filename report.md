# Did speeches in the Italian Chamber of Deputies shift towards LLM-typical vocabulary after ChatGPT?

Individual AI project, course 20595 (Business Analytics), Bocconi. Manuel Sambuco. December 2026.

## 1. Question and theory

After ChatGPT's public release (30 Nov 2022), did speeches in the Chamber of Deputies use more of the words whose use rose in the Chamber after 2022? We measure language, not AI use: the outcome is a proxy for AI-influenced language, and no speech or deputy is said to be written by AI (`plan.md`, Question). Whether these words are typical of LLM output is not tested: the list is the Chamber's own excess vocabulary (section 3). In my own reading, which was not tested either, its top words (perché, proprio, invece, davvero, cosa, ecco) look like markers of spoken register rather than of written LLM style. The original design (`docs/handoff-original.md`) used synthetic markers as the primary measure: words that a language model overuses when it rewrites the same speeches. That route was dropped for lack of time and because generating the synthetic speeches would have cost too much; it was kept as a possible second, exploratory measure (`plan.md`, Test, "Not done") and was not carried out. This weakens the link between the measure and the question: the list is more frequent in spontaneous than in prepared speeches in pre (17.2 against 16.1 per 1,000 tokens, `results/13_descriptive.md`), so if drafting with an LLM made prepared speeches more "written", the expected sign of the gap on this list is not clear.

Theory (`plan.md`, Theory): LLM availability → LLM-assisted drafting → marker words in speeches. Three rival explanations act on the same outcome: the new legislature (October 2022) changed who speaks and in which role; topics drifted (PNRR, wars, energy); political language drifts in general.

**Test that could prove the theory wrong.** A plain rise of the marker rate is close to guaranteed by construction, because the words are chosen for having risen. Drafting with an LLM should affect mainly speeches written in advance, while drift common to all speech affects prepared and spontaneous speeches alike. So the test is a difference-in-differences: among deputies who sat in both legislatures, did the marker rate rise more, in proportional terms, in prepared than in spontaneous speeches of the same deputies? Smallest effect that counts: 8% (`plan.md`, set by Manuel before the test half was read).

## 2. Data

- **Source:** the stenographic reports of the Chamber, 2019Q1–2026Q3. Stratified random sample of 10 sittings per quarter (seed 20595): 310 sittings drawn, 309 parsed (one report refused with HTTP 403) (`results/03_build_report.md`, `src/04`–`src/07`).
- **Unit:** one speech by one deputy in one sitting; presiding, government and secretary turns excluded; turns of the same deputy split by a short PRESIDENTE turn merged; speeches under 150 tokens dropped. Result: 12,436 speeches by 796 speakers (`results/03_build_report.md`).
- **Periods:** pre (1 Jan 2019 – 29 Nov 2022), ramp (30 Nov 2022 – 31 Dec 2024), late (1 Jan 2025 – 30 Sep 2026).
- **Split sample:** each deputy assigned at random to a derivation half (400 speakers, used to choose the words) or a test half (396 speakers, used for the test) (`results/03_build_report.md`).
- **Speech type:** a keyword rule on agenda and phase headings (`codebook.md`, version 1, frozen 2 Dec) labels each speech prepared, spontaneous, procedural or other. Checked against 150 speeches labelled blind by Manuel. Agreement of the rule with Manuel's labels, on the speeches the rule calls prepared or spontaneous (Manuel's other.unclear counts as disagreement): 0.646 (95% CI 0.518 to 0.774) on the first round of 100, flagged optimistic because the version-1 change was decided on these labels and the labelling criterion drifted during the round; 0.587 (0.442 to 0.732) on round 2 (50 labels, a different criterion: delivery) (`results/07_ab_report.md`, `src/15_codebook_v1_ab.py`). On the 80 labels used for the correction, a = share truly prepared among rule-prepared = 0.55, b = share truly prepared among rule-spontaneous = 0.16, a − b = 0.39 (bootstrap 95% CI 0.19 to 0.58); in version 1 the other-spontaneous part of b rests on one labelled speech (`results/07_ab.csv`, `src/15_codebook_v1_ab.py`).
- **Main sample (B):** test-half deputies with at least one pre speech in the XVIII legislature and at least one late speech, prepared and spontaneous speeches only: 1,687 speeches by 57 deputies (`results/12_analysis_test_half.md`, `src/21_stage0_data.py`). B is a proxy for "sat in both legislatures": deputies who sat but did not speak in the sampled sittings are left out. The literal definition first written in `plan.md` (A: any pre and late speech, 93 deputies) is reported as a sensitivity analysis only (amendment of 3 Dec, decided after the stage-0 test-half counts and before any estimate).
- **Support for the comparison:** the within-deputy contrast that identifies late × prepared most directly rests on the 18 of 57 deputies with both speech types in both pre and late (12 without codebook row 2.7); the other deputies add information through the other coefficients. In late, spontaneous speeches number 138, by 22 deputies (`results/14_main_test.md`, `results/13_descriptive.md`). Speeches and deputies by half-year (questions.md Q1): `results/12_analysis_test_half.md`.

**Q1: speeches and deputies by half-year, main sample B, test half** (all speech types; prepared and spontaneous shown as speeches / deputies; `results/12_analysis_test_half.md`, `src/21_stage0_data.py`):

| Half-year | Speeches | Deputies | Prepared | Spontaneous |
|---|---|---|---|---|
| 2019H1 | 142 | 38 | 53 / 26 | 71 / 23 |
| 2019H2 | 109 | 36 | 61 / 30 | 28 / 13 |
| 2020H1 | 131 | 37 | 51 / 32 | 59 / 22 |
| 2020H2 | 119 | 41 | 90 / 38 | 12 / 8 |
| 2021H1 | 135 | 36 | 55 / 27 | 55 / 14 |
| 2021H2 | 100 | 32 | 60 / 28 | 24 / 12 |
| 2022H1 (reference) | 108 | 36 | 70 / 32 | 27 / 15 |
| 2022H2 | 66 | 33 | 46 / 29 | 12 / 9 |
| 2023H1 | 213 | 52 | 117 / 49 | 48 / 23 |
| 2023H2 | 152 | 42 | 59 / 31 | 46 / 20 |
| 2024H1 | 104 | 40 | 47 / 30 | 20 / 16 |
| 2024H2 | 225 | 46 | 95 / 37 | 76 / 22 |
| 2025H1 | 153 | 38 | 63 / 30 | 61 / 16 |
| 2025H2 | 166 | 45 | 81 / 41 | 35 / 12 |
| 2026H1 | 182 | 43 | 81 / 38 | 27 / 10 |
| 2026H2 (Jul–Sep) | 92 | 37 | 42 / 25 | 15 / 11 |
| total | 2,197 | 57 | 1,071 | 616 |

## 3. Measure: the marker words

Derivation half only. For each word, the rate per token in 2025–26 minus its 2019–22 mean, averaged over prepared and spontaneous speeches; closed-class words, digits, proper nouns and words present in under 1% of late speeches excluded; a permutation test with Benjamini–Hochberg at 5% kept 201 of 3,827 tested words (`results/08_marker_candidates_v2.md`, `src/16_marker_candidates_v2.py`). Manuel reviewed them in rank order, blind to speech type, and dropped topic words, fixed policy and procedural phrases, second-person verb forms and idiolects by the rules of `plan.md` (Measure, step 4 and six amendments). The first 50 kept words form the frozen list (`plan.md`, Frozen marker list; `results/09_marker_freeze.md`, `src/17_marker_freeze.py`). Outcome: the count of these 50 words in a speech, with its token count as exposure.

The list is defined by its rise in the Chamber, not by any external reference to LLM output; no check was made that the words are typical of LLM text. questions.md Q2 asks which words rose "above their pre-period trend"; the final method (second amendment to step 2) compares the late rate with the pre-period mean, with no trend. Q2 is answered only in part: the step-4 rules removed topic words, but the remaining 50 are not classified as style or topic words, and some topic words remain (section 6).

## 4. Design

Speech-level Poisson regression with log(tokens) as offset, deputy fixed effects, majority/opposition as a control, standard errors clustered by deputy (`plan.md`, Test). The headline is exp(β) − 1 of late × prepared: how much more, in per cent, the marker rate rose from pre to late in prepared than in spontaneous speeches. Also: the descriptive rise; an event study by half-year (reference 2022H1) with two pre-trend checks; placebo launch dates (30 Nov 2019, 2020); a permutation of the prepared label within deputy; robustness (without codebook row 2.7, without the "to verify" mappings, majority vs opposition, sample A); the additive version for the comparison with a prediction written before the analysis; a correction for label error.

**Power, stated before any test-half estimate (after the stage-0 test-half counts that led to sample B):** the minimum detectable effect is 26.1% for sample B (80% power; `results/12b_main_sample_options.md`, `src/21b_main_sample_options.py`), about three times the 8% threshold. A null result was therefore declared in advance to be inconclusive for gaps between 8% and about 18%. The power check that `plan.md` asks for (spontaneous speeches per period in the derivation half) counted 161 late spontaneous speeches in the main sample (`results/03_power_check.csv`, `src/07_full_build.py`, before the main-sample amendment); the MDE was computed on top of it.

## 5. Results (run 1; same-specification models reproduced by runs 2 and 3, the headline also in R; the opposition estimate is not reproduced, because `plan.md` does not fix that design)

| Quantity | Estimate | 95% CI | File (script) |
|---|---|---|---|
| Descriptive rise, late vs pre | +22.3% | +13.4% to +32.0% | `results/13_descriptive.md` (`src/22`) |
| Descriptive rise, additive (per 1,000 tokens) | +2.82 | +1.29 to +4.34 | `results/13_descriptive.md` (`src/22`) |
| **Headline: late × prepared** | **+4.2%** | **−7.1% to +16.8%** | `results/14_main_test.md` (`src/23`) |
| ramp × prepared | −5.7% | −14.1% to +3.4% | `results/14_main_test.md` (`src/23`) |
| Without codebook row 2.7: late × prepared | −1.0% | −13.4% to +13.2% | `results/14_main_test.md` (`src/23`) |
| Without codebook row 2.7: ramp × prepared | −13.3% | −22.1% to −3.6% | `results/14_main_test.md` (`src/23`) |
| Sample A (sensitivity) | −0.1% | −9.2% to +9.9% | `results/14_main_test.md` (`src/23`) |
| Without "to verify" mappings | +6.2% | −5.2% to +19.1% | `results/17_robustness.md` (`src/26`) |
| Opposition deputies (run 1 design) | +7.2% | −5.2% to +21.3% | `results/17_robustness.md` (`src/26`) |
| Late minus projected pre trend | +24.5% | −12.8% to +77.7% | `results/15_event_study.md` (`src/24`) |
| Placebo 30 Nov 2019 / 2020 | −4.1% / −0.2% | −14.5% to +7.6% / −12.0% to +13.2% | `results/16_placebo_permutation.md` (`src/25`) |
| Permutation of prepared within deputy | p = 0.43 | — | `results/16_placebo_permutation.md` (`src/25`) |
| Additive late × prepared (per 1,000 tokens) | +0.158 | −2.44 to +2.75 | `results/18_additive_prediction.md` (`src/27`) |
| Corrected for label error (Poisson, v1) | +10.7% | −23.2% to +53.9% (bootstrap) | `results/19_misclass_correction.md` (`src/28`) |
| Corrected, without row 2.7 (Poisson, v1) | −2.0% | −29.1% to +29.6% (bootstrap) | `results/19_misclass_correction.md` (`src/28`) |
| Corrected (Poisson, v0.2 labels, as first pre-registered) | +11.5% | −26.0% to +60.5% (bootstrap) | `results/19_misclass_correction.md` (`src/28`) |

**Reading.**
1. The marker vocabulary rose: +22.3% in late, within deputy. This is expected by construction (the words were chosen for rising in the other half) and says nothing about why.
2. The headline is **inconclusive**. The interval contains both 0 and the 8% threshold, so the data neither show a larger rise in prepared speeches nor exclude one of the size that counts. On the observed (diluted) scale, gaps above about 17% are excluded; after the correction for label error the interval widens to −23% to +54%, so large true gaps are not excluded either.
3. Every informative robustness variant gives the same reading: its interval contains 0. The majority group (+126%, 95% CI +48.7% to +244.6%) rests on 2 deputies with both speech types in both periods and is labelled "not informative" by a rule set after seeing the per-group deputy counts and the earlier estimates, before the group estimates (fewer than 5 such deputies); it is not interpreted. Without row 2.7, ramp × prepared is −13.3% (−22.1% to −3.6%): in 2023–24 the marker rate rose less in prepared than in spontaneous speeches, the opposite of what the theory predicts for a period when ChatGPT was available. This coefficient is not a planned test; it is one of many coefficients, so it may be chance, and I am not sure why it appears.
4. Event study (`results/15_event_study.md`, `src/24`; the figure below is from run 2, `results/34_run2_event_study.png`, `src/34`: same specification, and its joint pre-trend test and projected contrast equal run 1's, `docs/runs-comparison.md`): no pre interval excludes 0 and the joint test does not reject flat pre-trends (p = 0.086 χ², 0.109 F), but the margin is small and 6 of 7 pre coefficients are positive, which suggests that the 2022H1 reference is a low half-year. The second check, late minus the projected linear pre trend, gives +24.5% (−12.8% to +77.7%): it contains both 0 and large gaps. Of the late half-years only 2025H1 has an interval excluding 0 (+27.9%, +4.7% to +56.1%). The parallel-trends assumption is neither rejected nor well supported.

   ![Event study: prepared × half-year interactions, reference 2022H1 (run 2)](results/34_run2_event_study.png)
5. Placebos at fake dates show no gap (both intervals contain 0). Their "post" windows include the XVIII–XIX transition of 2022, so they also test any change inside pre (`results/16_placebo_permutation.md`).
6. Prediction (`results/18_additive_prediction.md`): the additive estimate (+0.158 per 1,000 tokens) falls inside the predicted interval, but the prediction missed the pre-period marker rate (16.3 per 1,000 against about 6), the speech-level SD, the SE and the share of spontaneous speeches. Some rows compare different quantities or cohorts (`docs/critic-report.md`, findings 4–5).

**Reproduction.** The same headline, b = 0.0407 (+4.2%), comes out of run 1 (step by step, Claude), run 2 (autonomous, Claude, analysis code rewritten, data rebuilt with the same build scripts; it saw some run-1 numbers in commit messages, `mistakes1.md` row 1), run 3 (autonomous, Codex/GPT-6, code from scratch on run 1's analysis file; it read the power files beyond their power sections, `mistakes3.md`) and Manuel's recompute in R with fixest (`results/14_main_test.md`, `results/39_run2_summary.md`, `results/49_run3_summary.md`, `results/20_r_recompute.md`; comparison in `docs/runs-comparison.md`). The runs differ where `plan.md` leaves a choice open (the majority/opposition design: opposition +7.2%, +1.5%, +0.9%, all intervals containing 0) and in random draws (permutation p, bootstrap intervals).

## 6. Limits

- **Power:** the test has 80% power only for gaps above about 26%; a modest effect of drafting with LLMs could be present and not detected. Increasing the sample (more than 10 sittings per quarter) before the test half was read was possible, but was not done for lack of time.
- **Measure:** the marker words are the Chamber's own post-2022 excess vocabulary, not words shown to be typical of LLM output; the synthetic-marker measure of the original design was dropped for time and cost (§1), and the expected sign of the gap on this list is not clear. Some topic words remain in the list (e.g. autonomia, spesa, investimenti, edilizia).
- **Labels:** the speech-type rule is imperfect (a − b = 0.39, 95% CI 0.19 to 0.58), which dilutes the gap. The correction is indicative, not exact: it assumes that the shares of truly prepared speeches by rule label are stable over time, while the composition changes (row 2.7 among rule-spontaneous speeches: 38.5% pre, 20.3% late; `results/19_misclass_correction.md`).
- **Design:** the words are selected on common late growth, so the test half shares drift common to all deputies; deputy fixed effects and the side control do not separate topics, agenda or composition from drafting. The permutation test checks a stronger null (no link at all between speech type and outcome), not the interaction alone.
- **Data:** turns are not merged across a change of chair (1 of 15 hand-checked speeches starts mid-intervention), and the agenda rule mislabels some substantive speeches as procedural (1 of 15) (`results/22_hand_check_result.md`); the hand check covers 15 speeches only. Unknown side covers 106 of 1,687 model speeches. The record is an edited transcript, not raw audio.
- **Verification:** run 1 checked membership of the main sample only through counts (`docs/critic-report.md`, finding 1); it was checked afterwards row by row, independently of the run-1 code: 0 differences for B (`results/26_main_b_rowcheck.md`, `src/29f_main_b_rowcheck.py`) and for the flag of A (`results/25_rule_checks_17_19.md`). Both checks use the same build file as run 1, so an error in the build itself would not show.
- **Process:** all agent sessions but run 3 and the critic ran the same model; agreement between them shows that `plan.md` is reproducible, not that the design is right.
- **Agent mistakes:** `mistakes.md` holds 164 logged mistakes (11 copied from the run-2 and run-3 logs; 7 further rows only record approvals and are not counted; 69 made by an advisor session). Most common types: overstated claims (48), other (42), wrong method (27). Found by Manuel by hand (63, of which at least 25 by a second chat he used for reviews), by fresh agent sessions (50), by the agent itself (48), by check scripts (3) (`results/23_mistakes_counts.md`, `src/29c_mistakes_counts.py`). Mistakes that changed the analysis: the main test was first additive, which would have widened the gap mechanically (switched to Poisson); the event-study reference was a thin, partly post-launch half-year; marker selection first had no correction for multiple testing; `plan.md` defined the main sample twice (amendment B, AGENTS.md rule 23); verdicts were first read from point estimates (rule 25); run 2's blinding was broken by commit messages (rule 26).

## 7. Answer to the question

The marker words rose in the Chamber after 2022, as expected by construction, but this study does not show that they are typical of LLM output, and the design cannot tell whether drafting with LLMs played a part: the comparison that could separate it from a general drift of political language is inconclusive (+4.2%, 95% CI −7.1% to +16.8%) and underpowered for the effect size that counts.

## 8. Coverage of `plan.md` and `questions.md` (AGENTS.md rule 27)

| Item | Where |
|---|---|
| plan.md Test: descriptive number | §5, rows 1–2 |
| plan.md Test: main test | §5, headline row; Reading 2 |
| plan.md Test: event study | §5 Reading 4 |
| plan.md Test: pre-trend check (both parts) | §5 Reading 4; row "late minus projected pre trend" |
| plan.md Test: placebo dates and permutation | §5 rows and Reading 5; §6 Design |
| plan.md Test: robustness (majority vs opposition; without "to verify") | §5 rows and Reading 3 |
| plan.md Test: additive version and prediction | §5 rows and Reading 6 |
| plan.md Test: power check | §4 (counts in `results/03_power_check.csv`; MDE in `results/12b_main_sample_options.md`) |
| plan.md Verification 1: headline recomputed in R | §5 Reproduction (`results/20_r_recompute.md`) |
| plan.md Verification 2: hand check of parsed speeches | §6 Data (`results/22_hand_check_result.md`) |
| plan.md Verification 3: marker list reviewed word by word | §3 |
| plan.md Verification 4 and 6: hand labels, a and b, correction | §2 Speech type; §5 corrected rows; §6 Labels |
| plan.md Verification 5: fresh-session re-run compared | §5 Reproduction (`docs/runs-comparison.md`) |
| questions.md Q1: speeches and deputies by half-year | §2, pointer to `results/12_analysis_test_half.md` |
| questions.md Q2: which words rose; style vs topic | §3 (answered in part) |
| questions.md Q3: rise for the same deputies | §5 Reading 1 |
| questions.md Q4: larger rise in prepared speeches | §5 Reading 2 |
| questions.md Q5: placebo dates and shuffled label | §5 Reading 5 and permutation row |
