# plan.md

Status: final (6 Dec 2026). All items marked **[MANUEL]** were decided by Manuel before the test half was analysed. The agent asks before changing anything here.

## Question

After ChatGPT's release (30 Nov 2022), did speeches in the Italian Chamber of Deputies shift towards LLM-typical vocabulary? By how much?

We observe language, not AI use. The result is a proxy for AI-influenced language.

## Theory

```
LLM availability ──> LLM-assisted drafting ──> marker words in speeches
                                                     ^   ^   ^
new legislature (Oct 2022) ──> who speaks, in which role ┘   │   │
topic drift (PNRR, wars, energy) ────────────────────────────┘   │
general drift in political language ─────────────────────────────┘
```

Only the last arrow of the first row is observed. The three lower rows are rival explanations the design must rule out.

## Result that would prove the theory wrong

Among deputies who sat in both the XVIII and XIX legislatures, in the test half: between pre and late, the marker rate rises no more in prepared speeches than in spontaneous speeches of the same deputies, in proportional terms (see Test).

Why this comparison and not the plain rise: the marker words are chosen because their use rose in late, in the derivation half. Any change common to all speeches (a new topic, a fashionable word, or LLM influence alike) carries over to the test half, so a plain rise there is close to guaranteed by construction. A drift common to all speech should affect prepared and spontaneous speeches alike; drafting with an LLM should affect mainly prepared speeches. Only the gap between the two can contradict the theory.

A null is a valid result. **[MANUEL, decided 3 Dec 2026, before the test half was read]** Smallest effect that counts: the proportional rise in prepared speeches must exceed that in spontaneous speeches by at least 8 % (exp(β) − 1 of the late × prepared coefficient ≥ 0.08). Reason: a substantive choice, not derived from the power calculation. The rule's labels are imperfect (a − b = 0.39 on the hand-labelled set, results/07_ab.csv), and speeches written in advance but delivered off the cuff can be labelled spontaneous, so the observed gap is smaller than the true one; a threshold slightly below 10% allows for this dilution without counting trivial gaps. 10% would be slightly conservative; 8% is defensible and not aggressive.

**Power, stated before the test half is read (Manuel, 3 Dec 2026).** The minimum detectable effect of the main test, estimated on the derivation half, is 23.4 % (80 % power, two-sided 5 %; SE of late × prepared = 0.0751, clustered by deputy; results/11_mde_derivation.md, src/19_mde_derivation.py), about three times the 8 % threshold, and probably larger on the test half because the derivation-half counts are inflated by the word selection. The test is therefore underpowered for the threshold: a null result will be read as inconclusive for gaps between about 8 % and 20 %, not as evidence against the theory. Only 12 of the 95 derivation-half deputies in the model have both speech types in both pre and late, so the clustered SE may be too small; the permutation of the prepared label within deputy (Test, Placebo) is the check that does not rely on it.

**Power update (Manuel, 3 Dec 2026), after the main-sample amendment in Data.** The MDE of 23.4 % above was computed on the literal main sample (option A, now the sensitivity analysis). On the amended main sample (option B) the derivation-half MDE is 26.1 % (SE of late × prepared = 0.0827; results/12b_main_sample_options.md, src/21b_main_sample_options.py); the 18 test-half deputies with both types in both pre and late are unchanged. The range "between about 8 % and 20 %" above had no stated computation and is replaced as follows: if the test-half estimate were zero, the upper end of its 95 % CI would be about exp(1.96 × SE) − 1 = 17.6 % for B (15.9 % for A), using the derivation-half SE as a proxy. A null result on B is therefore inconclusive for gaps between 8 % and about 18 %; the actual range is read from the test-half CI, not from this proxy.

## Key dates

| Date | Event |
|---|---|
| 23 Mar 2018 – 12 Oct 2022 | XVIII legislature |
| 13 Oct 2022 | XIX legislature begins |
| 30 Nov 2022 | ChatGPT public release |
| 30 Sep 2026 | End of the study window (last complete quarter) |

Periods: **pre** = 1 Jan 2019 to 29 Nov 2022. **ramp** = 30 Nov 2022 to 31 Dec 2024. **late** = 1 Jan 2025 to 30 Sep 2026.

## Data

- Source: per-sitting stenographic reports of the Chamber of Deputies, same source and same parser for both legislatures. Format (HTML or XML) decided in Phase 1.
- Sample: stratified random sample of sittings, strata = calendar quarter, 10 sittings per quarter, seed 20595.
- If a quarter has fewer than 10 sittings, take all of them. Report the number of sittings available and sampled per quarter.
- Unit: one speech by one deputy in one sitting.
  - Excluded: presiding, government and secretary turns. Relatori are kept as deputies.
  - Stage directions are removed from the text before counting tokens.
  - Consecutive turns of the same deputy, split only by a PRESIDENTE turn under 30 tokens within the same agenda item, are merged into one speech.
  - After merging, speeches under 150 tokens are dropped.
