# tool: Claude Code on the web (CLI 2.1.334); model: claude-opus-5-5 (configured and last served, per get_session; effort high); script: src/16_marker_candidates_v2.py

# Marker candidates for review, version 2 (derivation half only, NOT frozen)

Method: plan.md, Measure, second amendments of 2 Dec 2026 to steps 2-4. Review file: `labels/marker_review.csv` (blinded to speech type). Per-type values and p-values: `data/derived/marker_candidates_by_type.csv`, gitignored, moved to results/ only after the freeze.

## Speeches used (derivation half, prepared or spontaneous, pre or late)

Filters: all speeches 12436 -> derivation half 5965 -> prepared or spontaneous 4809 -> pre or late 3446.

| | 2019 | 2020 | 2021 | 2022 | 2025 | 2026 |
|---|---|---|---|---|---|---|
| prepared: speeches | 441 | 414 | 451 | 368 | 353 | 252 |
| spontaneous: speeches | 253 | 202 | 227 | 239 | 180 | 66 |
| prepared: tokens | 380443 | 357579 | 358961 | 379563 | 330047 | 198456 |
| spontaneous: tokens | 88367 | 75200 | 79270 | 75259 | 62350 | 23420 |
| prepared: median length (tokens) | 644 | 681.5 | 606 | 859.5 | 943 | 661.5 |
| spontaneous: median length (tokens) | 302 | 308.5 | 316 | 277 | 313.5 | 285.5 |

## Words

| step | count |
|---|---|
| word types in the speeches used | 51275 |
| containing a digit, not scored | 982 |
| scored | 50293 |
| closed-class words excluded (list of 197 forms) | 193 |
| proper nouns removed (capitalised mid-sentence >= 90%) | 4634 |
| **tested** (passed the presence filter) | **3827** |
| p < 0.01, for reference (about 38 expected by chance if no word rose) | 352 |
| **pass Benjamini-Hochberg, q = 0.05** (candidates) | **201** |
| words at the smallest attainable p (1 / 100001) | 35 |
| candidates masked as a deputy-name token | 0 |
| rows in the review file (all candidates) / of which masked | 201 / 0 |
| rows excluded by rule as second-person verb forms (keep = no) | 4 |
| rows left for Manuel's review | 197 |
| lookup-name tokens visible as ordinary words in the file | 2 |
| neighbour cells `[proper noun]` / `[masked: name]` | 23 / 0 |

## Second-person forms among the visible candidates

Flagged by rule (second-person pronouns or endings -ate / -ete / -ite / -aste / -este / -iste): 5 of 201; marked second person by hand (the agent, `labels/second_person_marks_v2.csv`) and excluded by rule (third amendment to step 4): **4 of 201** (2.0%).

| word | flag | second person (hand) |
|---|---|---|
| volete | ending -ete | yes |
| fate | ending -ate | yes |
| guardate | ending -ate | yes |
| vedete | ending -ete | yes |
| pronunciate | ending -ate | no |

No per-type number for any word is reported here (blinding of the review, plan.md step 4).
