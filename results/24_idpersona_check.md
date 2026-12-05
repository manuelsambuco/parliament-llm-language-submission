# tool: Claude Code on the web; model: claude-opus-5-5 (advisor session, 5 Dec 2026); script: src/29d_idpersona_check.py

# One idPersona per person across legislatures (full build)

- speakers in the lookup: 912; distinct normalised names: 911
- names with more than one speaker_id: 1
- of their speaker_ids, ids with at least one speech in speeches.csv: 0
- speaker_ids with speeches in both legislatures: 139

Reading: no person in speeches.csv appears under two speaker_ids by name, so no deputy is split into two ids, two halves or two samples by a change of idPersona. Limits: different spellings of one name are not caught; homonyms would show as false positives.