- Period is assigned by the date of the sitting, not by quarter. The quarter Oct–Dec 2022 holds both pre and ramp sittings, and its first weeks are mostly procedural (start of the XIX legislature), so it will contribute few speeches.
- Main sample: deputies with at least one speech in pre and at least one in late.
  - *Amendment, 3 Dec 2026 (Manuel; the line above is unchanged).* Reason: the line above conflicts with the falsifier ("deputies who sat in both the XVIII and XIX legislatures"); read literally, it let in 36 test-half deputies whose only pre speeches are from the first weeks of the XIX legislature (13 Oct – 29 Nov 2022). Decided on 3 Dec 2026, after seeing the test-half counts of run 1, stage 0 (deputies and speeches by period and type for each option: results/12b_main_sample_options.md, src/21b_main_sample_options.py), and before any model estimate or marker rate on the test half (during the review of stage 0, one row of the analysis file, a pre-period speech, was displayed); the analysis file with marker counts (results/12_analysis_test_half.csv) was already committed. Main sample from now on (option B): deputies with at least one pre speech (any type, >= 150 tokens) in the XVIII legislature (before 13 Oct 2022) and at least one speech (any type) in late. B is a proxy: "sat in the XVIII" becomes "has at least one XVIII pre speech of at least 150 tokens in the sampled sittings"; deputies who sat but did not speak in those sittings are left out. Limit: pre in B is not XVIII only: deputies who spoke in both legislatures keep in pre their speeches of 13 Oct – 29 Nov 2022 (test half: 27 speeches, of which 24 prepared, 0 spontaneous, 3 other types; results/12b, option B minus option C), all from the start of the new legislature. Sensitivity: the main test (late × prepared) is also reported on the literal definition in the line above (option A). A is a sensitivity analysis only: the result on B is the result that counts, also if A gives a different result. Option C (B with pre restricted to the XVIII) is not run.
- Majority or opposition (`side`) is assigned by the government in office on the sitting date:

| Government | In office (dates checked by Manuel, 17 Nov 2026) | Majority groups |
|---|---|---|
| Conte I | until 4 Sep 2019 | M5S, Lega |
| Conte II | 5 Sep 2019 – 12 Feb 2021 | M5S, PD, LeU, IV |
| Draghi | 13 Feb 2021 – 21 Oct 2022 | all groups except FdI and the opposition components of Misto |
| none | 13 Oct – 21 Oct 2022 (XIX, before the new government) | side left empty |
| Meloni | from 22 Oct 2022 | FdI, Lega, FI, Noi Moderati |

  The agent builds `data/side_table.csv` (group label × government → side) from this table; Manuel checks every row. Components of the Misto group whose side cannot be established are left empty and dropped only from the side robustness check.
- The transcript is an edited record by the stenographic office, not raw audio.

## Measure

Outcome: the number of marker words in a speech, modelled with the speech's token count as exposure. Tables also show it as markers per 1,000 tokens for reading.

Marker list, built by excess vocabulary with a split sample:

