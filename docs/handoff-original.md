devo svolgere un progetto per l'università, ti fornisco le istruzioni e delle slide del prof per capire come ragiona e su cosa si incentra il lavoro. questa è la mi aidea e il mio contesto. dimmi come procedere e cosa migliorare



\# Project context: AI-style language in the Italian Parliament



Handoff file for a fresh Claude Code session. Read it together with the course brief (`Individual-AI-Project-Brief.pdf`, in this folder). \*\*If the two conflict, the brief wins on grading and rules; this file wins on the research question and design.\*\*



Status when this file was written (16 Nov 2026): question chosen, sources located, nothing downloaded, no code written.



\---



\## 1. What this is



\- \*\*Course:\*\* 20595 Business Analytics, Bocconi (MSc DSBA), Prof. Abhinav Pandey. Individual AI project.

\- \*\*Student:\*\* Manuel. Strong in R and statistics (sampling, survey methods), intermediate Python, still learning SQL and ML. Wants direct, concise answers and to be told plainly when something is not useful.

\- \*\*Language:\*\* talk to Manuel in the language he writes in (usually Italian). Write all project files in English.

\- \*\*Task in one line:\*\* use an AI agent to analyse a dataset, and hand in (a) the analysis and (b) a record of where the agent went wrong and how that was found out.



\### Grading (from the brief)



| Axis | What is marked | Weight |

|---|---|---|

| Analysis | Fits the data and the question; results interpreted correctly | 50% |

| Reflection | What went wrong, why, and what it implies for relying on the agent | 30% |

| Verification | What was checked, how, against what; evidence the output was tested, not accepted | 20% |



