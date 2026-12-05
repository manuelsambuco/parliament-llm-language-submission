# tool: Claude Code on the web (CLI 2.1.336); model: claude-opus-5-5 (configured and last served, per get_session; effort high); script: src/21b_main_sample_options.py
Frozen marker words read from plan.md at HEAD: 50
Speeches read: 12436

## test half
Filter half = test: 12436 -> 6471 speeches
Deputies of option A by legislature of their pre speeches: only XVIII 35, both 22, only XIX 36 (total 93)
Pre speeches of the only-XIX deputies: 42; by type {'other.unclear': 4, 'prepared': 38}

| option | deputies | speeches, all types | speeches, prepared or spontaneous | pre prep. | pre spont. | ramp prep. | ramp spont. | late prep. | late spont. | deputies with both types in pre and late |
|---|---|---|---|---|---|---|---|---|---|---|
| A | 93 | 3320 | 2595 | 524 | 288 | 613 | 404 | 475 | 291 | 18 |
| B | 57 | 2197 | 1687 | 486 | 288 | 318 | 190 | 267 | 138 | 18 |
| C | 57 | 2170 | 1663 | 462 | 288 | 318 | 190 | 267 | 138 | 18 |
Deputies with both types in both pre and late: the same set in A, B and C: True; all of them have a pre speech in the XVIII: True

## derivation half
Filter half = derivation: 12436 -> 5965 speeches
Deputies of option A by legislature of their pre speeches: only XVIII 45, both 16, only XIX 34 (total 95)
Pre speeches of the only-XIX deputies: 46; by type {'other.unclear': 2, 'prepared': 44}

| option | deputies | speeches, all types | speeches, prepared or spontaneous | pre prep. | pre spont. | ramp prep. | ramp spont. | late prep. | late spont. | deputies with both types in pre and late |
|---|---|---|---|---|---|---|---|---|---|---|
| A | 95 | 2771 | 2114 | 439 | 276 | 528 | 347 | 363 | 161 | 12 |
| B | 61 | 1791 | 1399 | 395 | 276 | 263 | 187 | 199 | 79 | 12 |
| C | 61 | 1767 | 1378 | 374 | 276 | 263 | 187 | 199 | 79 | 12 |
Deputies with both types in both pre and late: the same set in A, B and C: True; all of them have a pre speech in the XVIII: True

## MDE of the main test on the derivation half (SE only, as src/19; the estimate is never printed)
| option | N (model) | deputies = clusters | SE of late x prepared, G/(G-1) | MDE = exp(2.8 SE) - 1 |
|---|---|---|---|---|
| A | 2114 | 95 | 0.0751 | 23.4% |
| B | 1399 | 61 | 0.0827 | 26.1% |
| C | 1378 | 61 | 0.0840 | 26.5% |
Option A reproduces results/11_mde_derivation.md (src/19): same N, G and SE.

## Proxy upper CI bounds (plan.md power update), derivation-half SE of late x prepared, G/(G-1)
| option | SE | proxy upper CI bound for a zero estimate = exp(1.96 SE) - 1 | MDE = exp(2.8 SE) - 1 |
|---|---|---|---|
| A | 0.0751 | 15.9% | 23.4% |
| B | 0.0827 | 17.6% | 26.1% |

## Options
- A: literal: >= 1 speech in pre and >= 1 in late (plan.md Data; stage 0)
- B: >= 1 pre speech in the XVIII and >= 1 in late; XIX pre speeches kept
- C: B, and pre = XVIII speeches only

## What changes (no estimate computed)
- Q3 (descriptive rise, deputy fixed effects): under A, the only-XIX deputies enter pre only with the speeches listed above, from the first weeks of the XIX legislature (new government, confidence debate); their pre baseline is not a XVIII baseline, and their ramp and late speeches are a large share of the ramp and late cells. Under B and C, Q3 is the rise for deputies observed speaking in the XVIII.
- Main test: the deputies with both types in both pre and late are the same in all options, so the within-deputy contrast that identifies late x prepared most directly does not change; the other deputies add information through the other coefficients. Derivation-half MDE: A 23.4%, B 26.1%, C 26.5% (threshold 8%).
- B vs C: C also removes the XIX pre speeches of the deputies kept in B, so pre is the XVIII only.
- B and C use speaking as a proxy for sitting: a deputy who sat in the XVIII without a final speech there is not observable in these data.