1. Assign each deputy at random to the derivation half or the test half (seed 20595).
2. In the derivation half only: for each word, the share of speeches containing it, per year. Fit a linear trend on pre. Project to late. Excess = observed minus projected.
   - *Amendment, 2 Dec 2026 (Manuel's decision; the text above is unchanged).* The excess is computed separately in the prepared and in the spontaneous speeches of the derivation half (codebook v1 labels), then averaged with equal weights: excess = (excess in prepared + excess in spontaneous) / 2. Procedural and other.unclear speeches are excluded. Method, approved by Manuel on 2 Dec 2026: tokens = regex `\w+` (as `n_tokens`) on the NFC text with stage directions removed, lower-cased; word types containing a digit are not scored. Speeches: derivation half, all deputies (not only the main sample), periods pre and late; ramp not used. Yearly share in type t = speeches of type t in that calendar year that contain the word at least once / all speeches of type t in that year. Trend: unweighted OLS of the yearly share on the calendar year, 2019–2022 (2022 = 1 Jan–29 Nov). Projection to 2025 and 2026, clipped to [0, 1]. Excess in type t = mean over 2025 and 2026 of observed minus projected share (equal weight per year; 2026 = Jan–Sep). Words are ranked by the averaged excess, descending, ties alphabetical. Script: `src/16_marker_candidates.py`.
   - *Second amendment, 2 Dec 2026 (Manuel; the text above and the first amendment are unchanged; supersedes the first amendment where they differ).* Reason: the first amendment's method did not separate the candidates from noise below the top ranks: with the years shuffled within type, the 150th excess was reached or beaten in 88 of 500 draws (`results/08_marker_candidates_checks.txt`); and its list was driven by speech length, closed-class words and the switch of majority and opposition. Decided after seeing that list, on the derivation half only; the test half was not touched. Method: the yearly measure is a rate, not a presence share: in type t and year y, occurrences of the word / tokens (`\w+`, all tokens) of the speeches of type t in year y. Baseline: the mean of the four yearly rates 2019–2022, with no trend. Late rate: the mean of the 2025 and 2026 yearly rates. excess_t = late rate − baseline; excess_avg = (excess in prepared + excess in spontaneous) / 2. Closed-class words are excluded before ranking, with this fixed list (also in `src/16_marker_candidates_v2.py`): articles: il, lo, la, i, gli, le, l, un, uno, una; simple prepositions: di, d, a, ad, da, in, con, su, per, tra, fra; articulated prepositions: del, dello, della, dei, degli, delle, dell, al, allo, alla, ai, agli, alle, all, dal, dallo, dalla, dai, dagli, dalle, dall, nel, nello, nella, nei, negli, nelle, nell, sul, sullo, sulla, sui, sugli, sulle, sull, col, coi; personal pronouns: io, tu, egli, ella, esso, essa, lui, lei, noi, voi, essi, esse, loro, me, te, sé; clitic pronouns: mi, ti, si, ci, vi, lo, la, li, le, gli, ne, and the elided m, t, s, c; possessive pronouns: mio, mia, miei, mie, tuo, tua, tuoi, tue, suo, sua, suoi, sue, nostro, nostra, nostri, nostre, vostro, vostra, vostri, vostre, loro; forms of essere: essere, essendo, stato, stata, stati, state, sono, sei, è, siamo, siete, ero, eri, era, eravamo, eravate, erano, fui, fosti, fu, fummo, foste, furono, sarò, sarai, sarà, saremo, sarete, saranno, sarei, saresti, sarebbe, saremmo, sareste, sarebbero, sia, siate, siano, fossi, fosse, fossimo, fossero; forms of avere: avere, avendo, avuto, avuta, avuti, avute, ho, hai, ha, abbiamo, avete, hanno, avevo, avevi, aveva, avevamo, avevate, avevano, ebbi, avesti, ebbe, avemmo, aveste, ebbero, avrò, avrai, avrà, avremo, avrete, avranno, avrei, avresti, avrebbe, avremmo, avreste, avrebbero, abbia, abbiate, abbiano, avessi, avesse, avessimo, avessero; basic conjunctions: e, ed, o, od, ma, che, se. Homographs (stato, state, era, fosse, sia, la, le, …) are excluded in every use, because a token cannot be disambiguated (Manuel). Discourse connectives (inoltre, pertanto, quindi, infatti, …) are not excluded. Unchanged from the first amendment: tokenisation, digit rule, speeches, equal weights.
3. Keep the 50 words with the largest excess among words present in at least 1% of late speeches.
   - *Amendment, 2 Dec 2026 (Manuel; the text above is unchanged).* "Present in at least 1% of late speeches" = the mean of the late share in prepared and the late share in spontaneous speeches of the derivation half is at least 1% (equal weights). Final-list rule: the review file holds the 150 highest-ranked words left after the proper-noun rule of step 4; the final list is the first 50 words, in rank order, that Manuel marks keep = yes. Masked rows count as not kept. If fewer than 50 of the 150 are kept, the list is shorter and this is reported; it is not extended beyond rank 150. This replaces "keep the 50 words with the largest excess" followed by the removals of step 4.
   - *Second amendment, 2 Dec 2026 (Manuel; the text above and the first amendment are unchanged).* Selection: a per-word permutation test. The year labels of the speeches are shuffled within type, 100,000 times (seed 20595); for each word, one-sided p = (1 + number of shuffles with excess_avg ≥ the observed one) / (1 + 100,000). Benjamini–Hochberg at q = 0.05 over all words tested (the words left after the closed-class, digit and proper-noun rules and the presence filter, which is unchanged). Manuel first set p < 0.01 per word with 1,000 shuffles; changed to Benjamini–Hochberg with 100,000 shuffles because about 1% of some 3,900 tested words, about 39, would pass by chance against a target of 50. Words that pass are ranked by excess_avg; the review file holds up to 150 of them, masked rows included. The final-list rule of the first amendment is unchanged. If fewer than 50 are kept, the list is shorter: this is reported and the threshold is not lowered.
   - *Third amendment, 2 Dec 2026 (Manuel; the text above and the earlier amendments are unchanged).* The review file holds every word that passes Benjamini–Hochberg, with no cap at 150 rows. The final-list rule is otherwise unchanged: the first 50 words in rank order marked keep = yes; masked rows and rows excluded by rule (step 4) count as not kept; if fewer than 50 are kept, the list is shorter, this is reported and the threshold is not lowered. Decided before Manuel reviewed the list: he had seen only the counts and the 8 words named in the agent's report, not the file; proposed by the advisor session, which had seen only the same report.
4. Drop topic words by this rule: drop proper nouns, numbers, and nouns naming a policy, institution, place, person or event. Keep adjectives, adverbs, verbs and connectives, except words that mostly occur inside a fixed policy phrase (e.g. 'artificiale' in 'intelligenza artificiale', 'differenziata' in 'autonomia differenziata'): drop those too. For the review, the script lists each candidate word with its three most frequent neighbouring words. Manuel reviews the list by hand; each removal is logged with its reason.
   - *Amendment, 2 Dec 2026 (Manuel; the text above is unchanged).* Proper nouns, before ranking: a word is removed if at least 90% of its mid-sentence occurrences in the scored speeches start with an upper-case letter (mid-sentence = not the first token of the text, and no `.`, `!`, `?`, `…` or line break since the previous token). Names: a remaining word equal (accents stripped, case ignored) to a token of any speaker's name in the lookup (tokens of at least 2 characters; Italian function words such as DI, DE, DEL, DELLA excluded) stays visible if at most 10% of its mid-sentence occurrences are capitalised; otherwise its row is written `[masked: name]`, keeps its rank and counts as not kept. Neighbours: the three most frequent tokens immediately before or after the word in late derivation-half prepared and spontaneous speeches, both sides pooled, shown twice: with all tokens and without a fixed list of function words; a neighbour that is a proper noun (90% rule) or a masked name is written as such. Every row marked keep = no gives a reason that cites a criterion of this step.
   - *Second amendment, 2 Dec 2026 (Manuel; the text above and the first amendment are unchanged).* The proper-noun, name and neighbour rules of the first amendment are unchanged. Blinding: the review file (`labels/marker_review.csv`) shows nothing that separates prepared from spontaneous speeches: only rank, word, excess_avg, the mean late presence share, the number of distinct speakers using the word in late (both types), the share of the word's late occurrences from its most frequent speaker, the neighbours, keep and reason. The per-type values stay in `data/derived/` (gitignored, never printed) and go to `results/` only after the list is FROZEN. Reason: with the refill rule Manuel chooses the final words; seeing which words rose more in prepared speeches could bias the main test.
   - *Third amendment, 2 Dec 2026 (Manuel; the text above and the earlier amendments are unchanged).* Second-person verb forms are excluded by rule, because they address the government and track the switch of majority and opposition, a rival explanation (Theory), not LLM style. Definition: a candidate is flagged if it ends in -ate, -ete, -ite, -aste, -este or -iste, or is a second-person pronoun or possessive; the agent checks each flagged word by hand (`labels/second_person_marks_v2.csv`, yes / no), and the words marked yes are excluded. Their rows keep their rank and are marked in the review file with keep = no and the reason "excluded by rule: second-person verb form (step 4; addresses the government, tracks the majority/opposition switch)", so Manuel does not judge them. Decided before Manuel reviewed the list, with the same information as the amendment to step 3; the -aste / -este / -iste endings (conditional and past historic) added by Manuel on the agent's question.
   - *Fourth amendment, 3 Dec 2026 (Manuel; the text above and the earlier amendments are unchanged). Decided before opening labels/marker_review.csv.* Idiolect: a candidate is excluded if a single speaker accounts for at least 50% of its late occurrences (top_speaker_share_pct >= 50) or if fewer than 4 distinct speakers use it in late (speakers_late_total < 4), because a word driven by one or very few deputies is a personal habit, not a shared style. Reason in the review file: "excluded: idiolect (step 4, fourth amendment)".
   - *Fifth amendment, 3 Dec 2026 (Manuel; the text above and the earlier amendments are unchanged).* Clarifications of the step-4 criteria, decided after reviewing ranks 1-67 of labels/marker_review.csv, a file that shows no value separating prepared from spontaneous speeches. They are applied to every reviewed row and to the rows reviewed after them. R1: "mostly occur inside a fixed phrase" means more than 50% of the word's occurrences, read from its neighbour shares. R2: fixed phrases of parliamentary procedure (e.g. "articolo aggiuntivo", "disegno di legge") count like fixed policy phrases. R3: names of parties and political camps (e.g. destra, sinistra) count as institutions. R4: titles of an office (e.g. sottosegretaria, ministro) count as persons; generic nouns used to address those present (e.g. colleghi, colleghe) are not excluded by this rule. R5: currencies and number words (e.g. euro, milioni, miliardi) count as numbers. R6: a noun naming a public problem tied to a specific policy area (e.g. sovraffollamento) counts as a policy noun.
   - *Sixth amendment, 3 Dec 2026 (Manuel; the text above and the earlier amendments are unchanged).* Courtesy and address formulas of the sitting ("grazie Presidente", "colleghe e colleghi") count as fixed procedural phrases under R2, when they hold more than 50% of the word's occurrences (R1). R4 only says such nouns are not excluded as persons; it does not exempt them from R2. Decided after reviewing ranks 1-76 of labels/marker_review.csv, a file that shows no value separating prepared from spontaneous speeches; applied to every reviewed row (grazie, rank 8; colleghe, rank 69). grazie was flagged by a worker session, not by Manuel.
5. Write the list below and mark it FROZEN. Only then may any script touch the test half.

Limit: the two halves share the same calendar, so the split protects against picking noise but not against drift common to all deputies. The rise of the marker rate in the test half is therefore descriptive. The test of the theory is the prepared-versus-spontaneous comparison (see Test). The topic-word rule reduces, but does not remove, topic drift.

### Frozen marker list

FROZEN

Frozen on 3 Dec 2026. Review file: labels/marker_review.csv at commit 9284a31. Rank and word checked row by row against commit 445b79a (the file generated by src/16_marker_candidates_v2.py, before any hand edit). List made by src/17_marker_freeze.py --expected-rank 76 (results/09_marker_freeze.md): the first 50 words in rank order with keep = yes (step 3, first and third amendments).

| # | rank | word |
|---|---|---|
| 1 | 1 | perché |
| 2 | 2 | proprio |
| 3 | 5 | invece |
| 4 | 7 | risorse |
| 5 | 10 | davvero |
| 6 | 11 | cosa |
| 7 | 13 | spazio |
| 8 | 14 | ecco |
| 9 | 15 | autonomia |
| 10 | 16 | quelle |
| 11 | 18 | investimenti |
| 12 | 19 | realtà |
| 13 | 20 | misura |
| 14 | 21 | percorso |
| 15 | 22 | semplice |
| 16 | 26 | pubblico |
| 17 | 28 | terapeutico |
| 18 | 29 | significa |
| 19 | 30 | potere |
| 20 | 31 | soggetti |
| 21 | 34 | genere |
| 22 | 35 | pubblicità |
| 23 | 36 | ambito |
| 24 | 37 | educazione |
| 25 | 38 | internazionale |
| 26 | 40 | contesto |
| 27 | 42 | fiscale |
| 28 | 44 | gioco |
| 29 | 45 | spesa |
| 30 | 46 | medio |
| 31 | 49 | strutturale |
| 32 | 50 | azione |
| 33 | 52 | reale |
| 34 | 54 | numeri |
| 35 | 57 | togliere |
| 36 | 58 | conti |
| 37 | 59 | rafforzare |
| 38 | 60 | industriale |
| 39 | 62 | edilizia |
| 40 | 64 | innovazione |
| 41 | 65 | rischia |
| 42 | 66 | continua |
| 43 | 68 | coerente |
| 44 | 70 | programmi |
| 45 | 71 | correlazione |
| 46 | 72 | notizia |
| 47 | 73 | contesti |
| 48 | 74 | poteri |
| 49 | 75 | andava |
| 50 | 76 | competitività |

FROZEN

## Test

All models: speech-level Poisson regression of the marker count with log(n_tokens) as offset, so coefficients are proportional changes in the marker rate (exp(b) − 1 is the % change). Deputy fixed effects, `side` (majority or opposition) as a control, standard errors clustered by deputy. Test half, main sample. Procedural and other.unclear speeches are excluded; `side` is coded majority, opposition or unknown; speeches with unknown `side` stay in these models and are dropped, and counted, only in the majority-versus-opposition robustness check.

Why Poisson and not the rate per 1,000 tokens: if every word rose by the same percentage, an additive rate would show a larger rise in whichever speech type starts higher, with no LLM involved. A proportional model removes that artefact. `side` is a control because some groups switched between majority and opposition in October 2022.

- Descriptive number: the rise of the marker rate in late, from a regression of the marker rate on a ramp dummy and a late dummy, pre as reference. It says how much marker vocabulary rose, not why.
- Main test (the headline): difference-in-differences. Marker rate on late, ramp, prepared, and the interactions late × prepared and ramp × prepared. The coefficient of late × prepared is the headline: how much more the rate rose in prepared than in spontaneous speeches.
- Event study: the same model with one dummy per half-year and its interaction with prepared. Reference: 2022H1, the last full pre half-year (the chambers were dissolved on 21 Jul 2022, so 2022H2 is thin). The 2022H2 bin holds only pre sittings (1 Jul – 29 Nov 2022); ramp sittings of 30 Nov – 31 Dec 2022 join the 2023H1 bin.
- Pre-trend check: the pre-period interaction coefficients of the event study should be close to zero. Also fit a linear trend in the prepared-minus-spontaneous gap (on the log scale) over the pre half-years and compare the late estimate with its projection.
- Placebo: the main test repeated with fake launch dates inside pre (30 Nov 2019, 30 Nov 2020), using only pre data; and a permutation test that shuffles the prepared label within deputy.
- Robustness: majority versus opposition (using `side`); the main test without the "to verify" mappings of `codebook.md`.
- Comparison with the prediction: `results/prediction.md` was written before the switch to Poisson, in markers per 1,000 tokens. The descriptive rise and the main test are therefore also reported with the additive linear model, only to compare them with the prediction.

Power check, before the test half is read: count the spontaneous speeches of at least 150 tokens per period in the derivation half. If spontaneous speeches in late are too few to estimate the gap, say so and report the descriptive number only, with the reason.

Not done: heterogeneity by age, gender or seniority; synthetic-speech markers (only if time is left, and then labelled exploratory).

## Models

Record here the exact model name and version of every session that produces an output, and of any model called from a script.

| Date | Task | Tool | Model and version |
|---|---|---|---|
| 2026-11-16 | Setup check, no data read | Claude Code (local, Windows) | Opus 5.5: /status on 2026-11-17 showed 'Default (Opus 5.5 · Best for everyday, complex tasks)'; exact model ID not shown |
| 2026-11-17 | Phase 1 feasibility | Claude Code on the web | claude-opus-5-5 (model ID from the session record, configured and last served; no separate version number shown) |
| 2026-11-17 | Design review and revision of plan.md (advisor session, separate from the Phase 1 session) | Claude Code on the web | claude-opus-5-5 (configured and last served, per the session record) |
| 2026-11-17 | Prediction before analysis (results/prediction.md), fresh session | Claude Code on the web | claude-opus-5-5 (configured and last served, per the session record; effort high) |
| 2026-11-17 | Phase 3: build the full sample (frame, draw, download, parse, speeches, checks) | Claude Code on the web (CLI 2.1.326) | claude-opus-5-5 (configured and last served, per get_session; effort high) |
| 2026-11-18 | Codebook v0.2 Step 2 (keyword rules, row 2.0 added) and rebuild of the speeches, no downloads | Claude Code on the web (CLI 2.1.327) | claude-opus-5-5 (configured and last served, per get_session; effort high) |
| 2026-11-18 | Stratified blind hand-labelling file of 50 speeches (offline rebuild 04, 05, 07; new src/09) | Claude Code on the web (CLI 2.1.327) | claude-opus-5-5 (configured and last served, per get_session; effort high) |
| 2026-11-19 | Hand labels part 2: 50 more stratified blind speeches, 100 in total (offline rebuild 04, 05, 07; src/09 extended) | Claude Code on the web (CLI 2.1.328) | claude-opus-5-5 (configured and last served, per get_session; effort high) |
| 2026-11-30 | Hand-label agreement (new src/10), decision rule for rows 2.6 / 2.7, codebook v1 draft (not frozen, point 4 pending), offline rebuild 04, 05, 07, 08 | Claude Code on the web (CLI 2.1.332) | claude-opus-5-5 (configured and last served, per get_session; effort high) |
| 2026-12-01 | Review file of the 43 hand-label disagreements (new src/11) and labelling drift by order (new src/12); offline rebuild 04, 05, 07; no label, rule or threshold changed | Claude Code on the web (CLI 2.1.333) | claude-opus-5-5 (configured and last served, per get_session; effort high) |
| 2026-12-01 | Hand-label round 2: pre-registration in plan.md item 6 and codebook.md (commit 7125774, before the draw), blind file of 50 speeches (new src/13); offline rebuild 04, 05, 07; no label, rule or threshold changed | Claude Code on the web (CLI 2.1.333) | claude-opus-5-5 (configured and last served, per get_session; effort high) |
| 2026-12-02 | Codebook frozen as version 1 (Step 1 later speeches -> other.unclear; point 6 waived by Manuel), offline rebuild 04, 05, 07, 08; new src/14 (label changes v0.2 -> v1); src/09 pinned to v0.2 strata; 09, 10, 11, 12, 13 re-checked; no hand label changed; agreement and a, b left to a separate session | Claude Code on the web (CLI 2.1.334) | claude-opus-5-5 (configured and last served, per get_session; effort high) |
| 2026-12-02 | Marker candidates for Manuel's review, derivation half only, NOT frozen: amendments to Measure steps 2–4; new src/16 and its checks; labels/marker_review.csv; offline rebuild 04, 05, 07. Same session: second amendments (method version 2, Manuel), new src/16 v2 and its checks, labels/marker_review.csv regenerated; third amendments (all 201 BH candidates in the file, second-person forms excluded by rule), file regenerated | Claude Code on the web (CLI 2.1.334) | claude-opus-5-5 (configured and last served, per get_session; effort high) |
| 2026-12-02 | Codebook v1 session 2: agreement of v1 on its domain (first round, flagged optimistic; round 2 separately) and a, b, a − b with v1 and v0.2 labels, with and without row 2.7 (new src/15); amendment in Verification item 6; offline rebuild 04, 05, 07; no label, rule or threshold changed | Claude Code on the web (CLI 2.1.334) | claude-opus-5-5 (configured and last served, per get_session; effort high) |
| 2026-12-03 | Marker list frozen (Measure step 5): new src/17 (checks against 445b79a and 9284a31, final list), results/09; after the FROZEN commit, offline rebuild 04, 05, 07 and src/16 v2 re-run for the per-type values (new src/18, results/10); no label, rule or threshold changed; test half not touched | Claude Code on the web (CLI 2.1.335) | claude-opus-5-5 (configured and last served, per get_session; effort medium) |
| 2026-12-03 | MDE of the main test on the derivation half (session B): offline rebuild 04, 05, 07; new src/19_mde_derivation.py, results/11_mde_derivation.md (SE of late × prepared and MDE only; estimate never printed); test half not used | Claude Code on the web (CLI 2.1.335) | claude-opus-5-5 (configured and last served, per get_session; effort medium) |
| 2026-12-03 | Run 1 of the main analysis, test half, main sample, stages 0–7 (one commit and report per stage): offline rebuild 04, 05, 07; new src/20 (shared code) and src/21–28; results/12–19 | Claude Code on the web (CLI 2.1.336) | claude-opus-5-5 (configured and last served, per get_session; effort high) |
| 2026-12-04 | Run 2 of the main analysis, blind to run 1 (except run-1 numbers seen in git commit messages, mistakes1.md row 1): offline rebuild 04, 05, 07; new src/30–39; results/30–39 (run2); mistakes1.md | Claude Code on the web (CLI 2.1.337) | claude-opus-5-5 (configured and last served, per get_session; effort high) |
| 2026-12-04 | Run 3: blind repetition of the main analysis with another model (src/40_run3_analysis.py, results/40_run3_*, results/49_run3_summary.md, mistakes3.md); Models row added by the advisor session | Codex desktop on Manuel's PC | Codex, GPT-6 family (exact model ID and version unavailable in the session) |
| 2026-12-05 | Critic session: independent review of run 1 (docs/critic-report.md, branch critic-run1); Models row added by the advisor session | Codex desktop on Manuel's PC | Codex, GPT-6 family (exact model ID, variant and version unavailable in the session) |
| 2026-11-16 to 2026-12-03 | Advisor session 1: plans, prompts, reviews, records (no analysis run) | Claude Code on the web | claude-opus-5-5 |
| 2026-12-03 | Worker session finishing the marker review (labels/marker_review.csv rows 69 and 76, sixth amendment to step 4 written by Manuel) | Claude Code on the web | claude-opus-5-5 |
| 2026-12-03 | Worker session recording the decision on the smallest effect that counts (docs/minimum-effect-decision.md) | Claude Code on the web | claude-opus-5-5 |
| 2026-12-03 to 2026-12-05 | Advisor session 2: plans, prompts, reviews, records; hand-check sample and summaries, mistake counts and data checks (src/29, 29b, 29c, 29d, 29e; results/21-26); drafts of the write-up | Claude Code on the web | claude-opus-5-5 |
| 2026-12-04 | Review of Manuel's R recompute script (src/r_recompute.R, written by Manuel); results/20 written by this chat | Codex desktop on Manuel's PC | Codex, GPT-6 family (exact version unavailable) |
| 2026-12-02 to 2026-12-05 | Second chat used by Manuel to review plans, the draft report, data/README.md, the error analysis and the submission | Claude Code on the web | claude-opus-5-5 (as reported by those sessions) |

## Verification Manuel does without the agent

1. Recompute the headline number in R from `data/derived/`.
2. Hand-check a random sample of parsed speeches against the original pages.
3. Review the marker list word by word.
4. Label 100 pre-period speeches of the derivation half by type, blind, before seeing the rule's labels (changed on 2026-11-18 from 150 by simple random draw, which is kept in `labels/hand_labels_input.csv` and superseded; raised from 50 to 100 on 2026-11-19 at the professor's request). Stratified by the codebook row that labelled each speech: row 2.6: 24; row 2.7: 24; other spontaneous: 26; prepared: 26 (seed 20595), in two disjoint parts of 50: `labels/hand_labels_50.csv` and `labels/hand_labels_50_part2.csv`, the second drawn after the first. Agreement is reweighted to the stratum sizes. Decision rule for rows 2.6 and 2.7: as set by Manuel in codebook.md, Before freezing version 1, point 3 (commit 695bf27).
5. Compare the fresh-session re-run with the first run and explain each difference.
6. Hand-label round 2: 50 more pre-period speeches of the derivation half, labelled blind under one fixed criterion. Pre-registered by Manuel on 1 Dec 2026, written here and in `codebook.md` ("Hand-label round 2") before the file was drawn. It changes no existing label, threshold or rule; the decision on codebook rows 2.6 and 2.7 (codebook point 3) is not revisited.
   - Criterion: "delivery" (`docs/hand-labelling-notes.md`, section 3b). `prepared` = evidently read from a text written in advance. A speech with planned content delivered off the cuff is `spontaneous` if it reacts to something just said, otherwise `other.unclear`.
   - Purpose: estimate a = share of truly prepared speeches among those the rule calls prepared, and b = the same share among those the rule calls spontaneous. Manuel's `other.unclear` (and `procedural`, if used) counts as not prepared.
   - Sample: deputy speeches, derivation half, pre period, at least 150 tokens, excluding the 100 already labelled. 25 that the rule calls prepared; 25 that it calls spontaneous, split across row 2.6, row 2.7 and other spontaneous in proportion to the pool sizes left after the 100 (514 / 354 / 88), by largest remainder: row 2.6: 14, row 2.7: 9, other spontaneous: 2. Seed 20595, continuing the random stream after part 2, so the earlier files do not change. File `labels/hand_labels_round2.csv`, same format and blinding as before.
   - Data for a and b: the 50 new labels plus speeches 71–100 of the first round (rows 21–50 of `labels/hand_labels_50_part2.csv`), with design weights N_h / n_h by stratum: N_h = the full pool sizes of `results/03_hand_label_strata.csv` (row 2.6: 538, row 2.7: 378, other spontaneous: 114, prepared: 1674), n_h = the speeches of that stratum in the set used. a uses the prepared stratum; b is the N_h-weighted mean over the three spontaneous strata. a and b are also reported from the 50 new labels alone. The first 70 hand labels are not used for a and b.
   - Use: a secondary analysis, reported next to the main test, never instead of it. Corrected estimate = observed late × prepared estimate ÷ (a − b), applied (i) to the late × prepared coefficient of the additive linear model (planned in Test for the comparison with the prediction), where the correction is exact, and (ii) to the Poisson estimate as an approximation, dividing the proportional change exp(β) − 1 by (a − b); both are reported. 95% bootstrap interval: 2,000 draws, seed 20595, percentile; each draw resamples deputies (clusters) for the regression and, independently, the hand labels within each stratum, and recomputes a, b and the ratio. Draws with a − b ≤ 0 are counted and reported; if they are more than 2.5% of the draws, the interval is reported as unbounded.
   - Assumptions: (1) the rule's errors are unrelated to the marker words; (2) any LLM effect is only in truly prepared speeches; (3) for the Poisson estimate the correction holds only approximately: it needs a small effect and similar baseline marker rates in truly prepared and other speeches.
   - **Amendment (Manuel, 2 Dec 2026).** The correction uses a and b computed with the rule labels of codebook version 1, the rule used in the analysis; a and b with v0.2 labels, as pre-registered above, are reported next to them. The correction of the main test without row 2.7 (codebook point 3: the main test is reported with and without row 2.7) uses a and b computed without the row 2.7 stratum, in both versions. Reason: after Manuel's review, Step 1 replies left both groups (version 1), so a v0.2 b would describe a spontaneous group the analysis no longer compares. Decided after the round-2 labels were in. In version 1 the other-spontaneous part of b rests on one labelled speech (domain of 5 in the pool), weighted with the known domain size; rows 2.6 and 2.7 are unchanged. Results: `results/07_ab.csv`, `src/15_codebook_v1_ab.py`.

The agent prepares clean inputs for these and does not state the expected answer.
