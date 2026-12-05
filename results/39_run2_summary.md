<!-- tool: Claude Code on the web (CLI 2.1.337); model: claude-opus-5-5 (configured and last served, per get_session; effort high); written by hand from the run-2 results files listed in each row; run 2 (blind to run 1, except the breach in mistakes1.md row 1) -->

# Run 2: summary of the main numbers, for comparison with run 1

Test half, main sample B (57 deputies, 1,687 prepared or spontaneous speeches), Poisson with deputy fixed effects, side control and offset log(n_tokens), SE clustered by deputy (CRV1, G/(G−1)). We measure the rate of 50 marker words, not AI use: nothing here says that a speech, a deputy or a share of speeches was written with an LLM. No causal claim.

**Independence.** Run 2 did not open results/12–19, src/20–28, mistakes.md, docs/run1-learnings.md or docs/advisor-handoff.md. It did see some run-1 numbers in git commit messages (mistakes1.md, row 1). The additive late × prepared of run 2 (+0.158 per 1,000, 90% CI −2.019 to +2.334) equals the number seen there, so that match cannot count as blind agreement. The code that produced it (src/37) fixes its method in the approved plan, which was written before any test-half estimate. The other run-1 items seen were: corrected CIs include 0, the prediction tally, and "large effects not excluded" after the correction.

## Main numbers

| # | number | value (95% CI) | file | script |
|---|---|---|---|---|
| 0 | model sample B | 1,687 speeches, 57 deputies; 18 deputies with both types in both pre and late | results/31_run2_data.md | src/31_run2_data.py |
| 1 | descriptive: marker rate, late vs pre | +22.3% (+13.4% to +32.0%) | results/32_run2_descriptive.md | src/32_run2_descriptive.py |
| 1 | descriptive: ramp vs pre | +1.4% (−4.3% to +7.5%) | results/32_run2_descriptive.md | src/32_run2_descriptive.py |
| 2 | **main test, late × prepared (headline)** | **+4.2% (−7.1% to +16.8%)** | results/33_run2_main_test.md | src/33_run2_main_test.py |
| 2 | main test without codebook row 2.7 | −1.0% (−13.4% to +13.2%) | results/33_run2_main_test.md | src/33_run2_main_test.py |
| 2 | main test, option A (sensitivity) | −0.1% (−9.2% to +9.9%) | results/33_run2_main_test.md | src/33_run2_main_test.py |
| 3 | event study: pre interactions jointly 0 | chi2 = 12.47, df 7, p = 0.086 | results/34_run2_event_study.md | src/34_run2_event_study.py |
| 3 | event study: mean late interaction vs 2022H1 | +17.5% (−0.9% to +39.2%) | results/34_run2_event_study.md | src/34_run2_event_study.py |
| 3 | event study: late minus linear pre-trend projection | +24.5% (−12.8% to +77.7%) | results/34_run2_event_study.md | src/34_run2_event_study.py |
| 3 | event study: mean late minus mean pre (added, not in plan) | +7.7% (−3.8% to +20.6%) | results/34_run2_event_study.md | src/34_run2_event_study.py |
| 4 | placebo, fake date 30 Nov 2019 | −4.1% (−14.5% to +7.6%) | results/35_run2_placebo.md | src/35_run2_placebo.py |
| 4 | placebo, fake date 30 Nov 2020 | −0.2% (−12.0% to +13.2%) | results/35_run2_placebo.md | src/35_run2_placebo.py |
| 4 | permutation of prepared within deputy (2,000) | p two-sided = 0.427 (one-sided 0.263) | results/35_run2_placebo.md | src/35_run2_placebo.py |
| 5 | robustness, opposition speeches | +1.5% (−9.2% to +13.5%) | results/36_run2_robustness.md | src/36_run2_robustness.py |
| 5 | robustness, majority speeches | +148.6% (+53.6% to +302.4%): **not usable**: 3 spontaneous late speeches, 0 deputies with both types in both periods | results/36_run2_robustness.md | src/36_run2_robustness.py |
| 5 | robustness, without the "(to verify)" mappings | +6.2% (−5.2% to +19.1%) | results/36_run2_robustness.md | src/36_run2_robustness.py |
| 6 | additive, descriptive late (per 1,000 tokens) | +2.817 (+1.293 to +4.341) | results/37_run2_additive.md | src/37_run2_additive.py |
| 6 | additive, late × prepared (per 1,000 tokens) | +0.158 (−2.436 to +2.751); 90%: −2.019 to +2.334 | results/37_run2_additive.md | src/37_run2_additive.py |
| 7 | a − b (v1; all three spontaneous strata / without row 2.7) | 0.3894 / 0.4983, equal to results/07_ab.csv at debe707 | results/38_run2_correction.md | src/38_run2_correction.py |
| 7 | corrected Poisson late × prepared | +10.7% (bootstrap 95% −20.8% to +56.1%) | results/38_run2_correction.md | src/38_run2_correction.py |
| 7 | corrected Poisson, without row 2.7 | −2.0% (−28.0% to +32.3%) | results/38_run2_correction.md | src/38_run2_correction.py |
| 7 | corrected additive late × prepared (per 1,000) | +0.41 (−6.70 to +8.97); without row 2.7: −0.44 (−6.50 to +5.86) | results/38_run2_correction.md | src/38_run2_correction.py |
| 7 | bootstrap draws with a − b ≤ 0 | 0 of 2,000 (both) | results/38_run2_correction.md | src/38_run2_correction.py |

## Reading against the plan (each verdict from the CI, rule 25)

