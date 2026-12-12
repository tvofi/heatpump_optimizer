Fix review: merge 17b56350cb7f88451e2188ab26dd2d815511ce2c

bus-nonce: 14707a0016cdfa2c20b1861958ae9a41
pending-ci: gate (classify WAIT 18:35-19:05 UTC, 'pending: gate red: none'; in progress: governance / instrument-self-tests, tests / arch-instrument, tests / browser, tests / closures, tests / coverage, tests / fast, tests / mutation, tests / replay, tests / typing)

Round 2, a delta review over bbcb35e003 (fix-review.md step 12). `review_carry.py bbcb35e003 17b56350cb` prints `FRESH-REVIEW`. Fixer commits in the delta: 93b7434ca1, 0cdf11cf09, abe93db55d, 1939840d8f. The rest is main merges (21b32a7d53 and the two merge commits).

## Findings

none

## Evidence

- Previous block 1 (heat-counter span axis) is resolved. Hand mutant M10 rewrites the span anchor in `_async_learn_heat_span` to the stand-in lower zone. At the head it fails `features_model.py` 1 of 175: `two-zone, no lower sensor, heat counter: (21.0, 22.4)` (`ev/mutants_b.txt`). The body's disposition is that the span keeps the carried zone, and the check pins that.
- Previous block 2 (companion harness) is resolved. `dev/audit/harnesses/twozone_lower_carry.py` now hooks `_closed_carrying_lower_zone` and counts `Lower zone carry` replays. Re-run at the head with `--power 1.43 --cycles 96` (`ev/companion_head.txt`), `replays=` reads lower 0 / no_lower 95 / no_lower_no_indoor 0, the same as the body. The wall times are 0.045 / 0.532 / 0.030 ms. That is higher than the body's 0.026 / 0.396 / 0.020, and both runs were on loaded cores; the body labels its times upper bounds.
- Previous residual M9 is resolved. M9 changes line 1094 to read `_ctx_of(coord)._current_state.outdoor_temperature`. It fails 1 of 175: `every fabric replay ... reads the opening state's outdoor ... [[-5.0, -5.0, -5.0]]` (`ev/mutants_b.txt`).
- Previous follow-up (a replay with no reader) is resolved by the new gate `learner_room_unread(ctx._config) is None` at coordinator.py:1111. Reverting that gate fails the matrix check (`ev/mutants_a.txt`). In the finder harness at the head, the `no_lower_sensor` arm reads `replays=0` with `house_scale=1.0000` and `model_lower_U=0.0700` (`ev/finder_head.txt`), matching the body's table. `indoor_no_lower` reads 0.9815 / 190 replays and `indoor` (null) reads 1.0000 / 190, both as in the body.
- Production delta, widened check (step 12) on coordinator.py `_closed_carrying_lower_zone` and its readers. The risk: the new gate could stop the carry on an install where a reader still folds. Read at the head:
  - Without an indoor entity, `learner_room_unread(config)` (rooms_whole=None) returns the freeze.
  - The house learner (5658) passes `rooms.whole_since(..., two_zone)`, which is None on two zones. So the house learner is frozen in the same set, and per the #2508 comment that leaves no counter span clean.
  - `_async_learn_lower_floor_loss` returns early with no lower sensor.
  - So no reader folds where the gate stops the carry. The span's COP fold reads counter deltas, not the anchor.
- Mutation proof: control `ALL 175 FEATURE CHECKS (MODEL SEAM) PASSED`. The gate revert, M9 and M10 are each killed, each for the reason the fix states. The four new ledger pins (1939840d8f) are consistent with those kills.
- Round note: `vacuous_probe.py --head HEAD --base 7f730058b1` prints `VACUOUS-PROBE: PASS -- 2 changed production file(s); rule A 0, B 0, C 0 (3 line revert(s), 0 hand-owed)` (`ev/vacuous_probe.txt`).
- Kernels: `cloud-setup.sh --kernels ... tests/features_model.py` prints `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (`ev/kernels.txt`).
- Steps 4-5: three-dot from 7f730058b1, `VERSION`, the manifest, `RELEASE_NOTES.md` and `tests/golden` are untouched (`ev/cheap.txt`).
- Step 14: budgets only fall (`class_excess_loc` 16855 -> 16852, `max_class_loc` 7568 -> 7555), and `tests/structure.py` prints `STRUCTURE RATCHET PASSED`.
- D12: the matrix's no-indoor rows (with and without a room list) and the span rows are present. The gate revert reddens the matrix check.
- Step 13: `git merge-tree --write-tree origin/main 17b56350cb` exits 0, and the ledger driver prints `resolved` for `tests/structure_budgets.json` and `tests/closures.json`.
- Step 7: the PR's REST head is 17b56350cb7f88451e2188ab26dd2d815511ce2c, the head measured.
- CI: `merge_train.py classify 17b56350cb --pr 4252` printed `WAIT ... pending: gate red: none` on every poll from 18:35 to 19:05 UTC (`ev/classify.txt`), with no red, hence `pending-ci`. review_packet refused `head-ready` because classify's GraphQL read is unavailable here; the head was re-read over REST.
