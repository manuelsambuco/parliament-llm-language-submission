# Smallest effect that counts: Manuel's choice and the errors found (3 Dec 2026)

Session: Claude Code on the web, model claude-opus-5-5. This file records a decision on procedure; it holds no result. The threshold itself is written by Manuel in `plan.md`.

## Manuel's choice: a substantive number now, then session B

1. **Threshold first, by substance.** Manuel writes the number himself in `plan.md`, on the **[MANUEL]** line in the section "Result that would prove the theory wrong" ("the proportional rise in prepared speeches must exceed that in spontaneous speeches by at least ____ %"), with one line of reasons. He writes it **before** session B runs.
   - Threshold: 8 % (written by Manuel in `plan.md`, commit cc1dd8e, before session B ran; filled in here by the advisor session).
2. **Session B (worker session, after the marker list is frozen and merged).** It fits the main model on the **derivation half**, main sample, with the frozen list: Poisson, log(n_tokens) offset, deputy fixed effects, standard errors clustered by deputy. It prints **only** the standard error of the late × prepared coefficient, never the estimate.
   - MDE at 80% power, two-sided 5%, in proportional terms: **exp(2.8 × SE) − 1**. The coefficient is on the log scale, so 2.8 × SE alone is not a percentage.
   - **MDE (filled in by session B, 3 Dec 2026):** SE of late × prepared = 0.0751 (clustered by deputy, G/(G−1)); MDE on the log scale 2.8 × SE = 0.2103; proportional MDE = exp(2.8 × SE) − 1 = **23.4 %**, against the threshold of 8 % in `plan.md`. Model: 2,114 speeches, 95 deputies = 95 clusters. Script `src/19_mde_derivation.py`, output `results/11_mde_derivation.md` (also: R-fixest-style SE 0.0752, MDE 23.4 %; statsmodels-default SE 0.0770, MDE 24.0 %).
3. **Write-up.** Report "threshold X %; MDE Y %". If Y is well above X, state before the test half is read that the test is underpowered for the threshold.
4. **Limit to state.** The marker words were chosen on the derivation half, so marker rates there are inflated by selection. Higher counts give a smaller Poisson SE, so the MDE from the derivation half is somewhat optimistic for the test half.

## Facts checked in this session

- `results/03_power_check.csv` (`src/07_full_build.py`, step 8, derivation half, codebook v1): in late, main sample, 161 spontaneous and 363 prepared speeches. The advisor's numbers are correct.
- `plan.md`: the threshold is set "after the power check, before the test half is read". The power check in `results/03_power_check.csv` holds counts only, not a standard error.

## Errors in the advisor's message on this step

Found by this session (found_by `fresh_session`); logged in `mistakes.md`.

| # | Error | Why it is wrong | Type |
|---|---|---|---|
| E1 | "MDE at 80% ≈ 2.8 × SE, in proportional terms" | The Poisson coefficient is on the log scale. Proportional MDE = exp(2.8 × SE) − 1. With SE = 0.15: 52%, not 42%. | method.wrong |
| E2 | Cited "minimum detectable effect about 1.5–2 per 1,000 tokens" from `results/prediction.md` as support | That file says its numbers are guesses and must not be quoted as findings. The figure is on the additive scale (per 1,000 tokens); the threshold in `plan.md` is proportional (%). | claim.overstated |
| E3 | Framed B as a way to choose the threshold ("choose the threshold knowing what the test can really see") | The smallest effect that counts is a substantive judgement. Setting it from the MDE makes it depend on the noise of the sample. B says whether the test can see the chosen threshold; it does not choose it. `plan.md` itself says "after the power check", which invites the link; the error stands. | method.wrong |
| E4 | "With A, if the result is null, you won't be able to say whether the null means anything" | The confidence interval of the estimate shows whether a null is informative (narrow and near zero) or inconclusive (wide), with or without an ex-ante power calculation. | claim.overstated |
