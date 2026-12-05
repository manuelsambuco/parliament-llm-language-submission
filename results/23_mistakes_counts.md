# tool: Claude Code on the web; model: claude-opus-5-5 (advisor session, 5 Dec 2026); script: src/29c_mistakes_counts.py; input: mistakes.md

# Agent mistakes logged in mistakes.md

- dated table rows: 171; approval rows (excluded): 7; **mistakes: 164**
- of which copied from the run-2 / run-3 logs: 11
- of which made by an advisor session (session task names the advisor): 69

## By error type

| error_type | n |
|---|---|
| claim.overstated | 48 |
| other.unclear | 42 |
| method.wrong | 27 |
| rule.broken | 13 |
| code.runs_but_wrong | 13 |
| choice.unasked | 13 |
| number.invented | 6 |
| data.changed_silently | 1 |
| data.parse_error | 1 |

## By who found it

| found_by | n |
|---|---|
| manuel_by_hand | 63 |
| fresh_session | 50 |
| agent_itself | 48 |
| check_script | 3 |

## Error type by who found it

| error_type | manuel_by_hand | fresh_session | check_script | agent_itself |
|---|---|---|---|---|
| claim.overstated | 22 | 16 | 0 | 10 |
| other.unclear | 22 | 11 | 1 | 8 |
| method.wrong | 9 | 13 | 0 | 5 |
| rule.broken | 1 | 2 | 0 | 10 |
| code.runs_but_wrong | 0 | 1 | 0 | 12 |
| choice.unasked | 7 | 6 | 0 | 0 |
| number.invented | 0 | 1 | 2 | 3 |
| data.changed_silently | 1 | 0 | 0 | 0 |
| data.parse_error | 1 | 0 | 0 | 0 |

## Who made it (advisor session vs other sessions) by error type

| error_type | advisor session | other sessions |
|---|---|---|
| claim.overstated | 25 | 23 |
| other.unclear | 19 | 23 |
| method.wrong | 13 | 14 |
| rule.broken | 2 | 11 |
| code.runs_but_wrong | 0 | 13 |
| choice.unasked | 7 | 6 |
| number.invented | 3 | 3 |
| data.changed_silently | 0 | 1 |
| data.parse_error | 0 | 1 |

## By date of the row (a proxy for the project phase)

| date | n |
|---|---|
| 2026-11-17 | 16 |
| 2026-11-18 | 3 |
| 2026-11-30 | 2 |
| 2026-12-01 | 4 |
| 2026-12-02 | 39 |
| 2026-12-03 | 31 |
| 2026-12-04 | 26 |
| 2026-12-05 | 43 |

## Extra counts (rule used in brackets)

- judgement errors (claim.overstated + method.wrong + choice.unasked): 88; found by the agent itself: 15
- advisor rows: 69; found by the advisor itself: 9; by Manuel: 44; by fresh sessions: 16, of which by the critic ('critic' in 'how detected'): 1
- worker rows (session does not name the advisor) other than code errors: 82; found by the agent itself: 27
- worker rows whose 'what happened' says the cause is also in the advisor's prompt (text "advisor's prompt"): 3
- rows by Codex sessions ('Codex' or 'GPT-6' in the model column): 7; by other (claude-opus-5-5) sessions: 157
- omissions ('what happened' starts with 'Omission'): 11; overstated claims: 48
- rows from reviews of drafts (session starts with 'Draft'): 24
- rows dated 18 Nov - 1 Dec: 9
- rows dated 5 Dec: 43; of which draft reviews: 24; critic findings ('critic finding' in session): 6
- entries in the section 'Choices the agent made without asking' (lines starting with '- '): 187
