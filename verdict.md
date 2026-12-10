Fix review: merge 37293114e6f9b5f1bdb9c39e5a074c34bc9862f3

bus-nonce: c5ea7b9879ad8fa93232a0249b3b0cfd
pending-ci: gate

Round 3: a delta review over reviewed head e3de48dbb6f935af03d0aac83221639ded62b8ee (packet scope: delta).

## Findings

- The body's `## Red checks` still names `ciproxy/4211-e3de48db` as CI-of-record under an owner ruling that nothing on origin records. This seat records the ruling as pending owner confirmation and does not act on it. Live CI, through classify, decides. Carry: dismissed: pending owner confirmation; nothing on origin records the ruling, so this seat cannot route it

## Evidence

- RESULT: the delta e3de48db..37293114 is main merges only (83557f35, 8a2c1f40, 37293114). review_carry prints FRESH-REVIEW because 83557f35 resolves tests/golden/claimed_drift.txt other than as a union (ev/review_carry.txt). Outside the claim file, the PR's own three-dot diff is line-identical to the reviewed head: the same 4 paths, and the same sha1 c32586448a33 over the +/- lines (ev/pr_diff_identity.txt). Nothing in custom_components/ moved, so the scope does not widen.
- RESULT: the previous verdict's claim-conflict note is resolved. The three-dot claim diff restates the five R11-D12-BUFFER-LABEL-P2 lines below main's v10.3.0 header, with no other line touched (ev/claim_diff.txt). VERSION reads 10.3.0 at the head and on main. `git merge-tree --write-tree origin/main 37293114e6f9b5f1bdb9c39e5a074c34bc9862f3` exits 0 (ev/merge_tree.txt).
- RESULT: `GOLDEN_MODE=drift python3 tests/env_drift.py --all a5dbe3d3a0` exits 0. The 5 claimed coord_* fixtures each move 2 leaves (the sensor_advisor label), every may-drift line reads `did not move here`, and the output ends `NO UNCLAIMED DRIFT: 56 scenario(s)` and `NO STALE FIXTURE` (ev/env_drift_all.txt).
- RESULT: killing check at the head: `env PYTHONPATH=tests/hastub python3 tests/features_surface.py` prints `ALL 638 FEATURE CHECKS (surface) PASSED` (ev/surface_head.txt). That is 638 where round 2 had 637: main added one check between the merge bases.
- RESULT: mutant advisor_revert (rank_sensor_advisor back to the `_SLOTS` comprehension) is KILLED: `2 of 638 FEATURE CHECKS (surface) FAILED`, including `FAIL slot names: the advisor and gap rows name each slot as the diagram does (72 rows)` on `('advisor','buffer_tank_temp_entity','Buffer tank temperature',...)`. That is the reason the fix states (ev/mutant_advisor_revert.txt).
- RESULT: mutant labels_empty (`_slot_labels` seeds `labels = {}`) is KILLED, with `2 of 638` failing. The advisor rows lose their titles, e.g. `('advisor','indoor_temp_entity','indoor_temp_entity',...)` (ev/mutant_labels_empty.txt). Both runs print an `OSError: disk full` traceback, which the suite simulates; it appears 3 times in the head run too. The source was restored after each mutant, and `git status` reads clean (ev/restored_status.txt).
- RESULT: `cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_surface.py`: `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (ev/kernels.txt).
- RESULT: `vacuous_probe.py` (proto/vacuous-probe) at this head against a5dbe3d3a0: `VACUOUS-PROBE: PASS -- 1 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous_probe.txt).
- RESULT: VERSION, manifest.json and RELEASE_NOTES.md are untouched in the three-dot diff (ev/version_untouched.txt, empty).
- RESULT: the D12 matrix, class enumeration and step 15/16 judgements from round 1 carry, because the production and test diffs are line-identical.
- RESULT: the dev/governance/roles diff from the merge base to origin/main is empty (ev/roles_diff.txt).
- RESULT: the PR head read over REST is 37293114e6f9b5f1bdb9c39e5a074c34bc9862f3 and the PR is open. The live check runs are in ev/check_runs.txt, and the classify polls in ev/classify_poll.txt. `tests / nightly-status` is red but outside owed-reds (ev/owed_reds.txt).
- RESULT: seat_comms: init, the heartbeat loop, ckpt and inbox ran, and the inbox was empty.
- RESULT: classify polled from 20:27 to 20:57 UTC and printed `WAIT 37293114e6f9b5f1bdb9c39e5a074c34bc9862f3 pending: gate red: none` on every run (ev/classify_poll.txt); `tests / closures`, `tests / coverage` and `tests / fast (3.14, 3/4)` were still in progress. Hence `pending-ci: gate`.