Half the grade is about catching your (the agent's) mistakes. Do not hide them, smooth them over, or silently fix them: every error, wrong assumption and unasked-for choice goes into `mistakes.md` with how it was detected.



\### Tool note



The brief is written for OpenCode with specific free models. Manuel is using Claude Code instead. Consequences:



\- Everything the brief says about `AGENTS.md` applies to your standing-instructions file. Keep the rules in `AGENTS.md` as the brief names it, and make sure your own instructions file loads them.

\- Work in plan mode first on every task; only build after Manuel agrees with the plan.

\- The brief asks for the main question to be re-run "in a fresh session or with the other free model". Here that means a fresh session with no memory of the first run, and ideally one run with a different model. Ask Manuel which.

\- Record the model name and version for every output (brief, privacy rule 5).



\---



\## 2. Research question



\*\*After ChatGPT's release, did speeches in the Italian Chamber of Deputies shift towards LLM-typical vocabulary? By how much, and for which deputies?\*\*



\- We cannot observe AI use. We observe language. The result is a proxy for \*AI-influenced language\*, not a count of AI-written speeches. Never write "X% of speeches were written by AI".

\- \*\*Theory:\*\* deputies and staff increasingly draft floor speeches with LLMs, which leaves a measurable lexical footprint.

\- \*\*Result that would prove it wrong:\*\* among deputies who sat both before and after ChatGPT, the rate of pre-registered marker words in prepared speeches does not rise relative to (a) their own pre-period trend and (b) the placebo distribution from fake launch dates.



\### Key dates



| Date | Event |

|---|---|

| 23 Mar 2018 – 12 Oct 2022 | XVIII legislature |

| 13 Oct 2022 | XIX legislature begins |

| 30 Nov 2022 | ChatGPT public release |

| 31 Mar – 28 Apr 2023 | ChatGPT blocked in Italy by the privacy authority |

| 31 May 2023 | Senator Marco Lombardo reads a speech written entirely by GPT-4 in the Senate, then reveals it |



The legislature changed seven weeks before ChatGPT launched. Speaker composition, majority/opposition roles and the number of deputies all changed at almost the same time as the treatment. This is the main identification problem (section 5).



\---



\## 3. Prior work (benchmarks and methods)



| Source | What it gives us |

|---|---|

| Suvanto, McGlinchey, Barclay \& Wahde (2026), "Detecting undisclosed LLM-generated content in parliamentary texts", arXiv:2606.14209. Data: doi 10.5281/zenodo.20611280 | Closest study. UK and Sweden only, written motions only (no spoken speeches, no Italy). Interpretable linear n-gram classifier trained on pre-LLM texts vs LLM rewrites generated from summaries. By 2026 about 15% of UK and 9% of Swedish motions had at least one flagged paragraph; full-text rates were 2.1% (UK) and 6.5% (Sweden). False-positive rates 4–6%. Short texts are less reliable. |

| Kobak et al. (2025), "Delving into LLM-assisted writing in biomedical publications through excess vocabulary", arXiv:2406.07016 | Excess-vocabulary method: compare observed word frequencies with the pre-LLM trend. Lower bound of 13.5% of 2024 PubMed abstracts. |

| Pimlico Journal / PoliticsHome analyses of Hansard (2025) | Single-phrase evidence: "I rise to speak" went from 231 uses in 2024 to 635 in the first months of 2025. Shows the footprint exists in spoken parliamentary text. |

| Pagella Politica, "Che cosa succede quando un parlamentare apre ChatGPT" | Italian MPs on record saying they use AI to draft floor speeches. Qualitative support for the theory. |

| Brief, reading set B (Bertran et al.; Alizadeh et al.; Galiani et al.; Kohler et al.; Gu et al.) | Why agent-run analyses disagree and what errors analysts miss. Use for the reflection section. |



As far as a search on 16 Nov 2026 could tell, nobody has published this for Italy. Do not claim novelty in the write-up without re-checking.



\---



\## 4. Data



Both chambers publish full verbatim transcripts (\*resoconti stenografici\*) of every plenary sitting, free. \*\*Use the Chamber of Deputies only.\*\*



| Source | Content | Status |

|---|---|---|

| `https://www.camera.it/leg19/207` | Sitting list for the XIX legislature by month; full stenographic report per sitting in HTML, PDF, ePUB. Sitting numbers had reached 705 in Nov 2026. | Verified to exist |

| `https://www.camera.it/leg18/207?annomese=2019%2C7` | Same for the XVIII legislature (change year/month) | Verified to exist |

| `https://documenti.camera.it/leg18/resoconti/assemblea/html/sed0220/stenografico.htm` | Per-sitting HTML, sequential sitting number in the URL | Verified for leg18. \*\*The leg19 equivalent is an assumption: test it.\*\* An XML format is listed on the leg18 detail page; check whether it exists for leg19. |

| `https://dati.camera.it/en/dataset/5315` | Open data "Sittings and stenographic reports of the XIX Legislature", RDF zip (`seduta-19.rdf.zip`), CC BY-SA 4.0. Related datasets: "Interventi della XIX Legislatura", "Interventi delle legislature precedenti", "Dibattiti e discussioni". SPARQL endpoint at `http://dati.camera.it/sparql`. | Exists. \*\*Unknown whether it holds speech text or only metadata and links.\*\* Likely metadata (speaker, date, link), useful for speaker and party-group matching. |

| ItaParlCorpus, doi 10.7910/DVN/KUARWD (Cova 2025, Italian Political Science Review) | Clean corpus of Chamber plenary speeches 1948–2022 with speaker and party | Verified. Ends in 2022: use only as a cross-check of our parser on the pre-period, not as the baseline. |

| IPSA corpus (Frasnelli \& Palmero Aprosio, LREC-COLING 2024) | Both chambers, built by OCR of PDFs | Coverage period unknown |

| ParlaMint 5.0 | Senate, ends mid-2022 | Not useful |

| Senate: `https://www.senato.it/lavori/assemblea/resoconti-elenco-cronologico?year=2025` | HTML and PDF per sitting since 1996 | Out of scope, except the Lombardo speech (31 May 2023) as a single validation text |



\### Data rules



\- \*\*Build both periods from the same source and the same parser\*\* (the per-sitting HTML or XML for leg18 and leg19). Mixing ItaParlCorpus (pre) with our own scrape (post) would create an artificial break exactly at the treatment date.

\- Proposed window: sittings from Jan 2019 to the latest available. Confirm with Manuel.

\- Download politely: one request at a time with a delay, cache every raw file in `data/raw/`, never re-download what is cached, log failures.

\- `data/raw/` is never edited. Everything derived goes in `data/derived/`.

\- The transcript is an edited record produced by the Chamber's stenographic office, not the raw audio. State this limitation in the write-up.



\### Privacy (brief, rule 2)



Deputies' names are personal data. In `data/derived/`, replace speaker names with stable IDs and keep a separate lookup file that is never printed into the conversation. Keep party group, legislature, role. Scripts must not print names. \*\*In all results and the write-up, report at group or aggregate level; never name an individual deputy as a presumed AI user.\*\* If Manuel is unsure whether public on-the-record speeches fall under the rule, he should ask the professor.



\---



\## 5. Design



\### Unit and outcome



\- \*\*Unit:\*\* one speech by one deputy in one sitting. Exclude the presiding officer's procedural turns, interruptions, and anything under about 150 words (confirm threshold; short texts are unreliable).

\- \*\*Outcome:\*\* marker words per 1,000 tokens in the speech.

\- \*\*Speech type:\*\* \*prepared\* (general discussion, vote declarations) vs \*spontaneous\* (points of order, short replies). The classification rule must be written down before analysis and hand-checked.



\### Measurement: two marker lists



1\. \*\*Synthetic markers (primary, confirmatory).\*\*

&#x20;  - Sample about 300 speeches from 2019–2021, stratified by party group and length.

&#x20;  - For each, produce a short summary, then have an LLM write a full speech from the summary.

&#x20;  - Compare human originals with synthetic versions using a regularised log-odds ratio; keep the top style words and bigrams that the model overuses. Drop topic words by rule.

&#x20;  - \*\*Freeze the list in `plan.md` before any post-2022 text is read.\*\* Log model name, version, prompt and seed for every generation call.

&#x20;  - Which model generates the speeches is an open decision (section 8). It must be scripted and reproducible.

2\. \*\*Excess vocabulary (secondary, exploratory).\*\*

&#x20;  - For each word, fit the 2019–2022 frequency trend, project it forward, and compute the excess in 2024–2026.

&#x20;  - This looks at post-period data by construction, so label everything from it as exploratory.

&#x20;  - Manuel reviews the list by hand to remove topic words (for example "resilienza" is driven by the PNRR, not by LLMs).



\### Estimation



\- Event study by quarter of the marker rate, with deputy fixed effects.

\- Main estimate: difference-in-differences, prepared vs spontaneous speeches, before vs after 30 Nov 2022, deputy fixed effects, standard errors clustered by deputy.

\- Heterogeneity (exploratory): party group, majority vs opposition, age band, seniority, gender.

\- Run the main analysis twice, as the brief requires: once step by step with Manuel approving each step, once autonomously. List every choice made without asking.



\### Threats and fixes



| Threat | Fix |

|---|---|

| New legislature in Oct 2022 changed who speaks | Restrict the main sample to deputies present in both XVIII and XIX; compare each with themselves |

| Majority/opposition roles flipped | Control for role; show results separately |

| Topic drift (PNRR, wars, energy) | Style words only; drop topic words by a written rule |

| Generic time trend in political language | Prepared vs spontaneous comparison; placebo launch dates (for example Nov 2019, Nov 2020) |

| Humans now imitate LLM style | Interpret as AI-influenced language, an upper bound on AI-written text |

| Marker list is bad | Validation below |

| Parser errors (wrong speaker, merged turns) | Hand-check a random sample; cross-check pre-period counts against ItaParlCorpus |

| ChatGPT ban, April 2023 | Too short to exploit; mention only |



\### Validation of the measure



\- Pre-2022 speeches: the marker rate distribution gives the false-positive baseline.

\- Held-out synthetic speeches: should score high.

\- Lombardo's GPT-4 speech (Senate, 31 May 2023): a known positive. Report where it falls in the distribution.

\- Compare the headline with Suvanto et al.'s UK and Sweden figures and explain the gap; do not expect a match (different language, text type, method).



\---



\## 6. Folder layout and files (from the brief)



```

my-analysis/

├── AGENTS.md          standing rules for the agent

├── plan.md            question, theory, the test, the falsifier, frozen marker list, model names

├── mistakes.md        where the agent went wrong and how it was found out

├── data/README.md     every column, its meaning, its units

├── data/raw/          downloaded transcripts, never edited

├── data/derived/      everything code produces

├── src/               scripts, numbered in run order

└── results/           every table and figure, each made by one script

```



Python environment per the brief: `uv`, with `pandas`, `statsmodels`, `matplotlib`. Add packages only when needed and say so.



\### Standing rules (brief's starter rules plus project rules)



\- Never modify anything in `data/raw/`.

\- After every filter, merge or drop, print the number of rows and the reason.

\- Every number in a write-up comes from a file in `results/`; name the script that made it.

\- Follow `plan.md`. Ask before changing anything in it, and list every analysis choice you make.

\- Fix random seeds, and log the prompt, output and model name of every model call.

\- No causal claims unless the design supports them. Say "I am not sure" when you are not.

\- Never print or report individual deputies' names; aggregate to group level.

\- Never ask a model "was this written by AI?" as a measurement. It is unreliable and not auditable.

\- Do not read post-2022 text before the primary marker list is frozen in `plan.md`.

\- One task per session. Write what you learned into a file before ending a session.

\- Add a rule here every time a mistake should not be repeated.



\---



\## 7. Work plan



Stop and ask Manuel at every checkpoint (marked \*\*STOP\*\*).



| Phase | What happens | Output |

|---|---|---|

| 0. Setup | Create the layout, `AGENTS.md`, empty `plan.md` and `mistakes.md` | Folder ready |

| 1. Feasibility | Download 5 sittings from leg18 and 5 from leg19. Test the leg19 URL pattern and the XML option. Open the dati.camera.it zip and report what it contains. Parse speaker, group, text. | Short data report. \*\*STOP:\*\* Manuel checks three claims by hand |

| 2. Plan | Write `plan.md`: question, theory, falsifier, sample, thresholds, speech-type rule, models | \*\*STOP:\*\* Manuel approves |

| 3. Prediction | In a fresh session, with only the design, predict the result. Save it. | `results/prediction.md` |

| 4. Data build | Full download and parse for the agreed window; pseudonymise; write `data/README.md` | Derived dataset, row counts logged. \*\*STOP\*\* |

| 5. Markers | Build and freeze the synthetic marker list | List in `plan.md`. \*\*STOP\*\* before reading post data |

| 6. Analysis | Event study, DiD, heterogeneity, placebo, validation. Workflow run, then autonomous run. | Tables and figures in `results/` |

| 7. Verification | See below | Evidence files |

| 8. Write-up | Draft the final project | Draft |



\### Verification Manuel does himself, without the agent



\- Recomputes the headline number in R from `data/derived/`.

\- Hand-checks a random sample of parsed speeches (speaker, group, boundaries) against the original pages.

\- Reviews the marker lists word by word.

\- Compares the fresh-session re-run with the first run and explains each difference.



Prepare clean inputs for these checks, but do not do them for him and do not tell him the expected answer in advance.



\### Write-up structure (mirror the weights)



1\. Question, why it matters, design, data.

2\. Results and correct interpretation, including limits.

3\. Verification: what was checked, how, against what.

4\. Reflection: where the agent failed, why, and what that implies for trusting it next time.



\---



\## 8. Open decisions (ask Manuel, do not assume)



1\. Submission deadline and required format and length of the final project.

2\. Whether the professor has confirmed that Claude Code is acceptable under the brief's model and privacy rules.

3\. Time window (proposed: Jan 2019 to latest) and minimum speech length (proposed: 150 words).

4\. Which model generates the synthetic speeches. Options under the brief: a local model through Ollama, or Google AI Studio's free tier. It must be scripted, fixed and logged.

5\. Whether to run the second, independent analysis with a different model or only a fresh session.

6\. Whether the Lombardo speech is used (it means parsing one Senate sitting).



\## 9. First message to act on



Start in plan mode. Read the brief and this file, then propose a plan for Phase 0 and Phase 1 only. Do not download or write anything until Manuel approves it.

