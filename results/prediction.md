# Prediction of the study's results, made before any analysis

- Tool: Claude Code on the web
- Model: claude-opus-5-5 (configured and last served, per the session record; effort level high; no separate version number shown)
- Date: 2026-11-17
- Inputs read: `plan.md`, `questions.md`, `codebook.md` only. Not opened: `results/`, `data/`, `src/`, `docs/`, `mistakes.md`. Nothing downloaded.

**This file is a prediction, not a result.** No data were read. Every number below is a guess from the design and from general knowledge of the Italian Chamber, not output of any script. Rule 3 of AGENTS.md does not apply to these numbers because none of them is a finding; none may be quoted as a finding.

All intervals are 90% predictive intervals for the number the study will report: they combine my uncertainty about the true effect with the sampling error I expect.

## Working assumptions

These are guesses. If any is far off, the predictions that depend on it should be read with that in mind.

| Quantity | Guess | Used in |
|---|---|---|
| Pre-period marker rate, test half, main sample | about 6 per 1,000 tokens (plausible 3–12) | 1, 2 |
| Deputy speeches of at least 150 tokens per sampled sitting | about 30 (plausible 15–50) | 5 |
| Sampled sittings | pre about 155, ramp about 85, late 70 (2026 Q3 has few sittings because of the August recess) | 3, 5 |
| Deputies in the main sample (spoke in pre and in late) | about 150–200; about 75–100 per half | 2, 5 |
| Share of kept speeches labelled spontaneous | about 25–30% | 2, 5 |
| Speech-level SD of the marker rate after deputy fixed effects | about 4–5 per 1,000 | 2 |

Why the pre rate is around 6: 50 words, each in at least 1% of late speeches. Excess is measured in share-of-speeches points, which favours frequent words, so the list will hold several common words (adjectives, connectives such as *fondamentale*, *inoltre*, *importante*-type words). At an average share of about 8–10% of speeches per word and speeches of about 800 tokens, 50 words give roughly 5–7 per 1,000.

## 1. Descriptive rise, late vs pre

**Prediction: up, about +1.5 markers per 1,000 tokens (90%: +0.4 to +3.5), about +25% over the pre rate. The ramp coefficient about half of that (+0.7).** Probability the late coefficient is positive with a 90% CI excluding zero: about 90%.

Reasons:
- The words are chosen because they rose in late in the derivation half. The halves share the calendar, so any change common to all deputies (topic, government, fashion, LLM use alike) carries over. A rise is close to guaranteed, as `plan.md` says.
- It will be smaller than the excess in the derivation half, for two reasons. (a) Winner's curse: the top 50 of thousands of candidate words include some that rose by chance in the derivation deputies. (b) The derivation step counts all deputies, including the new XIX ones (e.g. the larger FdI group); the test regression uses deputy fixed effects on continuing deputies only, so the part of the rise due to who speaks drops out.
- The topic-word rule drops nouns but keeps adjectives. Topic adjectives of 2025–26 can survive: *artificiale*, *nucleare*, *differenziata*, *palestinese*, *israeliano*, *ucraino*, *energetico*, *abitativo*. They rise for everyone and inflate the descriptive number.

## 2. Main test: late × prepared

**Prediction: small positive, about +0.4 per 1,000 (90%: −0.7 to +1.6). Expected standard error about 0.5–0.7.**

Probabilities for the reported estimate:

| Outcome | Probability |
|---|---|
| Point estimate ≤ 0 (the falsifier in `plan.md` is met as written) | about 25% |
| Positive, but 90% CI includes 0 (inconclusive) | about 50% |
| Positive, 90% CI excludes 0 | about 25% |

**Probability the theory is contradicted: about 25%** under the falsifier as written ("rises no more in prepared than in spontaneous", read as estimate ≤ 0). The smallest effect that counts is still blank (**[MANUEL]**). If it is set near 0.5 per 1,000, the probability that the estimate falls below it is about 55%, but the probability of a clean contradiction (upper end of the 90% CI below the threshold) is only about 10%, because the test is underpowered (see 5). The most likely outcome is inconclusive.

Reasons for positive:
- Drafting with an LLM by deputies or their staff in 2025–26 is plausible, and would show mainly in prepared speeches.
- A mechanical push (see 6b): if marker use rises in proportion to its base and prepared speeches start higher, the additive gap widens with no LLM involved.

Reasons it will be small and noisy:
- The transcript is edited by the stenographic office, which smooths spontaneous speech towards written norms and narrows the gap between the two types.
- Prepared speeches are delivered orally; deputies paraphrase their text.
- The rule-based label is imperfect (three "to verify" mappings); random label error pulls the coefficient towards zero.
- The marker list is chosen on the overall rise, not on the prepared-only rise, so much of it is common drift that by design cancels in the gap.
- Few spontaneous speeches by continuing deputies in late (see 5).

## 3. Event study, half-year by half-year

Reference: last pre half-year (2022H2).

Levels (half-year dummies, the spontaneous baseline):
- **2019H1–2022H1:** roughly flat, possibly slightly falling. The words were selected for excess over a linear pre trend, which favours words that were flat or falling in pre. A bump or dip around 2020H1–2021H1 (COVID sittings, change of government) is possible.
- **2022H2 (reference):** thin and atypical. The chambers were dissolved on 21 Jul 2022, so the XVIII part ends early; the XIX part (13 Oct–29 Nov) is mostly procedural plus the confidence debate. Few speeches, so every coefficient is measured against a noisy base and they all shift together.
- **2023H1:** a visible step up. It coincides with the new legislature and government, not with LLM adoption, which was still low.
- **2023H2–2024H2 (ramp):** gradual further rise.
- **2025H1–2026H1 (late):** highest, about +1.5 over the reference.
- **2026H2:** only Q3 (July–September, with the August recess): fewest sittings, widest interval.

