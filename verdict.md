Fix review: merge 70bdaf37ccf89a153d925a4626e5e48813153e7e

bus-nonce: 7d27f17b63af7e481083a611cc5afdf2
pending-ci: gate

Round 2 of #4211: a delta review over the reviewed head 421a03bccb685180780c86040ea3c579371af271 (review packet `## Review scope: delta`).

## Findings

- None this round. The previous verdict's one finding (main's instrument-self-tests red charged to this PR as INTRODUCED at 421a03bc) was routed there and is not a defect of this diff. Carry: dismissed: no new finding at this head; the previous round's finding was routed by its own verdict.

## Evidence

- RESULT: delta scope. `review_carry.py 421a03bc 70bdaf37` prints `FRESH-REVIEW` because 073e24c876 is a hand-resolved merge of main 1664b55c. The branch-only commits since the reviewed head are three merges (073e24c876, 1cd0411ba7, 70bdaf37cc); no non-merge commit. The PR's own three-dot diff at 70bdaf37 vs at 421a03bc (`ev/own_diff_delta.txt`) differs only in `tests/golden/claimed_drift.txt` (the claim block re-seated under `claims-for: 10.2.6` with a rewritten paragraph) and in `tests/guard_pins.py` (this branch's one-line `System water: 35 L` read dropped in favour of main's #4210 `tank_rows` pin). `topology.py`, `tests/features_surface.py` and `dev/programme/delivery/4211.md` are byte-identical in the own diff.
- RESULT: merge resolution. `git show --remerge-diff 073e24c876` (`ev/merge_073e24c_remerge.txt`): the claimnotes driver printed `MERGE-CLAIM: refused tests/golden/claimed_drift.txt` (stamp 10.2.6 deleted the p1 slot-label claims). The hand resolution keeps exactly this branch's five `sensor_advisor candidates[*].label` claim lines and replaces the stale R11-SEAM-product-text paragraph with one describing this branch's diff. guard_pins.py takes main's side wholesale. Both resolutions are correct: see env_drift and guard_pins below.
- RESULT: production delta from main (421a03bc..70bdaf37 over custom_components/): duty_legs.py `_mode_runs` cut-run end at the next stop (#4205's area), one blank line in coordinator.py, and the 10.2.6 stamp's manifest and card version. None reads `_SLOTS`, `_slot_labels`, `rank_sensor_advisor` or `buffer_is_store`, so no reviewed code is put at a non-obvious risk; the review is not widened.
- RESULT: `GATE claims vs drift`: `GOLDEN_MODE=drift python3 tests/env_drift.py --all d30c3c1c` exits 0: `NO UNCLAIMED DRIFT: 56 scenario(s)`, `NO STALE FIXTURE: 56`; exactly the five claimed fixtures move, two leaves each, every one `sensor_advisor.candidates[i].label` 'Buffer tank temperature' -> 'System water temperature' (`ev/env_drift_all.txt`). `claims-for: 10.2.6` equals `VERSION` 10.2.6. `env_drift.py --claims-only`: `claims hygiene: origin/main ok` (`ev/claims_only.txt`).
- RESULT: `PYTHONPATH=tests/hastub python3 tests/guard_pins.py`: `ALL 576 GUARD PIN CHECKS PASSED` (575 at the reviewed head plus #4210's pin from main) (`ev/guard_pins.txt`).
- RESULT: `PYTHONPATH=tests/hastub python3 tests/features_surface.py` at the head: `ALL 617 FEATURE CHECKS (surface) PASSED` (`ev/features_surface.txt`).
- RESULT: mutation proof re-run at 70bdaf37 (`ev/mutants.txt`): advisor_revert (rank_sensor_advisor's two added lines back to the base's `_SLOTS` comprehension) KILLED, 2 of 617 failed, including the 72-row census on `('advisor', 'buffer_tank_temp_entity', 'Buffer tank temperature', 20.0, 'none', 'off', None, 'en')`, the reason the fix states; seed_revert (`_slot_labels`' seed back to `{}`) KILLED, 2 failed. Tree restored, `git status` clean after each.
- RESULT: `vacuous_probe.py` (proto/vacuous-probe) at this head against merge base d30c3c1c: `VACUOUS-PROBE: PASS -- 1 changed production file(s); rule A 0, B 0, C 0` (`ev/vacuous_probe.txt`).
- RESULT: `cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_surface.py`: `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (`ev/kernels_tail.txt`).
- RESULT: `git merge-tree --write-tree origin/main 70bdaf37` exits 0 (tree 043b4d5ea41c); the head's merge base is origin/main d30c3c1c, 0 behind.
- RESULT: VERSION, manifest.json and RELEASE_NOTES.md are absent from the three-dot diff (empty).
- RESULT: the D12 matrix, class enumeration, architecture (fixer.md step 17) and carry checks of round 1 are unchanged: the production and test code they read are byte-identical in the own diff. The live PR head is 70bdaf37 by the pulls API, author `hpo-author[bot]`.
- RESULT: governance/roles diff merge-base...origin/main is empty: this contract copy is current.
- RESULT: CI at this head: `merge_train.py classify 70bdaf37ccf89a153d925a4626e5e48813153e7e --pr 4211` polled every ~60 s from 04:43 to 05:14 UTC, every run `WAIT 70bdaf37... pending: gate red: none` (rc 3; `ev/classify_poll.log`); the heavy lanes were still queued (instrument-self-tests in progress), so the verdict carries `pending-ci: gate` for the relay. The round-1 block (two INTRODUCED instrument-self-tests steps failing identically on main) is not re-judged here: classify decides once the head's runs finish, and a red at this head takes no merge (C8). `merge_train.py owed-reds` prints `tests / coverage-ratchet`, `tests / fast (3.14)`, `tests / mutation`, `tests / typing`, `validate / validate-hacs`; none was red at the last read.
