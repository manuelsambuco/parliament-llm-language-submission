# tool: Claude Code on the web (CLI 2.1.334); model: claude-opus-5-5 (configured and last served, per get_session; effort high); script: src/16_marker_candidates.py

# Marker candidates for review (derivation half only, NOT frozen)

Method: plan.md, Measure, amendments of 2 Dec 2026 to steps 2-4. Review file: `labels/marker_review.csv` (blinded to speech type). Per-type columns: `data/derived/marker_candidates_by_type.csv`, gitignored, moved to results/ only after the freeze.

## Speeches used (derivation half, prepared or spontaneous, pre or late)

Filters: all speeches 12436 -> derivation half 5965 -> prepared or spontaneous 4809 -> pre or late 3446.

| type | 2019 | 2020 | 2021 | 2022 | 2025 | 2026 |
|---|---|---|---|---|---|---|
| prepared | 441 | 414 | 451 | 368 | 353 | 252 |
| spontaneous | 253 | 202 | 227 | 239 | 180 | 66 |

Median speech length (n_tokens), same speeches:

| type | 2019 | 2020 | 2021 | 2022 | 2025 | 2026 |
|---|---|---|---|---|---|---|
| prepared | 644 | 681.5 | 606 | 859.5 | 943 | 661.5 |
| spontaneous | 302 | 308.5 | 316 | 277 | 313.5 | 285.5 |

The yearly share counts speeches containing a word at least once, so it rises with speech length for any common word (flag for the review; plan.md step 2 does not adjust for length).


Distinct speakers in late: 159 with a prepared speech, 58 with a spontaneous speech, 161 in total (denominator of speakers_late_total).

## Words

| step | count |
|---|---|
| word types in the scored speeches | 51275 |
| containing a digit, not scored (C1) | 982 |
| **words scored** | **50293** |
| removed as proper nouns, capitalised mid-sentence >= 90% (C8a) | 4634 |
| of which would have passed the presence filter | 118 |
| scored words with no mid-sentence occurrence (kept) | 188 |
| **passed the presence filter** (mean late share >= 1%, C7) | **3981** |
| **masked as a deputy-name token** (C8b), among words passing presence | **5** |
| masked, within ranks 1-150 (rows `[masked: name]`) | 0 |
| lookup-name tokens left visible as ordinary words (<= 10% capitalised), passing presence | 31 |
| of which within ranks 1-150 | 1 |
| visible words in ranks 1-150 with a projection clipped in at least one type (C5) | 77 |
| neighbour cells written `[proper noun]` / `[masked: name]` (C9) | 25 / 0 |

No per-type number for any word is reported here (blinding of the review, Manuel, 2 Dec 2026).
