# tool: Claude Code on the web; model: claude-opus-5-5 (advisor session, 5 Dec 2026); script: src/29e_rule_checks_17_19.py; input: data/derived/speeches.csv

# data/README.md rules 17-19 on the full build

Speeches: 12436; speakers: 796.

| rule | check | result |
|---|---|---|
| 17 | speeches with an empty `group` (report) | 13 of 12436 |
| 18 | `agenda_id` not matching A + three digits | 0 (pass if 0) |
| 19 | speeches whose `in_main_sample` differs from 'speaker has a pre and a late speech' | 0 speeches, 0 speakers (pass if 0) |

Values of `in_main_sample`: {'False': 6345, 'True': 6091}.

Empty `group` by legislature and period: 18/pre: 11, 19/late: 2.
