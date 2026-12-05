# tool: Claude Code on the web; model: claude-opus-5-5 (advisor session, 5 Dec 2026); script: src/29b_hand_check_summary.py; checks done by Manuel by hand against the original pages

# Hand check of 15 parsed speeches against the original pages

Sample: results/21_hand_check_sample.csv (src/29_hand_check_sample.py; 5 per period, seed 20595). Checklist filled in by Manuel: labels/hand_check_15.csv.

| check | yes | no |
|---|---|---|
| speaker_ok | 15 | 0 |
| start_ok | 14 | 1 |
| end_ok | 15 | 0 |
| nothing_missing_inside | 15 | 0 |
| stage_directions_removed | 15 | 0 |
| speech_type_plausible | 14 | 1 |

## Speeches with a 'no'

| check_no | speech_id | period | speech_type (rule) | failed checks | Manuel's note |
|---|---|---|---|---|---|
| 2 | 18-0443-0191 | pre | prepared | start_ok | The record starts at the resumption after a change of chair and omits the opening of the same voting declaration. |
| 5 | 18-0528-0052 | pre | procedural | speech_type_plausible | The intervention addresses the substance of an event and its social implications. It makes no procedural request. |
