# Run 1 headline recomputation in R

Authorship: src/r_recompute.R was written by Manuel. He ran it in a Codex desktop chat (GPT-6, exact build unavailable), which reviewed the script and wrote this results file. Codex changed no line of the script.

Tool and model: Codex desktop, GPT-6 (exact build unavailable). Estimation: R 4.4.0 with fixest 0.14.0. Script: `src/r_recompute.R`.

From the repository root, run `Rscript --vanilla src/r_recompute.R` with an R installation that has `fixest`.

## Data and model

Input: `results/12_analysis_test_half.csv` (version `a3cd4cdff9cef9759f1ee6fc2e904a8946bbabda`). The filter kept 1,687 of 3,320 speeches by selecting main sample B and the prepared and spontaneous speech types. The model used all 1,687 speeches and 57 deputies.

The Poisson model uses deputy fixed effects, standard errors clustered by deputy, and the log of the token count as an offset. It includes period and speech-type indicators, their interactions, and parliamentary side. The reference categories are pre, spontaneous, and majority. The CSV already labels unknown side as `unknown`; the script retains it as a separate category and maps any empty side label to that category.

## Result for late × prepared

| Quantity | Value |
|---|---:|
| Coefficient (log scale) | 0.04073516 |
| Clustered standard error | 0.05848085 |
| Proportional change | +4.1576% |
| 95% Wald CI using 1.96 | −7.1224% to +16.8076% |
| 95% `fixest::confint()` CI (log scale) | −0.07388520 to +0.15535551 |
| 95% `fixest::confint()` CI (percentage scale) | −7.1222% to +16.8073% |

The coefficient matches run 1 to the precision reported in the headline check, and the clustered standard error rounds to the same 0.0585 as the fixest-style standard error in `results/14_main_test.md` at commit `a86bb8a1f9100e9c7a7e6f25cd73f48ecfb218fd`. Run 1's fixest-style interval used a t critical value with 56 degrees of freedom. The installed fixest version reported a z statistic and its interval agrees with the 1.96 calculation to two decimal places. R warned that the package had been built under R 4.4.3. The estimation and interval calculations completed successfully.

From pre to late, the model estimates that the marker-rate ratio for prepared speeches was 4.16% higher than the corresponding ratio for spontaneous speeches. The interval includes both zero and the prespecified 8% threshold, so the result remains inconclusive.