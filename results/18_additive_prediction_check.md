# tool: Claude Code on the web (CLI 2.1.336); model: claude-opus-5-5 (configured and last served, per get_session; effort high); script: src/27_check_additive.py; reference: results/18 at commit 228c1ae
| quantity | src/27 (results/18 at 228c1ae) | this script | equal |
|---|---|---|---|
| additive main: b late x prepared | 0.158 | 0.157853 | True |
| additive main: SE | 1.323 | 1.323241 | True |
| residual SD | 8.227 | 8.226933 | True |
| MDE 2.8 x SE | 3.705 | 3.705076 | True |
| additive descriptive: b late | 2.817 | 2.816950 | True |
| additive descriptive: SE late | 0.778 | 0.777593 | True |
| additive descriptive: b ramp | 0.689 | 0.689215 | True |
| additive descriptive: SE ramp | 0.494 | 0.493909 | True |
| pre rate pooled | 16.28 | 16.278276 | True |
| pre rate, mean of speech rates | 16.11 | 16.109777 | True |
| share spontaneous B (%) | 36.5 | 36.514523 | True |
| share spontaneous A (%) | 37.9 | 37.880539 | True |
| deputies B | 57 | 57.000000 | True |
| deputies A | 93 | 93.000000 | True |
| late spontaneous speeches B | 138 | 138.000000 | True |
| late spontaneous speeches A | 291 | 291.000000 | True |
| late spontaneous deputies B | 22 | 22.000000 | True |
| late spontaneous deputies A | 45 | 45.000000 | True |
| sampled sittings pre | 156 | 156.000000 | True |
| sampled sittings ramp | 84 | 84.000000 | True |
| sampled sittings late | 70 | 70.000000 | True |
| speeches per sampled sitting | 40.1 | 40.116129 | True |
| placebo 2019: 90% CI low | -0.1383 | -0.138317 | True |
| placebo 2019: 90% CI high | 0.0551 | 0.055117 | True |
| placebo 2020: 90% CI low | -0.1073 | -0.107300 | True |
| placebo 2020: 90% CI high | 0.1039 | 0.103900 | True |
| ratio to the pre rate: Assumption: speech-level SD of the rate after deputy FE | 0.505 | 0.505393 | True |
| ratio to the pre rate: 2. SE of late x prepared (additive) | 0.081 | 0.081289 | True |
| ratio to the pre rate: 5. Smallest detectable effect at 80% power (additive) | 0.228 | 0.227609 | True |
| tally inside (recounted from the table rows) | 9 | 9.000000 | True |
| tally outside (recounted from the table rows) | 6 | 6.000000 | True |

All equal: True. Independent in code, not in library (statsmodels).
