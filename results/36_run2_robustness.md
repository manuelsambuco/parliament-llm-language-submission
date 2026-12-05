<!-- tool: Claude Code on the web (CLI 2.1.337); model: claude-opus-5-5 (configured and last served, per get_session; effort high); script: src/36_run2_robustness.py; run 2 (blind to run 1) -->

# Run 2, stage 5: robustness

Marker vocabulary only; not a measure of AI use.

## 1. Majority versus opposition

- Start: speeches in the analysis file (both halves): 12436 (796 deputies)
- Filter: test half (plan.md Measure; the derivation half chose the markers): 12436 -> 6471 speeches (396 deputies)
- Filter: main sample B (plan.md Data): 6471 -> 2197 speeches (57 deputies)
- Filter: speech_type in prepared/spontaneous (procedural and other.unclear excluded, plan.md Test): 2197 -> 1687 speeches (57 deputies)
- Filter: deputies with zero marker words in all kept speeches (fixed effect not identified): 1687 -> 1687 speeches (57 deputies)
- Speeches with side unknown in the main model sample: 106 (dropped below, counted here).
- Start: speeches in the analysis file (both halves): 12436 (796 deputies)
- Filter: test half (plan.md Measure; the derivation half chose the markers): 12436 -> 6471 speeches (396 deputies)
- Filter: main sample B (plan.md Data): 6471 -> 2197 speeches (57 deputies)
- Filter: speech_type in prepared/spontaneous (procedural and other.unclear excluded, plan.md Test): 2197 -> 1687 speeches (57 deputies)
- Filter: side unknown dropped (majority-vs-opposition check only, plan.md Test): 1687 -> 1581 speeches (56 deputies)
- Filter: deputies with zero marker words in all kept speeches (fixed effect not identified): 1581 -> 1581 speeches (56 deputies)

| side | period | prepared | spontaneous | deputies |
|---|---|---|---|---|
| majority | pre | 199 | 29 | 44 |
| majority | ramp | 123 | 10 | 22 |
| majority | late | 93 | 3 | 25 |
| opposition | pre | 220 | 245 | 48 |
| opposition | ramp | 190 | 180 | 30 |
| opposition | late | 165 | 124 | 27 |

- Deputies with speeches on both sides (switched between majority and opposition): 52 of 56.
- Deputies with both types in both pre and late within majority speeches: 0; within opposition speeches: 5.

Fully interacted Poisson: N = 1581, G = 56; converged: True.

| term | coefficient (log) | SE | exp(b) − 1 | 95% CI of exp(b) − 1 |
|---|---|---|---|---|
| late | -0.6776 | 0.2533 | -49.2% | -69.1% to -16.6% |
| ramp | +0.0721 | 0.1576 | +7.5% | -21.1% to +46.4% |
| prep | -0.1011 | 0.0965 | -9.6% | -25.2% to +9.2% |
| late_x_prep | +0.9108 | 0.2456 | +148.6% | +53.6% to +302.4% |
| ramp_x_prep | -0.0511 | 0.1600 | -5.0% | -30.6% to +30.0% |
| side_opp | +0.0452 | 0.0955 | +4.6% | -13.2% to +26.2% |
| late_x_opp | +0.8631 | 0.2623 | +137.1% | +41.8% to +296.4% |
| ramp_x_opp | -0.0091 | 0.1653 | -0.9% | -28.3% to +37.0% |
| prep_x_opp | +0.0765 | 0.1049 | +7.9% | -12.1% to +32.6% |
| late_x_prep_x_opp | -0.8957 | 0.2608 | -59.2% | -75.5% to -31.9% |
| ramp_x_prep_x_opp | -0.0239 | 0.1700 | -2.4% | -30.0% to +36.3% |

| late × prepared | exp(b) − 1 | 95% CI |
|---|---|---|
| majority | +148.6% | +53.6% to +302.4% |
| opposition | +1.5% | -9.2% to +13.5% |
| opposition minus majority (ratio of proportional effects) | -59.2% | -75.5% to -31.9% |

Reading: side is the speech's side on its sitting date, so deputies who switched side contribute to both groups; late-period majority speeches are the Meloni coalition only. No verdict against the threshold is drawn from this split.
Warning: the majority estimate rests on 3 spontaneous late speeches, and 0 deputies have both types in both pre and late among their majority speeches, so its late × prepared term is identified only by comparisons across deputies and sides, through the fixed effects. Its size (and that of the difference) is not a usable estimate; the opposition estimate is the only one of the two with within-deputy support.

## 2. Main test without the '(to verify)' mappings

- Start: speeches in the analysis file (both halves): 12436 (796 deputies)
- Filter: test half (plan.md Measure; the derivation half chose the markers): 12436 -> 6471 speeches (396 deputies)
- Filter: main sample B (plan.md Data): 6471 -> 2197 speeches (57 deputies)
- Filter: speech_type in prepared/spontaneous (procedural and other.unclear excluded, plan.md Test): 2197 -> 1687 speeches (57 deputies)
- Filter: speeches labelled by a '(to verify)' mapping dropped (rows 2.4, 2.10, 2.11; Step 3 end-of-sitting interventions and commemoration): 1687 -> 1572 speeches (57 deputies)
- Filter: deputies with zero marker words in all kept speeches (fixed effect not identified): 1572 -> 1572 speeches (57 deputies)

N = 1572, G = 57; deputies with both types in both pre and late: 18; converged: True.

| term | coefficient (log) | SE | exp(b) − 1 | 95% CI of exp(b) − 1 |
|---|---|---|---|---|
| late | +0.1592 | 0.0592 | +17.3% | +4.4% to +31.7% |
| ramp | +0.0545 | 0.0445 | +5.6% | -3.2% to +15.2% |
| prep | -0.0364 | 0.0340 | -3.6% | -9.8% to +3.1% |
| late_x_prep | +0.0606 | 0.0581 | +6.2% | -5.2% to +19.1% |
| ramp_x_prep | -0.0509 | 0.0476 | -5.0% | -13.4% to +4.3% |
| side_opp | +0.0960 | 0.0352 | +10.1% | +2.7% to +18.0% |
| side_unk | +0.0226 | 0.0757 | +2.3% | -11.8% to +18.6% |

late x prepared without the '(to verify)' mappings: +6.2% (95% CI -5.2% to +19.1%). Against 8%: inconclusive: the CI includes 0 and 8%; gaps from -5.2% to +19.1% are not excluded.
