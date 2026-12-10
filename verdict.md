Fix review: merge dbcb745c42ed0ddf1dd77201c6d86279f0d89ea7

bus-nonce: 505940ed21468870e04b6874d5dce329
pending-ci: tests / coverage-ratchet, tests / fast (3.14), tests / mutation, tests / typing, validate / validate-hacs (classify prints `pending: gate red: none`; the head's CI code run is queued)

Round 3 (delta over the reviewed head e5de5d12c3283141fcb76b7f41ee3cbf0a1ba87d).

## Findings

- Residual (round 1, unchanged): the clamp mutant `min(max_temp, <old formula>)` still survives tests/features_plan.py's R11-D17 span (not re-run this round; production code byte-identical). Carry: dismissed: carried from round 1, the body's own rejected alternative which still satisfies the documented max_temperature limit

## Evidence

- RESULT head: REST `pulls/4148` head.sha reads f9364d2b943ef6c16487d666b110168378264d9c, one commit past the dispatched dbcb745c (`ci: merge main`, parents dbcb745c and origin/main 6ece58f66e); `review_carry.py dbcb745c f9364d2b` prints `CARRY` (0 of 1 branch-only commits non-merge; ev/review_carry_dbcb_f936.txt). Measured at dbcb745c42ed0ddf1dd77201c6d86279f0d89ea7 in a detached worktree (ev/HEAD.txt); this verdict carries to f9364d2b by `app_approve.sh --carry`.
- RESULT previous block resolved: round 2 blocked only on main's inherited `governance / instrument-self-tests` reds. At this head `python3 -I dev/audit/harnesses/owner_only_channel.py` prints `OWNER-ONLY CHANNEL HELD` rc 0 (ev/owner_only_head.log) and `python3 -I tools/audit/check_scopes.py --self-test --repo .` prints `SELF-TEST passed (every perturbed scope refused)` rc 0 (ev/check_scopes_head.log).
- RESULT scope: `review_carry.py e5de5d12 dbcb745c` prints FRESH-REVIEW (4feca79382 re-records budgets; ev/review_carry_e5de_dbcb.txt), so this is a delta round. The own diff at each head against its merge base (2c2d7a2dc3 / 12c3eaaad8; ev/own_r.diff, ev/own_h.diff) differs only in hunk offsets, the claim-file context (the same three `valve_storage_*` claim lines under main's `claims-for: 10.2.6`), and `tests/structure_budgets.json` `class_excess_loc` 16928 -> 16927, `module_excess_loc` 21478 -> 21477 and `recorded_at`. optimizer.py, tests/features_plan.py, the D12 harness, closures.json and the delivery row are byte-identical.
- RESULT widen: main's production delta 2c2d7a2dc3..12c3eaaad8 under custom_components/ (5 files) names none of `_zone_setpoints`, `lower_setpoint`, `_power_fraction` or `max_temp`; no widening owed.
- RESULT structure: at the head `tests/structure.py` rc 0, `ok class_excess_loc 16927 <= 16927`, `ok module_excess_loc 21477 <= 21477` (ev/structure_head.log); at the base 12c3eaaad8 it measures 16928 / 21478 (ev/structure_base.log), so each -1 is the diff's own 3-line -> 1-line change, a downward move only.
- RESULT mutation at the head: `PYTHONPATH=tests/hastub python3 tests/features_plan.py` `ALL 166 FEATURE CHECKS (PLAN SEAM) PASSED` (ev/features_plan_head.log); reverting the line to the old `span + 1.0` formula fails `R11-D17-lower-setpoint-max` (lower max 24.0/26.0 above max 23/25), `1 of 166 ... FAILED` rc 1 (ev/mut_revert.log).
- RESULT vacuous-probe: `VACUOUS-PROBE: PASS -- 1 changed production file(s); rule A 0, B 0, C 0` against base 12c3eaaad8 (ev/vacuous_probe.txt).
- RESULT kernels: `cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_plan.py`: `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (ev/kernels.log).
- RESULT claims/version: head VERSION 10.2.6 equals claimed_drift `# claims-for: 10.2.6`; `git diff <base>...head -- VERSION manifest.json RELEASE_NOTES.md` is empty.
- RESULT merge: `git merge-tree --write-tree origin/main dbcb745c` exit 0 at origin/main 6ece58f66e (ev/merge_tree.txt).
- D12 matrix: unchanged from round 1 (production and test code byte-identical); not re-derived this round.
- CI: `merge_train.py classify` polled 08:43-09:12 UTC every ~65 s, last `WAIT f9364d2b943ef6c16487d666b110168378264d9c pending: gate red: none` (rc 3; ev/classify_f9364d2b.txt); dbcb745c itself has no check runs (superseded by the main merge), and run 48504993746 `CI code` at f9364d2b stayed `queued`. Returned with `pending-ci:` per the brief; the relay posts once green at the carried head.
- Not re-derived: the body's env_drift / closure-select figures (cite CI's gate).
