Fix review: merge 346bf825236dc86508d668b3adc3a95d3e30cf5e

bus-nonce: rev4024-1796240148
pending-ci: gate

Round 1 (first review; no earlier verdict on this PR). Tests-only: the three-dot diff from 5b5d86ff38 touches no file under `custom_components/`, nor `VERSION`, the manifest, `RELEASE_NOTES.md`, or either claim file.

## Evidence

- RESULT: mutation proof at the base. `mutant_run.py --root <worktree at 5b5d86ff38> --spec guard_pins.json` printed `SURVIVED NULL` and all 22 patches `SURVIVED`, rc=0 (ev/base_run.txt). That is the failing-test-first arm: no existing guard pin kills any of them.
- RESULT: mutation proof at the head. `run.sh guard_pins` printed `SURVIVED NULL` and 22/22 `KILLED`. `run.sh ledger_guard_pins` printed `SURVIVED NULL` and 23/23 sites `KILLED`, rc=0 (ev/head_run.txt). Both runs back every one of the 21 `killed_by` ledger rows.
- RESULT: spec fidelity. Each of the 22 spec patches makes the same textual change as the judge's `verdicts[].patch` in `dev/audit/rounds/round11/D3/wave-judge/JUDGE.json` at a826f55f8c. 640a1a68 and 4403a4c7 take one extra context line (the `return`) so their `old` text occurs once. Of the 23 findings in `R11-D3-PINS-inputs` in `D3-FOLD.json` (e8aefbb452), 22 are in the spec and 326b26f5 is the one left out. The judge's `site` line numbers do not match coordinator.py at a826f55f8c, so the patches were located by text, as the body says.
- RESULT: 326b26f5 non-finding, re-derived with my own probe (ev/probe326.py, the reviewer's instrument, not the finder's). I ran `_pv_forecast` with PV on, `pv_production_entity` unset and set to `""`, and a states registry that raises on a falsy id. The unmutated code and the `if not entity_id:` → `if False:` mutant gave identical results: surplus sum 8.72, no measured reading, 0 falsy lookups (ev/HEAD.txt). The base's `entry_reader(...).read_state_power_kw` never reaches the state machine with a falsy id, so returning the finding to the judge holds.
- RESULT: `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` at the head printed `ALL 409 GUARD PIN CHECKS PASSED`, 22 of them `R11-D3-PINS-inputs` (ev/guard_pins_head.txt).
- RESULT: `python3 tests/structure.py` at the head printed `STRUCTURE RATCHET PASSED` (ev/structure.txt). No budget file moved.
- RESULT: `closure.py select --diff 5b5d86ff38` printed `MODE: SCOPED -- 3 script(s) run, 34 scoped out.` (doc_claims, entities, guard_pins), matching the body (ev/closure_mode.txt).
- RESULT: `git merge-tree --write-tree origin/main 346bf825` returned rc=0, tree 4d65134a6b, no conflict (ev/HEAD.txt).
- RESULT: the null controls hold. Each pin also asserts its null arm, and those arms pass at the head (the 409/409 run) under every NULL mutant above. I read every pin, and none restates the production expression: each drives the entry point and asserts a measured outcome. 640a1a68 and 4403a4c7 tell the arms apart by counting falsy lookups, not by the stub's return value, which separates them as the body states.
- RESULT: step 4 was not run. `env_drift.py --all` is moot because the diff changes no production code, golden fixture or claim file. Step 5: `VERSION`, the manifest version and the notes heading are untouched.
- RESULT: step 6 (class). The set this group claims is its 23 findings in `D3-FOLD.json`. All 23 are dispositioned, 22 pinned and 1 returned to the judge, so no seam is open.
- RESULT: step 14. The 21 ledger rows are earned: each anchor's sites go from SURVIVED at the base to KILLED at the head through `tests/guard_pins.py`, and no row is written for 326b26f5.
- RESULT: figures. Every figure in `## Figures` re-derives at this head (22/22 before, 22/22 after, 23 sites over 21 anchors, 409/409, structure pass, 3-script scope). dS 0 follows from no production line changing. I did not re-run the archscore.
- RESULT: the judge probes for the 22 pinned findings were not re-run by me. Their kills are re-proved by the tracked mutant driver above.
- CI at this head: `merge_train.py classify 346bf825... --pr 4024` printed `WAIT 346bf825236dc86508d668b3adc3a95d3e30cf5e pending: gate red: none` (last run 20:17:53 UTC, after ~33 min of polling; ev/classify_last.txt). Two `gate` check runs show `failure` with `FAIL run(s) [46953688031] at this head are still being judged; their gate decides`, which is a pending placeholder, not a verdict. `tests / coverage` and `tests / closures` were still in progress.

## Red checks

- `governance / policy-docs` (in the owed-reds set) is red at this head. The PR body answers it: an inherited `machinery_ratchet.py` target FAIL, with no cheaper detector owed. I re-derived it: `machinery_ratchet.py --check --base origin/main --head origin/main` at origin/main 5b5d86ff38 prints the identical line `FAIL target nonproduction_merges 453 <= 430 + band 5 (296 merge(s) past anchor b3831ff64eca, 48 down per 290)` (ev/policy_docs_inherited.txt). The trigger is answered.
- `tests / nightly-status` is red but outside the owed-reds set, so it is not answered here.

## Notes

- Note: stale-record: the PR title `R11-CARRY-TICK-OWED: carries` and the delivery row in `dev/programme/delivery/4024.md` both name `R11-CARRY-TICK-OWED`. The body, the commits and all 21 ledger rows are `R11-D3-PINS-inputs` work. This is paperwork, not a block. Carry: dismissed: a title and record-row label on this PR for the orchestrator to correct; it changes no later stage
