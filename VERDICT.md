Fix review: blocked e3de48dbb6f935af03d0aac83221639ded62b8ee ci-red: classify RED, required tests / closures red (UNDER-SCOPED tests/entities.py reads INERT tools/audit/seat/verify_eight.py, inherited from main 0cd09e404c); the delta review is otherwise clean

bus-nonce: 0d5a3b9e7e03905fcb649307bb43a3e0

Round 2: a delta review over reviewed head 421a03bccb685180780c86040ea3c579371af271.

## Block

- `merge_train.py classify e3de48dbb6f935af03d0aac83221639ded62b8ee --pr 4211` exits 1: `RED e3de48dbb6f9... pending: none red: gate` (ev/classify.txt). The latest gate job, 149414739672, prints `FAIL tests / closures: failure (this run)` (ev/gate_latest.txt). `tests / closures` is in the set `merge_train.py owed-reds` prints (ev/owed_reds.txt). A head that is still red takes no merge verdict (C8).
- The red does not come from this diff. The closures job printed `UNDER-SCOPED: tests/entities.py really reads 1 file(s) the committed closure does not list: tools/audit/seat/verify_eight.py` (ev/closures_job_tail.txt). closures-autofix printed `files on the INERT list are actually read by tests: tools/audit/seat/verify_eight.py` and then `skip-merge-failed -- THE REPAIR DID NOT HAPPEN` (ev/closures_autofix_tail.txt). The read comes from main commit 0cd09e404c (verify_eight's early_cutoff swap), which is an ancestor of this head's merge base, f4452b3e90. This PR's three-dot diff touches neither tests/entities.py, tests/closure.py, tests/closures.json nor tools/. The fixer has no code to change. The red clears once main's closure or INERT entry is repaired and this head re-runs on that main.

## Notes

Note: claim-conflict: `git merge-tree --write-tree origin/main e3de48db` exits 1 with `MERGE-CLAIM: refused tests/golden/claimed_drift.txt`. Main b35557330c stamped v10.3.0, which emptied the claims list and set `claims-for: 10.3.0`. This head still carries claims-for 10.2.6 and its five R11-D12-BUFFER-LABEL-P2 lines. The driver refuses coord_all_features because both sides rewrote it. Under fix-review.md step 13, the orchestrator hand-resolves this: keep this branch's five lines under claims-for 10.3.0. There is no other conflicting path (ev/merge_tree.txt). Carry: dismissed: the orchestrator's hand-resolution at the next main merge (fix-review.md step 13)

## Findings

- The body's `## Red checks` cites an "owner ruling 12-10 11:05Z" naming `ciproxy/4211-e3de48db` (VERDICT: PASS, authored by hpo-fixer) as this head's CI-of-record. No such ruling is in dev/programme/RULINGS.md on main, in #3394's comments since 2026-12-10, or in #4211's comments. This seat records it as pending owner confirmation and does not act on it. Live CI, through classify, still decides. Carry: dismissed: pending owner confirmation; nothing on origin records the ruling, so this seat cannot route it
- main's tests/entities.py reads the INERT file tools/audit/seat/verify_eight.py, introduced by 0cd09e404c. `tests / closures` therefore reddens every PR whose scope selects entities.py, even though this head's tests/closures.json lists the read under `inert_reads`. Carry: dismissed: main's closures lane is the orchestrator's (defect-root-cause.md); this seat can name no live group or issue for it

## Evidence

- RESULT: delta 421a03bc..e3de48db is main merges only. review_carry prints FRESH-REVIEW because 8f57676c resolves claimed_drift.txt other than as a union. The production diff (topology.py) and tests/features_surface.py are line-identical to the reviewed head (identical sha1 of the +/- lines in each three-dot diff). The guard_pins re-key is now main's own (4ba86c8060), so it left this PR's diff. Main between the two merge bases changes no line naming _SLOTS, _slot_labels, rank_sensor_advisor, buffer_is_store, _zone_emitters or _with_sensor_advisor, so no main production change touches the reviewed code. The scope does not widen.
- RESULT: the previous block (INTRODUCED instrument-self-tests steps at 421a03bc) is no longer in classify's output at this head. The only red is the one above.
- RESULT: killing check at the head: `env PYTHONPATH=tests/hastub python3 tests/features_surface.py` prints `ALL 637 FEATURE CHECKS (surface) PASSED` (ev/surface_head.txt).
- RESULT: mutant advisor_revert (rank_sensor_advisor's two lines back to the `_SLOTS` comprehension) is KILLED, `2 of 637 FEATURE CHECKS (surface) FAILED` with `FAIL slot names: the advisor and gap rows name each slot as the diagram does (72 rows)` on `('advisor','buffer_tank_temp_entity','Buffer tank temperature',...)`. That is the reason the fix states. The source was restored afterwards and the status is clean (ev/mutant_advisor_revert.txt, ev/restored_status.txt).
- RESULT: `cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_surface.py`: `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (ev/kernels.txt).
- RESULT: `vacuous_probe.py` (proto/vacuous-probe) at this head against f4452b3e90: `VACUOUS-PROBE: PASS -- 1 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous_probe.txt).
- RESULT: `GOLDEN_MODE=drift python3 tests/env_drift.py --all f4452b3e90` exits 0. Exactly the 5 claimed coord_* fixtures move, 2 leaves each, all the sensor_advisor label. Every may-drift line reads `did not move here`. Output ends `NO UNCLAIMED DRIFT: 56 scenario(s)` and `NO STALE FIXTURE` (ev/env_drift_all.txt).
- RESULT: VERSION, manifest.json and RELEASE_NOTES.md are untouched in the three-dot diff (ev/version_untouched.txt, empty).
- RESULT: the D12 matrix, class enumeration and the step 15/16 judgements from round 1 carry, because the production and test diffs are unchanged (see the previous verdict's Evidence).
- RESULT: `tests / nightly-status` is red but outside owed-reds, so it is owed no answer. `pr-contract` has an older failure at 15:10Z and a later success (149406214025) at this head.
- RESULT: governance/roles diff merge-base...origin/main is empty.
- RESULT: seat_comms: init, ckpt and inbox ran, and the inbox was empty. The 600 s heartbeat loop was replaced by explicit ckpt calls.
