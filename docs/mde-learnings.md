# MDE of the main test, derivation half (session B): what was done and learned (3 Dec 2026)

Session: Claude Code on the web, CLI 2.1.335, model claude-opus-5-5 (configured and last served, per get_session; effort medium). Branch `claude/sweet-turing-fjc0cj`, from cc1dd8e (= origin/main, checked with `git fetch`).

## Done

1. Offline rebuild: `env -u UV_NATIVE_TLS uv run python src/04_full_download.py --offline` (exit 1 as expected, 18-0474 missing, requests made this run: 0), `05_full_parse.py`, `07_full_build.py`. speeches.csv SHA-256 `64b778d4d5a328af…` (same prefix as recorded). `git status` clean afterwards.
2. New `src/19_mde_derivation.py`. Checks, all run (not traced): test-half rows discarded on the `half` field before any other field is used; half recomputed from `speaker_key` for the 400 kept speakers, 0 in the test half; 50 frozen words read from plan.md at HEAD; token count = `n_tokens` for 2,114 / 2,114 speeches; design full rank; IRLS converged (6 iterations); the manual cluster sandwich matches statsmodels' own cluster SE (rel. diff < 1e-6).
3. Filters (rule 2): 12,436 → 5,965 (derivation half) → 2,771 (main sample) → 2,114 (prepared or spontaneous) → 2,114 (deputies with zero markers: none).
4. Result (`results/11_mde_derivation.md`): SE of late × prepared 0.0751 (G/(G−1)); MDE on the log scale 0.2103; **proportional MDE 23.4 %, against a threshold of 8 %**. R-fixest-style SE 0.0752 (23.4 %); statsmodels default 0.0770 (24.0 %). The coefficient, p-value and rates were never printed or written.
5. Two runs: `results/11_mde_derivation.md` SHA-256 `3ded0de0…`, stdout `f6e8f0ed…`, identical.
6. `docs/minimum-effect-decision.md`: one MDE line added under item 2; Manuel's text unchanged (the "Threshold: ____" line was left as it was, as instructed; the threshold is in plan.md). `plan.md`: one Models row, nothing else (diff checked).

## Learned

1. **The test, as designed, is underpowered for the 8 % threshold.** The MDE (23.4 %) is about three times the threshold, and it is optimistic for the test half (selection raises counts on the derivation half). Per docs/minimum-effect-decision.md item 3, this must be stated before the test half is read. A null on the test half will very likely be inconclusive for effects of 8–20 %; the confidence interval, not the point estimate, will say what it rules out.
2. **Identification is thin.** Only 12 of 95 deputies have both prepared and spontaneous speeches in both pre and late; 20 have a single type. Spontaneous speeches come from 42 deputies in pre and 33 in late. With deputy fixed effects, the late × prepared contrast rests mostly on a small group of deputies. With 95 clusters but few deputies carrying the within-deputy contrast, the clustered SE may be too small (few effective clusters). I am not sure how large this bias is; a wild cluster bootstrap would be the check, and it is not in plan.md.
3. Recompute in R: `fixest::fepois(y ~ late + ramp + prepared + late:prepared + ramp:prepared + side | speaker_id, offset = ~log(n_tokens), cluster = ~speaker_id)` should give SE ≈ 0.0752 (fixest default ssc). The marker count `y` is not saved anywhere; it must be rebuilt from the frozen list with the same tokenisation.
4. The local `origin/main` ref can be stale in a fresh container: run `git fetch` and `git log HEAD..origin/main` before saying a branch is ahead (mistakes.md).
5. Structure inspections must filter `half = derivation` first, even when they print counts only (mistakes.md).

## Not done

- The MDE of the model without codebook row 2.7 (Manuel's choice: main model only).
- Any power or SE computed on the test half.
