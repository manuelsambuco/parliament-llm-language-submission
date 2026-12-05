# Hand-label round 2: labelling guide

Written on 2026-12-01, before Manuel opened `labels/hand_labels_round2.csv` and before any round-2 label was given. Agreed with Manuel and written down by the advisor agent session. It details the "delivery" criterion of `docs/hand-labelling-notes.md`, section 3b, and is used unchanged from the first to the last round-2 label.

## The deciding question

**Were these words read from a text written in advance?** It does not matter whether the ideas were planned; what matters is how the words were delivered.

## Procedure, in order (the first "yes" decides)

1. **Is it about how the sitting is run, not about the substance?** Order of business, points of order, quorum, voting modalities, time allocation, suspensions. → `procedural`
2. **Is it a list of opinions on amendments or ordini del giorno** ("parere favorevole", "invito al ritiro", reformulations), read by the relatore or another deputy? → `other.unclear`. It is a formulaic list, not a speech written by the speaker. Same choice as in round 1 (speech 18-0243-0173).
3. **Is the body of the speech evidently read from a written text?** At least two of these signals:
   - long, complete, well-built sentences with subordinate clauses, no false starts;
   - explicit structure: "in primo luogo… in secondo luogo… infine", points in order, ordered transitions;
   - precise data: numbers, dates, articles of law, verbatim quotations;
   - formal register from start to end;
   - no reference to what has just happened in the chamber, apart from the opening greeting.

   → `prepared`
4. **Are the words improvised and do they react to something that has just happened in the chamber?**
   - Signals of improvised speech: repetitions, self-corrections, broken sentences, "cioè", "diciamo"; rhetorical questions or questions to people present ("collega, lei ha detto…"); answers to interruptions.
   - Signals of reaction: "poco fa", "come ha detto il collega", "il parere appena espresso", "il sottosegretario ha risposto", a reply to an attack.

   → `spontaneous`
5. **Are the words improvised but not reacting to anything** (planned content, delivered off the cuff)? → `other.unclear`
6. **Cannot tell whether it is read or improvised?** → `other.unclear`. Do not guess.

## Mixed cases

| Case | Label |
|---|---|
| Short improvised opening ("Ringrazio il sottosegretario, ma…") followed by a read text | The **longer part** decides: if the body is read, `prepared` |
| Long improvised reaction containing a short read quotation | `spontaneous`: a quotation does not make the speech read |
| Reply to a government answer, but read from a prepared text | `prepared`: the words were written |
| Commemoration read from a text | `prepared` |
| Half read, half improvised, no prevailing part | `other.unclear` |

## Things to keep in mind

- The reports are cleaned up by the stenographers: hesitations often disappear. Do not expect perfect spoken language; decide on several signals together.
- Do not judge by topic, party, length alone, or agreement with the speaker.
- Do not try to guess the debate phase: look only at how the words are written.
- If a case fits no rule, do not invent a new rule mid-way: use `other.unclear` and note the `speech_id`.

## How to work

1. Top to bottom, without sorting or filtering.
2. Never go back to change a label already given.
3. Only the four labels, lower case: `prepared`, `spontaneous`, `procedural`, `other.unclear`.
4. Keep a notepad with the `speech_id` of doubtful cases and the total time.
5. Save as "CSV UTF-8".