Interactions (prepared × half-year):
- Pre: scattered around zero, ±0.5–1, with wide CIs; with eight pre half-years, one may cross the 90% band by chance.
- Ramp: about zero.
- Late: +0.3 to +0.6, CIs crossing zero.
- No clean break at Nov 2022 in either series. The linear projection of the pre gap will have a wide band, and the late estimate will sit inside it.

## 4. Placebos and permutation test

**Fake launch dates (30 Nov 2019, 30 Nov 2020), pre data only: both near zero (|estimate| < 0.6), CIs including zero.** Probability at least one is significant at 10%: about 25%. Two tests at 10% give about 19% by chance alone. The 2020 placebo's "after" period also contains COVID sittings and the Conte II → Draghi switch, which moved Lega and FI into the majority, so a non-zero gap there would not by itself be alarming.

**Permutation test (prepared label shuffled within deputy): the observed coefficient sits inside the permutation distribution, p about 0.15–0.5**, telling the same story as the clustered SE. Caveat: the labels truly differ in level (prepared speeches use more formal words), so shuffling tests a stronger null than "no extra rise in prepared". It also cannot detect the scale artifact in 6b, which would survive any permutation.

For question 4 in `questions.md` ("a difference of that size" at fake dates): placebos run only on pre data, where the markers were chosen to have excess over the pre trend. So by construction they will not show a rise of the size of the late rise.

## 5. Enough spontaneous speeches in late?

**Enough to estimate the gap, not enough to estimate it precisely.** Prediction for the test half, main sample, late: about 150 spontaneous speeches (90%: 60–300) from about 50–80 deputies.
- Rough count: 70 late sittings × 30 speeches × about 40% by continuing deputies × 0.5 (test half) × about 28% spontaneous ≈ 120–150.
- The 150-token floor removes many short amendment speeches (one minute is about 130–170 tokens), so spontaneous speeches are a minority.
- Smallest detectable effect at 80% power: about 1.5–2 per 1,000. That is larger than any plausible LLM effect on edited oral speech.
- **Robustness without the "to verify" mappings:** dropping Esame degli articoli leaves mostly replies to question time and interpellanze. I expect only about 40 spontaneous speeches in late (90%: 15–90). That check will be close to uninformative.
- Continuing deputies who moved from opposition to majority (FdI) will have very few spontaneous late speeches, because majority deputies rarely speak on amendments. The spontaneous late sample will lean towards opposition deputies.

## 6. The three most likely ways the result could mislead

1. **The marker list measures topic and government change, not LLM style.** The rule drops topic nouns but keeps topic adjectives, and the new legislature brought a new governing register (e.g. *Nazione*-type vocabulary, where it survives as an adjective or abstract noun). The descriptive rise will then be mostly not LLM-related. If topic words sit more in bill debates (prepared) than in amendment speeches, part of it leaks into the gap.
2. **The gap can be positive with no LLM at all.**
   - Scale: the outcome is an additive rate per 1,000. Any drift that is proportional to a word's base rate widens the prepared-minus-spontaneous gap if prepared speeches start higher.
   - Register: the gap picks up any drift specific to formal, written text, such as party talking points or government-supplied notes for majority deputies, not only LLM drafting.
   - Side: many continuing deputies changed side in Oct 2022 (FdI to majority; PD and M5S to opposition). Deputy fixed effects do not absorb this within-deputy change, which shifts both vocabulary and the mix of speech types. The side robustness check splits by side but does not isolate deputies who switched.
3. **A null may be uninformative, not a refutation.** Low power (5), label error that pulls towards zero, stenographic editing and the thin 2022H2 reference all make a near-zero estimate likely even if a moderate LLM effect exists in what deputies prepared. Reading a CI that includes zero as "the theory is wrong" would overstate the evidence.

## Inconsistencies and gaps I noticed (not fixed; for Manuel)

- `questions.md` Q4 says "when **period** labels are shuffled"; `plan.md` (Test, Placebo) says the permutation "shuffles the **prepared** label within deputy". These are different tests.
- The event-study reference "last pre half-year" is 2022H2, which also contains ramp sittings (30 Nov – 31 Dec 2022). `plan.md` does not say whether those go to the reference or to a separate dummy.
- "Contradicted" cannot be fully defined until the **[MANUEL]** threshold is set.

## Choices I made that the plan does not cover

- I read "the theory is contradicted" as "the late × prepared estimate ≤ 0", the literal falsifier, and gave the threshold-based version separately.
- All working-assumption numbers above (rates, speeches per sitting, deputies, shares, SD) are my guesses, not counts.
- Intervals are predictive (truth plus sampling error), not confidence intervals.

## What I learned in this session

- From the design alone, the study is built so the descriptive rise is near-certain, and the headline gap is likely underpowered. The most probable outcome is "positive but inconclusive".
- The weakest points of the design are the thin and mixed 2022H2 reference, the additive scale of the outcome, and within-deputy side switches at the legislature change.
- The `plan.md` Models table was not updated in this session because Manuel asked that no file other than this one be changed. This session's tool and model are recorded at the top of this file.
