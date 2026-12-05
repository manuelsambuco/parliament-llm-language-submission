# tool: Claude Code on the web (CLI 2.1.336); model: claude-opus-5-5 (configured and last served, per get_session; effort high); script: src/26_check_robustness.py; reference: results/17 at commit 87c577c
## Counts
| count | src/26 (results/17 at 87c577c) | this script | equal |
|---|---|---|---|
| deputies, majority | 22 | 22 | True |
| speeches, majority | 639 | 639 | True |
| deputies, opposition | 27 | 27 | True |
| speeches, opposition | 912 | 912 | True |
| deputies, mixed or unknown in late | 6 | 6 | True |
| speeches, mixed or unknown in late | 116 | 116 | True |
| deputies, no late speech | 2 | 2 | True |
| speeches, no late speech | 20 | 20 | True |
| unknown dropped, majority, pre | 45 | 45 | True |
| unknown dropped, majority, ramp | 0 | 0 | True |
| unknown dropped, majority, late | 0 | 0 | True |
| unknown dropped, opposition, pre | 26 | 26 | True |
| unknown dropped, opposition, ramp | 0 | 0 | True |
| unknown dropped, opposition, late | 0 | 0 | True |
| model speeches, majority | 594 | 594 | True |
| model deputies, majority | 22 | 22 | True |
| deputies with both types in pre and late, majority | 2 | 2 | True |
| model speeches, opposition | 886 | 886 | True |
| model deputies, opposition | 27 | 27 | True |
| deputies with both types in pre and late, opposition | 12 | 12 | True |
| to_verify dropped, pre, prepared | 35 | 35 | True |
| to_verify dropped, pre, spontaneous | 0 | 0 | True |
| to_verify dropped, ramp, prepared | 43 | 43 | True |
| to_verify dropped, ramp, spontaneous | 0 | 0 | True |
| to_verify dropped, late, prepared | 37 | 37 | True |
| to_verify dropped, late, spontaneous | 0 | 0 | True |
| model speeches, without to_verify | 1572 | 1572 | True |
| model deputies, without to_verify | 57 | 57 | True |
| deputies with both types in pre and late, without to_verify | 18 | 18 | True |
Same set of counts in both: True

## late x prepared (b and SE, G/(G-1); tolerance 5e-5)
| model | b src/26 | b here | SE src/26 | SE here | equal |
|---|---|---|---|---|---|
| side in late: majority | 0.8168 | 0.816834 | 0.2145 | 0.214487 | True |
| side in late: opposition | 0.0695 | 0.069535 | 0.0630 | 0.062981 | True |
| B without to_verify | 0.0606 | 0.060566 | 0.0581 | 0.058124 | True |

All equal: True. Independent in code, not in library (statsmodels).
