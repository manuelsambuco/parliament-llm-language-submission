\# Manual checks, Phase 1



Checked by Manuel, by hand, against the original HTML reports on documenti.camera.it.

Report values taken from branch claude/jolly-allen-t3jd15, files results/01\_sitting\_counts.csv and results/02\_speech\_build\_counts.csv (made by src/02\_parse\_sample.py and src/03\_build\_sample\_speeches.py).

I chose which sittings and values to check; the agent did not suggest them.

Deputies are not named here (AGENTS.md rule 8).



\## A. PRESIDENTE turns per sitting



Column: n\_presidente\_turns in results/01\_sitting\_counts.csv.



Method: counted the paragraphs that start with a bold PRESIDENTE label on the HTML page. Ctrl+F was not used, because it also matches "Presidente" inside speeches.



| sitting | report value | my value | match |

|---|---|---|---|

| 19-0006 | 13 | 13 | yes |

| 18-0291 | 20 | 20 | yes |

| 19-0001 | 21 | 21 | yes |



Observation: two PRESIDENTE paragraphs separated only by a heading, with nobody speaking in between, count as two turns. Example in sitting 18-0291: "Il seguito del dibattito è rinviato ad altra seduta." then the heading "Sull'ordine dei lavori." then a new PRESIDENTE paragraph giving the floor to a deputy. This follows the turn definition (one turn per speaker label), and the report counts it the same way. No effect on the analysis, since presiding turns are excluded.



\## B. Distinct speakers per sitting, excluding PRESIDENTE



Column: n\_distinct\_speakers\_excl\_presidente in results/01\_sitting\_counts.csv.



Method: listed on paper every distinct speaker in the sitting, excluding PRESIDENTE, and counted them.



| sitting | report value | my value | match |

|---|---|---|---|

| 19-0005 | 2 | 2 | yes |

| 18-0455 | 12 | 12 | yes |

| 18-0314 | 33 | 33 | yes |



The column that includes PRESIDENTE (n\_distinct\_speakers\_all) gives 4, 13 and 35 for these sittings, because more than one person presides in a sitting.



\## C. Merging of turns split by a short PRESIDENTE turn



Rule checked: consecutive turns of the same deputy, separated only by a PRESIDENTE turn under 30 tokens, within the same agenda item, are merged into one speech.

Sitting: 18-0551, where the report shows 82 merges (checked against results/02\_speech\_build\_counts.csv), the highest in the sample.



Case 1, one merge. Deputy A (M5S) is speaking on the criminal justice reform. The deputy stops to apologise for being interrupted (a glass of water was brought), PRESIDENTE says "Succede a tutti…", and deputy A resumes the same argument. Nobody else speaks in between, same agenda item. Merge correct.



Case 2, a chain of four merges. Deputy B (MISTO-L'A.C'È) is speaking on the same bill. PRESIDENTE interrupts four times, calling the deputy to order ("Onorevole …!", "Sì, ma si possono scegliere le citazioni.", "Onorevole …", "ci provi. Vedrà che ci riesce. Prego."), and each time deputy B resumes the same speech, sometimes with a short reply to the chair first. Nobody else speaks in between, same agenda item. The five parts become one speech. Merge correct.



Why 18-0551 has so many merges: it is a heated debate in which the chair repeatedly interrupts speakers to call them to order, so single speeches are split into many turns.



Side effect to note: the merged speech includes the deputy's short replies to the chair ("È una citazione, Presidente") and asides ("Mi hanno portato dell'acqua"). These are the deputy's own words, so they stay in the text, but they are spontaneous fragments inside prepared speeches.



\## What these checks do not cover



\- 6 values for counts (A and B), out of 10 sittings x several columns; the other values were not checked by hand.

\- Merges were checked on 2 cases in one sitting only; I did not check that every one of the 149 merges is correct.

\- Token counts and stage-direction removal were checked by the agent's independent second script (results/02\_stage\_direction\_check.csv), not by me.