- **Descriptive (Q3).** The rate of the marker words rose in late within the same deputies (+22.3%, CI +13.4% to +32.0%). The words were chosen for this rise in the other half, so the rise is expected by construction and says nothing about why.
- **Main test (Q4).** The 95% CI is −7.1% to +16.8%, so the result is inconclusive. It includes 0 and the 8% threshold, so it neither supports nor rules out a gap of the size that counts. Without row 2.7, without the "(to verify)" mappings, on option A and after the misclassification correction, every CI also includes both 0 and 8%. The falsifier ("rises no more in prepared than in spontaneous") is therefore neither met nor rejected, and gaps up to about +17% are not excluded on B. This matches the power statement in plan.md (null inconclusive between 8% and about 18%).
- **Placebos (Q5).** Gaps of the same order (−4.1%, −0.2%) appear at the fake dates, and the permutation puts the observed value inside the shuffled distribution (p = 0.427). Nothing in the placebos sets the late estimate apart.
- **Event study.** The joint test does not reject, at the 5% level, that the pre interactions are all 0 (p = 0.086; below 0.10, so the pre-period gap is not clearly flat). Measured against 2022H1, the late interactions look positive, but the reference half-year has a lower gap than most pre half-years. Compared with the mean of all pre half-years, the late gap is +7.7% (CI −3.8% to +20.6%). I am not sure the event study shows any timing at all; the intervals are too wide.
- **Prediction (results/prediction.md).**
  - Inside the prediction's 90% intervals, on B and on A: the descriptive late rise, the main test (both additive), the count of spontaneous late speeches, and the permutation p (0.15–0.5).
  - Outside: the SE of the additive main test (1.323 vs 0.5–0.7), and the deputies with spontaneous late speeches.
  - Working assumptions outside their ranges: the pre marker rate (16.1 vs about 6), the share of spontaneous speeches and the residual SD.
  - Full table: results/37_run2_additive.md.

## Choices plan.md does not cover (run 2; listed for Manuel)

1. Cluster-robust variance: CRV1 with G/(G−1), the correction Manuel chose for results/11. The statsmodels default (also × (N−1)/(N−K)) is shown as a sensitivity in results/32 and 33.
2. Side unknown enters as its own dummy; majority is the reference.
3. Deputies with zero markers in all kept speeches are dropped (none in B or A).
4. Wald CIs on the normal (z) scale; 95% for every verdict; 90% only to compare with the prediction's 90% intervals.
5. Verdict rule against 8%, from the 95% CI only:
   - lower end ≥ 8%: a gap of at least the threshold;
   - upper end < 8%: threshold-size gaps excluded;
   - excludes 0 but includes 8%: positive, size not settled;
   - otherwise: inconclusive.
6. Descriptive model: ramp, late and side only, with no prepared control (literal reading of plan.md).
7. "Without row 2.7" (codebook.md point 3) is reported in stage 2. The correction pairs it with a and b computed without row 2.7, as the plan.md amendment says.
8. Event study:
   - bins by sitting date;
   - pre-trend: joint Wald test of the 7 pre interactions;
   - linear trend: OLS with equal weights over the 8 pre half-years, the reference fixed at 0, projected to the mean of the 4 late half-years, CI by the delta method;
   - added comparison "mean late minus mean pre", because of the low reference half-year.
9. Placebos: one post-fake-date dummy and its interaction with prepared; pre speeches of the B deputies only.
10. Permutation: the prepared label is shuffled within deputy across all the deputy's kept speeches; 2,000 draws, seed 20595; p two-sided = (1 + #|β*| ≥ |β|)/(1 + R).
11. Side check: unknown dropped; one fully interacted model (every non-FE term × opposition). Side is the speech's side on its date, so switchers are in both groups. No extra rule on how many deputies make a side "informative": counts are reported instead, and the majority estimate is flagged as not usable.
12. "(To verify)" mappings: Manuel chose (4 Dec 2026) every mapping marked "(to verify)" in the codebook tables: rows 2.4, 2.10, 2.11, and the Step 3 rows end-of-sitting and commemoration.
13. Additive model: OLS of the speech-level rate per 1,000 tokens, unweighted, deputy FE (within), same clustering.
14. Correction:
    - the corrected CI is the percentile over all 2,000 draws;
    - duplicated deputies in a bootstrap draw get distinct fixed effects;
    - the same deputy draw is used for the model with and without row 2.7;
    - hand labels are resampled within each stratum with n_h fixed (the v1 other-spontaneous stratum has n = 1, so it never varies);
    - a and b from derivation-half pre speeches are applied to the test half in all periods.
15. Codebook rows (row 2.7, "to verify") are re-implemented from codebook.md and match the src/07 labels for all 12,436 speeches.
16. Numbering: src/30–39 and results/30–39 with "run2" in the names; no numbers in commit messages.
17. No model is called from any script, so there is nothing to log under AGENTS.md rule 5.

## Limits

- Few deputies identify the main test: 18 have both types in both pre and late, so the clustered SE rests on few clusters. The permutation, which does not rely on it, gives the same reading.
- Pre in B includes 27 speeches of the first weeks of the XIX legislature (plan.md Data, Limit).
- The majority/opposition split cannot be read for the majority: in late, majority deputies gave almost no spontaneous speeches of at least 150 tokens.
- The correction rests on 80 hand labels judged by delivery, from the derivation half and the pre period, and on the plan's three assumptions.

## Check

results/39_run2_check.md (src/39_run2_check.py, no shared code), against the results at commit 092dd12:
- data/README rules 1–15: all pass. The first run reported rule 11 as FAIL because of a bug in the check; logged in mistakes1.md row 4.
- Sample B and every marker count reproduced.
- Descriptive, main and additive estimates reproduced up to the rounding of the files.
- Period shuffle (500 draws): the descriptive rise disappears; the observed late × prepared lies inside the shuffled distribution.
- No post-cutoff text in any run-2 results file.
