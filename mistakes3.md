# Run 3 error log

| Date | Stage | Error type | What happened | Who found it | What was done |
| --- | --- | --- | --- | --- | --- |
| 2026-12-04 | Input review | rule.broken | Read permitted power reports beyond their power sections, exposing sample counts and methodology. No prior-run estimates or marker rates were shown. | Codex | Disclosed the scope error and limited the analysis script to extracting the designated power rows. |
| 2026-12-04 | Runtime setup | other.unclear | Tried the default Python command before checking whether it was on the command path. | Codex | Used the bundled Python runtime with NumPy. |
| 2026-12-04 | Script setup | other.unclear | Attempted to write the script with a command longer than Windows allows. The command did not start. | Codex | Split the write into smaller sections. |
| 2026-12-04 | First execution | code.runs_but_wrong | Windows used a legacy console encoding and the script stopped when printing the first row-count message. No reports were written. | Codex | Set stdout to UTF-8 before running the analysis. |
| 2026-12-04 | Input verification | other.unclear | Git's default filtered hash made a byte-identical input appear to differ from the pinned commit by normalizing its line endings. | Codex | Compared hashes without Git's filters and checked the pinned blob. |
| 2026-12-04 | Report verification | other.unclear | Transcribed one verification hash incorrectly, which triggered a false mismatch for the main-test report. | Codex | Corrected the expected hash and verified that all eight reports matched the verification run byte for byte. |
