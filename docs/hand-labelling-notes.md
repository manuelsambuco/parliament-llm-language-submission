# Hand-labelling notes (Manuel)

Manuel's own notes on how he labelled the 100 speeches in `labels/hand_labels_50.csv` and `labels/hand_labels_50_part2.csv`.
Dictated by Manuel and written down by the advisor agent session on 2026-12-01.

When these notes were written: after the agreement with the rule had been computed (`results/04_hand_label_report.md`), and before any analysis of agreement by labelling order. The drift described in section 3 was noticed by Manuel while labelling, near the end of the work, not inferred from the results.

## 1. Process

- Order: all of `hand_labels_50.csv` first, then all of `hand_labels_50_part2.csv`.
- Within each file, speeches were labelled top to bottom in row order (rows 1 to 50), without sorting or filtering in Excel and without going back to change labels already given (confirmed by Manuel on 2026-12-01, for the drift analysis by labelling order).
- Tool: Excel (Italian locale), files opened by double click, saved as "CSV UTF-8".
- Total time for the 100 speeches: 3 to 5 hours, about 2 to 3 minutes per speech.
- Labels judged from the text alone, without phase heading, agenda type, stratum, rule label or speaker.
- One labeller only (Manuel, who also wrote the rule). A second labeller was considered and dropped for time.

## 2. Conventions adopted while labelling

1. **Off-the-cuff speeches (adopted 2026-11-30, during labelling).** A speech whose content seems planned but which is evidently delivered off the cuff ("a braccio") is not `prepared`, because the project is about the words and an LLM can only shape words that were written in advance. It is `spontaneous` if it reacts to something that has just happened in the chamber, otherwise `other.unclear`.
2. **Procedural.** `procedural` was used for speeches about how the sitting is run (points of order, order of business, quorum checks, voting modalities, time allocation), not for speeches that open with a procedural remark and then argue the substance. Test used: if the one-line summary is "asks that the sitting / vote / timing go a certain way", it is procedural.

## 3. Drift in the labelling criterion

- The off-the-cuff convention (2.1) was applied consistently only from partway through the second file, `hand_labels_50_part2.csv`.
- Before that point (all of `hand_labels_50.csv` and the first part of the second file), several speeches that Manuel would now call spontaneous, because they were delivered off the cuff, were labelled `prepared`.
- Manuel cannot say exactly which speeches are affected.
- The labels were **not changed**. The decision rule for rows 2.6 and 2.7 had already been applied to them, and its outcome was known (row 2.7 at 11 of 24, one label from a different outcome). Changing labels after seeing the outcome would no longer be a blind check.
- ~~Expected effect: the drift adds disagreements in which the rule says spontaneous and Manuel says prepared, so the measured agreement (0.636 reweighted) is probably a lower bound for the agreement under a stable criterion. How much lower is not known.~~
  **Correction (2026-12-01).** The struck sentence was the advisor agent's inference, not Manuel's testimony, and it is wrong: it considered only one side of the drift. Under the off-the-cuff criterion Manuel also labels as spontaneous some speeches the rule calls prepared, which lowers agreement in the prepared stratum. The drift analysis (`results/04_label_drift.md`) shows agreement in the prepared stratum falling from 11 of 13 in the first file to 6 of 13 in the second, and standardised agreement from 0.743 to 0.529. The direction of the net effect on 0.636 is not known. Found by the fresh session that ran the drift analysis; logged in `mistakes.md`.
- Consistent with this: Manuel's `prepared` labels are 26 of 50 in the first file and 20 of 50 in the second.
- Planned check: agreement with the rule by labelling order (first file vs second file, and by position within each file), computed from the existing labels, with no relabelling. Done: `results/04_label_drift.md`.

## 3b. The two criteria, in Manuel's words

- **Before the change: content.** A speech was labelled `prepared` when its content looked planned in advance (structured, argued in order), whatever the way it was delivered.
- **After the change: delivery.** A speech was labelled `prepared` only when it was also evidently read from a text written in advance. A speech with planned content but delivered off the cuff was labelled `spontaneous` if it reacted to something just said, otherwise `other.unclear`.
- **When.** Manuel thought this through while labelling and asked the advisor about it on 2026-11-30 ("if a speech seems prepared in its content but is evidently delivered off the cuff, which label?"); that question is in the conversation record and fixes the change as happening during labelling. On 2026-12-01 Manuel estimated that he changed criterion at around the 60th to 70th speech overall, i.e. around rows 10 to 20 of the second file. Manuel states that he had not seen where the change shows in the data when he gave this estimate. For completeness: the advisor's message just before had summarised one result of the drift analysis (rows 1 to 12 of the second file stand out).

## 4. Unusual cases

- **18-0243-0173** (first file, row 10), labelled `other.unclear`. A relatore reads out the committee's opinions on a list of amendments ("parere favorevole", "parere favorevole con riformulazione", "invito al ritiro"), citing each amendment by number and proposer. It is neither an argument nor a reaction, and it is formulaic and full of deputies' names (the amendments' proposers). This genre may need its own rule in the codebook: to be considered during the review of disagreements (codebook point 4).
- No other recurring unusual cases were noticed.

## 5. Round 2 (2026-12-01)

- File: `labels/hand_labels_round2.csv`, 50 speeches, labelled with the guide `docs/hand-label-round2-guide.md` (delivery criterion), top to bottom, criterion unchanged throughout.
- Time: about 2 hours.
- Typo corrected: row 46 (speech 18-0737-0107) was saved as `pr`; Manuel confirmed he meant `prepared` and fixed it himself (commit ae6974b). Only that cell changed.
- Counts: prepared 18, spontaneous 20, other.unclear 11, procedural 1.

## 6. Review of the 43 disagreements (codebook point 4, 2026-12-01)

- File: `labels/disagreements_review.csv`; protected columns (labels, text) unchanged.
- Time: a little over one hour.
- Decisions: 17 rule_error, 14 my_error, 12 ambiguous. Three patterns among the rule errors:
  1. Step 1, the deputy's later speech on a question (the reply to the government's answer): read from a prepared text after a short opening, but the rule calls it spontaneous (9 cases).
  2. Rows 2.1 and 2.2: the speaker reacts to earlier speakers in the same debate, but the rule calls it prepared (4 cases).
  3. Row 2.7: the deputy reads the illustration of their own ordine del giorno, but the rule calls it spontaneous (4 cases).
- Manuel's decision (2026-12-02):
  - Pattern 1: the rule is changed so that these speeches become `other.unclear` (removed from both groups), not `prepared`. Reason: the change is based on the same labels that evaluate it, so removing a doubtful group is more prudent than moving it to the other group.
  - Pattern 2: not correctable with a heading-based rule (same heading); reported as a limitation.
  - Pattern 3: row 2.7 was already settled by the pre-set decision rule (uncertain; main test reported with and without it); not reopened, reported as further evidence that the row is weak.

