# codebook.md

Speech-type labels for deputies' speeches. One question decides the label: was this speech likely written in advance?

Every speech gets exactly one label. Nobody, human or agent, invents a label.

Status: **version 1, FROZEN, 2026-12-02.** Frozen by Manuel's decision of 2 Dec 2026 after the review of the 43 disagreements (point 4); point 6 of "Before freezing version 1" waived by Manuel on 2 Dec 2026 (see there). Change from the version 1 draft: Step 1, the deputy's later speeches on a question item (replies to the government's answer) are `other.unclear` instead of `spontaneous` (see "Disagreement review"). No other rule changed.

Earlier versions. Version 1 draft (2026-11-30), change from 0.2: the hand-label decision rule (point 3) settled rows 2.6 and 2.7; neither label changed, row 2.7 is now marked uncertain (see "Hand-label results"). Version 0.2 (Manuel, 2026-11-18) changed from 0.1: Step 2 matches keywords instead of exact headings, because v0.1 left 51% of speeches other.unclear in the full sample (results/03_build_report.md).

## Labels

### prepared
Definition: a speech given in a slot the speaker knew about in advance, long enough to have been drafted beforehand.
Example: a speech in the general discussion of a bill; a declaration of vote on a final passage.
Not this: a short reply to the previous speaker during the general discussion. That is `spontaneous`.

### spontaneous
Definition: a speech that reacts to something that has just happened in the chamber.
Example: a speech on a single amendment made in response to the debate.
Not this: a declaration of vote read from a text. That is `prepared`.

### procedural
Definition: a speech about how the sitting is run, not about the subject under debate.
Example: a point of order; a request to change the order of business; a call for a quorum check.
Not this: a speech that opens with a procedural remark and then argues the substance. Label it by the substance.

### other.unclear
Definition: none of the above can be decided.
Use it whenever in doubt. It is a valid label, not a failure.

The examples above are descriptions. After the hand labelling, each one is replaced by a real pre-period speech, cited by its `speech_id`.

## The rule the code applies

The rule uses only four inputs: the phase heading (`phase`), the agenda-item type (`agenda_type`), the position of the speech within its agenda item, and the speaker's role. It never uses the text of the speech and never uses the marker words.

Steps, applied in this order. The first step that matches decides the label.

### Step 1. Questions
Applies to interpellanze, interrogazioni and question time.
- The deputy's first speech on the item, presenting the question: `prepared`.
- Any later speech by the same deputy on the same item, replying to the government's answer: `other.unclear` (version 1, 2 Dec 2026; `spontaneous` up to the version 1 draft).

### Step 2. Phase heading, by keyword

The phase heading is lower-cased and searched for the keywords below, in this order. The first row that matches decides the label. Order matters: for example "Dichiarazioni di voto sulla questione di fiducia" must match row 2.1, not row 2.9. Likewise "Annunzio di questioni pregiudiziali" must match row 2.0, not row 2.3.

| row | heading contains | label |
|---|---|---|
| 2.0 | "annunzio" | procedural |
| 2.1 | "dichiarazioni di voto" | prepared |
| 2.2 | "linee generali" | prepared |
| 2.3 | "pregiudizial" | prepared |
| 2.4 | "comunicazioni del governo", "informativa" | prepared (to verify) |
| 2.5 | "replic" | spontaneous |
| 2.6 | "articol", "emendament" | spontaneous (kept by the hand labels, 18 of 24) |
| 2.7 | "ordini del giorno" | spontaneous (uncertain, 11 of 24: main test with and without this row) |
| 2.8 | "fatto personale" | spontaneous |
| 2.9 | "votazion", "scrutini", "coordinamento formale", "ordine dei lavori", "richiamo al regolamento", "processo verbale", "fiducia" | procedural |
| 2.10 | "fine seduta" | prepared (to verify) |
| 2.11 | "commemora", "lutto" | prepared (to verify) |
| 2.12 | "discussione" | prepared |

A phase heading that matches no row goes to Step 4; it does not fall through to Step 3.
The script reports, for each row, how many speeches it labelled.

### Step 3. No phase heading: agenda-item type

| agenda_type | label |
|---|---|
| order of business, points of order, minutes | procedural |
| announcements and house business | procedural |
| opening (before the first agenda item) | procedural |
| government communications | prepared |
| end-of-sitting interventions | prepared (to verify) |
| commemoration | prepared (to verify) |

### Step 4. Anything else
`other.unclear`. Never guess a label.

## Choices marked "to verify"

These mappings are uncertain. The hand labels decide them.

1. Row 2.4, speeches after government communications and informative: deputies speak in a slot announced in advance, but they react to what the government has just said.
2. Row 2.6, speeches on articles and amendments: often reactions to the debate, but some are read from a text. Settled on 30 Nov 2026 by point 3: Manuel labelled 18 of 24 sampled speeches spontaneous, so the row keeps spontaneous (18 is the threshold itself).
3. Row 2.7, speeches on ordini del giorno: short illustrations, often reactive. Settled on 30 Nov 2026 by point 3: Manuel labelled 11 of 24 sampled speeches spontaneous, so the row keeps spontaneous but is uncertain (11 is the lowest count of the uncertain band); the main test is reported with and without this row's speeches.
4. Row 2.10, end-of-sitting interventions: deputies register in advance and often read, but the topic is free and the speeches are short.
5. Row 2.11, commemorations: written in advance, but ceremonial in style.

## Before freezing version 1

1. The agent draws 100 speeches (50 on 18 Nov 2026, Manuel; raised to 100 on 19 Nov 2026 at the professor's request) from the deputy speeches of the derivation half, pre period, at least 150 tokens, stratified by the codebook row that labelled each speech: row 2.6: 24; row 2.7: 24; all other spontaneous speeches: 26; prepared speeches: 26 (seed 20595, `src/09_hand_label_sample.py`). They come in two disjoint parts of 50 with half of each stratum's quota each: part 1, `labels/hand_labels_50.csv`; part 2, `labels/hand_labels_50_part2.csv`, drawn after part 1 from the same random stream, among the speeches not in part 1, so part 1 did not change. Procedural and other.unclear speeches are in no stratum. Manuel gets each file with `speech_id` and text only, in random order: no phase heading, no agenda type, no stratum, no rule label, no speaker. The stratum and rule label of the 100 are written to no committed file; the script rebuilds them from the seed. The earlier 150-speech simple random draw, `labels/hand_labels_input.csv`, is kept and superseded.
2. Manuel labels all 100 by hand, blind, judging from the text alone: does it read as written in advance, is it structured, does it react to something just said?
3. The rule labels the same 100. A script writes to `results/` the agreement rate, overall and per label, reweighted to the stratum sizes (`results/03_hand_label_strata.csv`, weight = pool size / sampled per stratum). Decision rule for rows 2.6 and 2.7, set by Manuel on 18 Nov 2026 before seeing any label (it replaces a 70% threshold, which with 12 speeches per row would reject a row that is right 75% of the time in about one case in three), and scaled by Manuel on 19 Nov 2026 to 24 speeches per row by doubling each threshold, with no other change, when the sample grew to 100. For each row, count the sampled speeches Manuel labels spontaneous, out of all 24: 18 or more, the row keeps spontaneous; 10 or fewer, the row is changed to prepared; 11 to 17, the row keeps spontaneous but is uncertain, and the main test is reported both with and without that row's speeches.
4. Manuel reads every disagreement and records the decision for each. Done on 1–2 Dec 2026 (`labels/disagreements_review.csv`); see "Disagreement review".
5. The tables above are corrected where the rule is wrong, rows 2.6 and 2.7 are settled by the rule in point 3; the other "to verify" choices are not tested by this sample and stay marked as such, and the codebook is frozen as version 1. Done on 2 Dec 2026: the only correction is Step 1 (see "Disagreement review").
6. Before the full build, the script prints every phase heading and agenda type in the full sample that the tables do not cover, with counts. Manuel extends the tables before the rule is applied. **Waived by Manuel on 2 Dec 2026**, to freeze version 1: the tables were not extended. Speeches the tables do not cover stay `other.unclear` (Step 4) and are a known limit. Counts, all final speeches, both halves and all periods, from `results/03_codebook_rows.csv` and `results/03_unmapped_headings.csv` (`src/07_full_build.py`, rebuild of 2 Dec 2026): 9 phase headings that match no row (307 speeches) and 2 agenda types with no phase heading that are not in the Step 3 table (501 speeches).

## Hand-label results (30 Nov 2026)

From `results/04_hand_label_agreement.csv` and `results/04_hand_label_report.md` (`src/10_hand_label_agreement.py`); rule labels of codebook v0.2, which the version 1 draft kept. The frozen version 1 differs from v0.2 only in Step 1 (later speeches on a question item: `other.unclear`); its agreement with the hand labels, on the speeches version 1 labels prepared or spontaneous, is in `results/07_v1_agreement.csv` and `results/07_ab_report.md` (`src/15_codebook_v1_ab.py`, 2 Dec 2026). Agreement = Manuel's label equals the rule label; his other.unclear (7 of 100) counts as disagreement.

| stratum | agree / n | agreement | Wilson 95% |
|---|---|---|---|
| row 2.6 | 18 / 24 | 0.750 | 0.551–0.880 |
| row 2.7 | 11 / 24 | 0.458 | 0.279–0.649 |
| other spontaneous | 11 / 26 | 0.423 | 0.255–0.611 |
| prepared | 17 / 26 | 0.654 | 0.462–0.806 |

- Overall: unweighted 57 of 100 (0.570); reweighted to the stratum sizes 0.636, 95% interval 0.513–0.759 (stratified SE with finite population correction, 0.0627).
- Per rule label, reweighted: prepared 0.654; spontaneous 0.607.
- Decision rule (point 3): row 2.6, 18 of 24 spontaneous: keeps spontaneous. Row 2.7, 11 of 24: keeps spontaneous, uncertain.
- Point 4 pending: 43 disagreements, listed in `results/04_hand_label_disagreements.csv`.

## Disagreement review (point 4, 1–2 Dec 2026)

From `docs/hand-labelling-notes.md`, section 6, and `labels/disagreements_review.csv` (decisions by Manuel).

- 43 disagreements reviewed: 17 rule_error, 14 my_error (Manuel's label was wrong), 12 ambiguous.
- Three patterns among the rule errors:
  1. Step 1, the deputy's later speech on a question (the reply to the government's answer): read from a prepared text after a short opening, but the rule calls it spontaneous (9 cases).
  2. Rows 2.1 and 2.2: the speaker reacts to earlier speakers in the same debate, but the rule calls it prepared (4 cases).
  3. Row 2.7: the deputy reads the illustration of their own ordine del giorno, but the rule calls it spontaneous (4 cases).
- Decisions (Manuel, 2 Dec 2026):
  - Pattern 1: Step 1 is changed so that these speeches become `other.unclear`, removed from both groups, not moved to `prepared`. Reason: the change is based on the same labels that evaluate it, so removing a doubtful group is more prudent than moving it to the other group.
  - Pattern 2: not correctable with a heading-based rule (same heading); reported as a limitation.
  - Pattern 3: row 2.7 was already settled by the pre-set decision rule of point 3 (uncertain; main test with and without it); not reopened, reported as further evidence that the row is weak.
- Basis of the Step 1 change. Among the 100 first-round speeches, 25 are Step 1 replies (all in the other-spontaneous stratum, which has 26; `results/06_label_changes_hand_label_sets.csv`). 15 of the 25 disagree with the rule: 9 rule_error, 4 my_error (Manuel's label was wrong and the rule was right: 2 labelled prepared, 2 other.unclear), 2 ambiguous (`labels/disagreements_review.csv`). So the change rests on 9 of 25 sampled replies, but it applies to every Step 1 reply: 465 final speeches, all halves and periods (`results/06_label_changes.csv`, `src/14_label_changes.py`); 109 of the 114 speeches of the other-spontaneous stratum of the hand-label pool.

## Hand-label round 2

Pre-registered by Manuel on 1 Dec 2026, written here and in `plan.md` (Verification, item 6) before the file was drawn. Round 2 changes no existing label, threshold or rule. The decision on rows 2.6 and 2.7 (point 3 above) is not revisited.

- **Criterion: "delivery"** (`docs/hand-labelling-notes.md`, section 3b), applied with the detailed rules of `docs/hand-label-round2-guide.md` (committed to main on 1 Dec 2026, commit 0313a0a, before any round-2 label was given). `prepared` = the speech is evidently read from a text written in advance. A speech whose content seems planned but which is delivered off the cuff is `spontaneous` if it reacts to something just said, otherwise `other.unclear`. `procedural` as defined above.
- **Purpose:** estimate a = share of truly prepared speeches among those the rule calls prepared, and b = the same share among those the rule calls spontaneous. `other.unclear` (and `procedural`) count as not prepared.
- **Sample:** 50 deputy speeches, derivation half, pre period, at least 150 tokens, excluding the 100 already labelled. 25 that the rule calls prepared; 25 that it calls spontaneous, split in proportion to the pool sizes left after the 100 (row 2.6: 514, row 2.7: 354, other spontaneous: 88), by largest remainder: row 2.6: 14, row 2.7: 9, other spontaneous: 2. Seed 20595, continuing the random stream after part 2, so `labels/hand_labels_50.csv` and `labels/hand_labels_50_part2.csv` do not change.
- **File:** `labels/hand_labels_round2.csv`, same format as before (UTF-8 with BOM, ';', `speech_id;text;label`, random order). Blind: no stratum, rule label, heading or speaker in any committed file.
- **Data for a and b:** the 50 new labels plus speeches 71–100 of the first round (rows 21–50 of `labels/hand_labels_50_part2.csv`), with design weights N_h / n_h by stratum (N_h from `results/03_hand_label_strata.csv`); the new 50 alone are reported as well. The first 70 hand labels are not used for a and b.
- **Use:** secondary analysis, reported next to the main test: corrected estimate = observed late × prepared estimate ÷ (a − b), exact for the additive linear model and approximate for the Poisson model, with a bootstrap interval. Assumptions: (1) the rule's errors are unrelated to the marker words; (2) any LLM effect is only in truly prepared speeches; (3) for the Poisson estimate the correction holds only approximately (small effect, similar baseline marker rates in truly prepared and other speeches). Scale, bootstrap and weight details in `plan.md`, Verification, item 6.

## Known limit

Manuel wrote the rule and also labels the speeches it is checked against. An independent labeller would be better, but this is an individual project. Labelling from the text alone, without the headings, reduces the risk that the hand labels simply repeat the rule.