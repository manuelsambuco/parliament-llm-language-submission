<!-- tool: Claude Code on the web (CLI 2.1.337); model: claude-opus-5-5 (configured and last served, per get_session; effort high); script: src/39_run2_check.py; run 2 (blind to run 1) -->

# Run 2: check of stages 0-7

Independent script; reference values from the run-2 results files at commit 092dd12 (rule 22). Each line says whether the check was run (code executed here) or traced (code read).

## 1. data/README.md rules on speeches.csv (run)

| rule | result | violating rows |
|---|---|---|
| 1 | pass | 0 (duplicated speech_id) |
| 2 | pass | 0 (empty speaker_id or sitting_id) |
| 3 | pass | 0 (sitting_id not in sittings.csv) |
| 4 | pass | 0 (date outside its legislature or differs from the list page) |
| 5 | pass | 0 (period does not match the date) |
| 6 | pass | 0 (n_tokens < 150) |
| 7 | pass | 0 (role not deputy) |
| 8 | pass | 0 (speakers with more than one half) |
| 9 | pass | 0 (bad label) |
| 10 | pass | 0 (marker_rate not empty (src/07 leaves it empty; run 2 computes markers in data/derived/run2_analysis.csv)) |
| 11 | pass | 0 (sampled sittings with no speech: 7, of which listed with a reason in results/03_sittings_without_speeches.csv: 7) |
| 12 | pass | 0 (cells in columns other than text, stage_directions, phase containing a token equal to a token of a speaker's name; the token is not reported, rule 24) |
| 13 | pass | 0 (bad paren_type or label not classified in label_classes.csv) |
| 14 | pass | 0 (non one-to-one ids) |
| 15 | pass | 0 (non-numeric speaker_key) |

## 2. Sample B and marker counts, recomputed (run)

- FROZEN words found in plan.md: 50
- Sample B: 57 deputies, 1687 prepared/spontaneous speeches; analysis file: 57 deputies, 1687 speeches; same speech_ids: True
- Marker counts equal to the analysis file: 1687 of 1687; total markers 21799
- results/31 at 092dd12 reports the model sample as 1687 speeches, 57 deputies: True; recomputed: 1687 speeches (57 deputies)

## 3. Headline numbers refitted (run; IRLS with explicit dummies, lstsq for OLS)

| number | check value | results file value | abs. difference |
|---|---|---|---|
| descriptive, late (log) (results/32) | 0.201657 | 0.201700 | 4.3e-05 |
| descriptive, SE of late (results/32) | 0.038866 | 0.038900 | 3.4e-05 |
| main, late x prepared (log) (results/33) | 0.040735 | 0.040735 | 2.3e-15 |
| main, SE of late x prepared (results/33) | 0.058360 | 0.058360 | 1.4e-16 |
| additive, late x prepared (results/37) | 0.157853 | 0.158000 | 1.5e-04 |
| additive, SE of late x prepared (results/37) | 1.323241 | 1.323000 | 2.4e-04 |

Results files print 4 decimals (3 for the additive model), so differences up to 5e-5 (5e-4) are rounding.

- exp(b) − 1 of late x prepared: +4.16%, 95% CI -7.10% to +16.78%.

## 4. Period labels shuffled within deputy (run; 500 draws, seed 20595)

- Descriptive late: observed +0.2017; shuffled mean +0.0011, SD 0.0313; share of shuffled values >= observed: 0.000.
- Main late x prepared: observed +0.0407; shuffled mean -0.0564, SD 0.0521; share of shuffled |values| >= |observed|: 0.646.
- Reading: with periods shuffled the descriptive rise disappears (shuffled mean near 0) and the observed rise lies in the far tail; the observed late x prepared lies inside the shuffled distribution.

## 5. No post-29 Nov 2022 speech text in run-2 outputs (run, and traced)

- Run: 69310 60-character pieces of the 6253 post-cutoff speeches searched in 16 run-2 results files: 0 found.
- Traced: src/30-38 read the text column only in src/31 (marker counting) and write no text; data/derived/run2_analysis.csv has no text column. src/39 (this script) reads text only to count markers and build the probes, and prints neither.
- Test half before FROZEN: run 2 started after the list was FROZEN (plan.md, 3 Dec 2026).

## 6-7. Choices not in plan.md and sources of every number

Listed in results/39_run2_summary.md (traced from src/30-38).
