Fix review: merge 122244c352f423c4402f15d07282d67a31734d0f

bus-nonce: d7906eb9a8b32a1d9acce8d22f48e5bc
pending-ci: gate

Round 2 (delta over the reviewed head 421a03bccb685180780c86040ea3c579371af271; the previous verdict blocked only on ci-red).

## Notes

- Note: claim-resolution: 8f57676c hand-resolves a claimnotes `MERGE-CLAIM: refused tests/golden/claimed_drift.txt` (CONFLICTING CLAIMS on coord_all_features; re-run here, ev/driver_remerge.txt) by dropping main's #4067 wood-cost claim line and keeping this branch's label claim. Step 13 gives a `refused` resolution to the orchestrator rather than the author. At this head the result is correct for the branch's diff: coord_all_features stays claimed at fixture level, `env_drift.py --all 6ece58f66e` moves only the label leaves, and `--claims-only` is ok. What is lost on main is #4067's reason text, which the next stamp empties anyway. The body's red-checks line says 8f57676c "resolves it with the claimnotes driver", which contradicts its own resolution paragraph: the driver refused and the resolution was made by hand. Carry: dismissed: paperwork on an already-made resolution; the claim excuses the right leaves at this head and the reason text expires at the next stamp.

## Evidence

- RESULT: previous verdict's one block (ci-red: two INTRODUCED instrument-self-tests steps that also failed on main) is re-judged on this head's live checks below; its one finding (main's red charged to this PR) was carried as dismissed and needs no action here.
- RESULT: delta: 421a03bc..122244c3 is three merge commits (1cd0411b, 70bdaf37 merging origin/main; 8f57676c merging 6ece58f66e). The PR's own three-dot diff against its new merge base 6ece58f66e is byte-identical to the reviewed one in custom_components/ and tests/features_surface.py (only hunk offsets moved; ev/own_diff_compare.txt). The guard_pins.py re-key has dropped out of the PR diff because main carries the same change (4ba86c8060). claimed_drift.txt differs by the resolution in the Note. `review_carry.py` prints FRESH-REVIEW for that claim-file resolution (ev/review_carry.txt). Main's delta touches topology.py only through #4067's wood-fuel work, not `_slot_labels` or `rank_sensor_advisor`, so the production delta widens nothing.
- RESULT: mutation proof re-run at 122244c3 in a detached worktree (ev/mutants.txt), killing command `env PYTHONPATH=tests/hastub python3 tests/features_surface.py`: unmutated `ALL 637 FEATURE CHECKS (surface) PASSED`. advisor_revert KILLED (2 failed: the census-function check and the 72-row census on ('advisor','buffer_tank_temp_entity','Buffer tank temperature',...)), the fix's reason. seed_revert (`labels = {}`) KILLED. `if not p.buffer_is_store` -> `if False` KILLED. The radiator branch -> `if False` KILLED.
- RESULT: the reverted-fix mutant fails the pinned census, so no pinned test passes with the fix reverted.
- RESULT: `vacuous_probe.py` (proto/vacuous-probe) at 122244c3 against base 6ece58f66e: `VACUOUS-PROBE: PASS -- 1 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous_probe.txt).
- RESULT: `cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_surface.py`: `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (ev/kernels.txt).
- RESULT: `GOLDEN_MODE=drift python3 tests/env_drift.py --all 6ece58f66e` exits 0: `NO UNCLAIMED DRIFT: 56 scenario(s)`, `NO STALE FIXTURE: 56`. Exactly the 5 claimed fixtures move, 2 leaves each, all `sensor_advisor.candidates[i].label` 'Buffer tank temperature' -> 'System water temperature'. Every may-drift fixture `did not move here` (ev/env_drift_all.txt). `env_drift.py --claims-only`: `claims hygiene: origin/main ok`.
- RESULT: VERSION, manifest.json and RELEASE_NOTES.md untouched in the three-dot diff (ev/version_untouched.txt, empty).
- RESULT: `git merge-tree --write-tree origin/main 122244c3` exits 0 (ev/merge_tree.txt): no conflict.
- RESULT: D12 matrix (step 6) is unchanged from round 1: the census covers 2x2x2x3x3 = 72 rows over buffer size x valve x zones x lower emitter x language, and asserts that both store answers and both floor-return answers are reached. The mutants above show each input's row is live.
- RESULT: body figures re-derived at this head: 637 surface checks (matches), the 72-row census (loop bounds), 5 fixtures x 2 leaves (matches). The structure, archscore and pin-killed figures are CI's heavy runs and are cited, not re-run (step 11). The body names this head and its two merge parents.
- RESULT: finder's harness: none named. This is a forward-carry build; the census is the fixer's instrument and lands in this PR (step 9).
- RESULT: CI: `merge_train.py classify 122244c3 --pr 4211` printed `WAIT 122244c352f423c4402f15d07282d67a31734d0f pending: gate red: none` on every run from 11:20 to 11:49 UTC (ev/classify_poll.txt); nothing red at this head. Hence the pending-ci line: the relay posts this verdict only once the head is green.
- RESULT: comms: seat_comms inbox printed no command during this review.
