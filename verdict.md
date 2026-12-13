Fix review: merge d74d57981bb8fad664085d8968a9fd5996fc5d8a

bus-nonce: 48b35e348ff960a4dddd3f87edc26547
pending-ci: gate

Round 2: a delta review over the reviewed head bbcb35e003a013a22cbc5801651ad7766ac2d50d (review packet `## Review scope: delta`).

## Scope

The PR's own delta since bbcb35e003 is commits 93b7434ca1, 0cdf11cf09, abe93db55d, 1939840d8f and 270be0e3d3. The rest of the range is main merges (884ac91c80), and `git merge-tree` resolves them without conflict.
- Production delta: coordinator.py:1113 `_closed_carrying_lower_zone`. The gate also requires `learner_room_unread(ctx._config) is None`, and only the docstring changes besides.
- Widened (fix-review.md step 12): `custom_components/heatpump_optimizer/coordinator.py` `_async_learn_heat_span` and `heat_energy.close_span`.
  - Risk examined: the new gate stops the carry on two-zone installs with no indoor entity. A counter span opened there would then anchor at the stand-in again, which is the reviewed behaviour the M10 check pins.
  - Finding: no reader is affected. `close_span` uses the anchor state only for the fabric interval it hands to the house and lower learners (heat_energy.py:693-698, gated on `ev.clean["house"|"lower"]`). The house learner's `raw` freeze is `learner_room_unread(config, rooms.whole_since(...))` (coordinator.py:5657). On two zones `whole_since` is None (thermal_model.py:1626), so that freeze equals the carry's argument-less call and leaves no span clean. The lower learner returns at once with no lower sensor (coordinator.py:5801). The COP fold reads counter deltas, not the anchor.
  - Conclusion: on the install class the gate now excludes, the baseline is byte-for-byte the merge base's, and nothing reads its lower zone.

## Evidence

- Previous block 1, class-open on the heat-counter span axis: resolved.
  - The reviewer's M10 at this head (span anchor rewritten to the stand-in in `_async_learn_heat_span`) gives `1 of 176 FEATURE CHECKS (MODEL SEAM) FAILED`, the span check `two-zone, no lower sensor, heat counter: (21.0, 22.4)` (`ev/mutant_M10.txt`).
  - Unmutated control: `ALL 176 FEATURE CHECKS (MODEL SEAM) PASSED` (`ev/mutant_control.txt`).
- Previous block 2, the companion harness timed a missing symbol: resolved.
  - `dev/audit/harnesses/twozone_lower_carry.py` (sha1 7f00fb2633325077b009f8cd0d3978ba5733f97d, as the body states) hooks `_closed_carrying_lower_zone`.
  - `--power 1.43 --cycles 96` at the head (`ev/companion_head_96.txt`):
    - replays 0 / 95 / 0 for lower / no_lower / no_lower_no_indoor, matching the body exactly.
    - carry 0.029 / 0.571 / 0.026 ms. The body has 0.026 / 0.396 / 0.020. My run shared 4 cores with four features_model runs, and the body states its times are load-bound upper bounds, so the replay count is the figure that reproduces.
- Previous residual M9 (outdoor input of `_replay_interval`): built and killed.
  - The M9 mutant at the head fails `every fabric replay ... reads the opening state's outdoor, -9, not the current -5  [[-5.0, -5.0, -5.0]]` (`ev/mutant_M9.txt`).
- Previous follow-up (a replay with no reader on no-indoor installs): built.
  - Dropping the new `learner_room_unread` conjunct (mutant MG) fails the matrix check (`ev/mutant_MG.txt`), so the gate is pinned.
  - Finder harness `dev/audit/rounds/round11/D12-survey-p3/lower_floor_no_indoor.py --power 1.43 --cycles 96` at the head (`ev/finder_head_P1.43.txt`), which reproduces the body's Null-control column for this head:
    - no_lower_sensor: `replays=0`, `house_scale=1.0000`, `model_lower_U=0.0700`.
    - indoor_no_lower: 0.9815, 190 replays.
    - indoor (null): 1.0000, 190 replays.
- Step 6 / D12: the gate adds the indoor-entity axis. The matrix rows `two zones, no lower sensor, no indoor` and `the same with a room list` assert the stand-in is kept and no replay runs, and MG kills them. No reachable row of the delta's axes is missing.
- Kernels: `cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_model.py` prints `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (`ev/kernels.txt`).
- Step 13: `git merge-tree --write-tree origin/main d74d57981b` exits 0 (`ev/merge_tree.txt`). origin/main is 884ac91c80, the merge base.
- Step 5: the three-dot diff over `VERSION`, the manifest, `RELEASE_NOTES.md` and `tests/golden` is empty.
- Step 14: `python3 tests/structure.py` at the head prints `STRUCTURE RATCHET PASSED`. The budget diff only lowers values (`class_excess_loc` 16836 -> 16833, `max_class_loc` 7552 -> 7539) and raises nothing.
- Round note: `vacuous_probe.py --head d74d57981b --base 884ac91c80 --body <PR body>` prints `VACUOUS-PROBE: PASS -- 2 changed production file(s); rule A 0, B 0, C 0 (3 line revert(s), 0 hand-owed)`.
- Step 7: the PR's REST head is d74d57981bb8fad664085d8968a9fd5996fc5d8a, the head reviewed.
- Step 11, CI:
  - The `gate` check-run 150879091618 concluded failure at 01:24Z. Its log line is `FAIL run(s) [49050439440] at this head are still being judged; their gate decides`, an edit-kind deferral to the push run's gate, not a test red.
  - `merge_train.py classify d74d57981b --pr 4252` read `WAIT d74d57981bb8fad664085d8968a9fd5996fc5d8a pending: gate red: none` on every poll from 01:48Z to 02:19Z (`ev/classify.txt`), so the verdict is returned with `pending-ci: gate`. At the final read, `tests / coverage` had concluded success and `pr-contract / pr-contract` was in progress (`ev/check_runs.txt`).
  - `tests / closures` (check-run 150878683141) concluded failure at 02:02Z on `python tests/closure.py no-copies`, with `COPY-CLAIMED: tests/debug_collect.py defines 'kept', which is production's slab_seed.kept` (`ev/closures_head_nocopies.txt`). This red comes from main, not from this PR. The same command fails with the same line in a worktree at origin/main 884ac91c80, and main's own `tests / closures` at 884ac91c80 concluded failure. The PR's three-dot diff touches neither `tests/debug_collect.py` nor `slab_seed.py`. classify reported `red: none` after it concluded.
  - review_packet's `head-ready` refusal comes from classify's GraphQL read being unavailable here, so the head was re-read over REST.

## Notes

- Note: figure: the body quotes `175` features_model checks. At this head (after the main merge) the unmutated count is 176. Carry: dismissed: paperwork, the count moved with main's merge and every quoted kill reproduces
- Note: root-cause-unanswered: tests / closures: the body's `## Red checks` does not name the head's `closures` red. It is main's own red (884ac91c80 fails `closure.py no-copies` on `tests/debug_collect.py`'s `kept` vs `slab_seed.kept`, which arrived with #4239's 85945b2d39), and this diff does not touch it. Carry: dismissed: inherited from main and owned by main's repair, not this PR's
