Fix review: merge 3410f56b30fcecbe138100a9d3d0313d470a23ca

bus-nonce: ed16975662420657ad481d710674ce6b
pending-ci: tests / closures, tests / coverage-ratchet, tests / lane-proofs, tests / graders-head-copy

Round 3 (delta over the reviewed head e5de5d12c3283141fcb76b7f41ee3cbf0a1ba87d).

## Findings

- Residual (round 1, unchanged): the clamp mutant `min(max_temp, <old formula>)` still survives tests/features_plan.py's R11-D17 span (not re-run this round; production line byte-identical). Carry: dismissed: carried from round 1, the body's own rejected alternative which still satisfies the documented max_temperature limit

## Evidence

- RESULT prior block resolved: round 2 blocked only on main's inherited instrument-self-tests reds. At this head `python3 -I dev/audit/harnesses/owner_only_channel.py` prints `RESULT arms=48 failed=0` / `OWNER-ONLY CHANNEL HELD`, rc 0 (ev/owner_only_head.log); `check_scopes.py --self-test` timed out locally under the kernel sweep's load (ev/check_scopes_head.log, rc 124) and is left to CI: `governance / instrument-self-tests` concluded success at this head (ev/check_runs.txt).
- RESULT scope: `review_carry.py e5de5d12 3410f56b` prints FRESH-REVIEW (ev/review_carry.txt), so a delta round. The delta is main merges only (v10.3.0 stamp among them). The PR's own diff against its merge base 5b73022563 (ev/own_h.diff) differs from round 2's only in hunk offsets, the claim file's context (the stamp emptied main's list; the branch restates its same three `valve_storage_*` claims under `# claims-for: 10.3.0`), and the structure budget's base values: `class_excess_loc` 16985 -> 16984, `module_excess_loc` 21559 -> 21558, `recorded_at`. optimizer.py's hunk, tests/features_plan.py's check, the D12 harness and the delivery row are otherwise byte-identical.
- RESULT widen: main's production delta e5de5d12..3410f56b (23 files under custom_components/) names none of `_zone_setpoints`, `_power_fraction` or how the lower setpoints are computed; it only passes `lower_setpoints` through `_build_result` unchanged. No widening owed.
- RESULT structure: `python3 tests/structure.py` at the head rc 0, `ok class_excess_loc 16984 <= 16984`, `ok module_excess_loc 21558 <= 21558`, `ok seam_cut_total 415 <= 415` (ev/structure_head.log); the -1s are the same downward move round 2 credited to the 3-line -> 1-line `lower.append(upper[-1])` change.
- RESULT claims/version: head VERSION 10.3.0 equals `# claims-for: 10.3.0`; `git diff 5b73022563...3410f56b -- VERSION custom_components/heatpump_optimizer/manifest.json RELEASE_NOTES.md` is empty.
- RESULT mutation at the head (detached worktree at 3410f56b, ev/HEAD.txt): `PYTHONPATH=tests/hastub python3 tests/features_plan.py` -> `ALL 202 FEATURE CHECKS (PLAN SEAM) PASSED` (ev/features_plan_head.log); the line reverted to the old `span + 1.0` formula -> `1 of 202 FEATURE CHECKS (PLAN SEAM) FAILED` on R11-D17-lower-setpoint-max (lower max 24.0/26.0 above max 23/25) (ev/mut_revert.log); the line deleted -> `ValueError: max() iterable argument is empty` (ev/mut_delete.log). Tree restored, `git status` clean.
- RESULT vacuous-probe: `VACUOUS-PROBE: PASS -- 1 changed production file(s); rule A 0, B 0, C 0` against base 5b73022563 (ev/vacuous_probe.txt).
- RESULT kernels: `cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_plan.py`: `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`, each `ALL 202 ... PASSED` (ev/kernels.log).
- RESULT merge: `git merge-tree --write-tree origin/main 3410f56b` exit 0 (ev/merge_tree.txt).
- RESULT CI: `merge_train.py classify 3410f56b --pr 4148` read `WAIT 3410f56b30fcecbe138100a9d3d0313d470a23ca pending: gate red: none` (rc 3) for ~30 min of polling (ev/classify.txt); at the last read `tests / coverage` concluded success; `tests / closures` in progress and `tests / coverage-ratchet`, `tests / lane-proofs`, `tests / graders-head-copy` queued (ev/check_runs.txt). Reds at the head outside the owed set (`merge_train.py owed-reds`): `tests / nightly-status`, `tests / replay` (`2 of 206 replay checks FAILED`, both `cycle_cost` CPU-ratio budgets on owner-2026-10-30-away.json and synthetic-dhw-only.json, ev/replay_ci_tail.log) -- neither owed nor a block. `gate` reads failure in the check-runs listing; classify reports `gate red: none` introduced and decides.
- RESULT head moved: during the CI wait the PR head became 35c993fb6ba19da673cac0ebcde53411136c8e0b (`ci: merge main`). `review_carry.py 3410f56b 35c993fb` prints CARRY (ev/review_carry_next.txt); the own diff at 35c993fb (ev/own_35c993fb.diff) differs only in closures.json neighbours and the structure budget base values (16983 -> 16982, 21557 -> 21556). Its production delta (coordinator.py lower-floor heat-loss learner gate, #4216) does not reach the published setpoint path. This verdict names 3410f56b, the head measured; it carries by CARRY, not by re-measurement.
- D12 matrix: unchanged from round 1 (production and test code byte-identical); not re-derived this round.
- Not re-derived: the body's env_drift / closure-select figures (cite CI's gate).
