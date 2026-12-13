Fix review: merge 68bbcc65d4d90601f722db3e62197157471cc5d1

bus-nonce: 82bb6901e122a2c60e5f782a656af76b
pending-ci: gate

Round: second review of #4281. This is a delta review over the reviewed head 6d93d2af7989a9ae911011d0378ab58e7eca9c68, whose verdict was `blocked class-open: axis d12 unenumerated`.

## Scope

The delta 6d93d2af..68bbcc65 changes tests only: tests/features_inputs.py, a comment split in tests/features_actuation.py, and 8 new tests/mutation_ledger/killed_by pins from the bot. It changes no file under custom_components/, so the review is not widened (fix-review.md step 12).

## Evidence

- RESULT head: the PR's live head per the REST pulls API is 68bbcc65d4d90601f722db3e62197157471cc5d1, which is the head measured, in a detached worktree (`ev/HEAD.txt`). The PR is open and mergeable=true.
- RESULT merge: `git merge-tree --write-tree origin/main 68bbcc65` rc=0, no conflict (`ev/merge_tree.txt`).
- RESULT previous block closed: each of the four rows the 6d93d2af block named is now driven by a check, with its null row (dhw_enabled True):
  - no mode select x own charge: `carry fdea0996 D12 rows`;
  - flow-unit space set-point x own charge: the same check;
  - cooling select x own charge: the same check, driven through `desired`;
  - the switch-on lead write (`_lead_mode` -> `_mode_for`) x own charge: `carry fdea0996 D12 row: the switch-on lead write`, driven on `plants._PaCoord`.
- RESULT tests at head: `PYTHONPATH=tests/hastub python3 tests/features_inputs.py` prints `ALL 104 FEATURE CHECKS (inputs) PASSED` (`ev/head_features_inputs.log`).
- RESULT fix reverted (null control): the head's tests run against the merge base 2757ee47d5's custom_components/ (`ev/reverted_features_inputs.log`).
  - Both new checks FAIL.
  - The values match the body's Null control figures exactly: no mode select own (None, 30.0, None); flow unit own ('heat', 48.0, 55.0); cooling all (None, None, None); lead write own ['Heating'].
  - Every null row equals its value at the head. The checks read the fix, not the fixture.
- RESULT mutation proof (my own hand-applied mutants at the head; each run fails the D12 checks and the head restored after each):
  - `_disinfecting` drops the own_charge term (`ev/mut_drop_own_term.log`): both D12 checks FAIL.
  - `own_charge` `== "dhw"` changed to `!= "dhw"` (`ev/mut_duty_cmp.log`): both D12 checks FAIL.
  - `_disinfecting` `duty == "space"` changed to `"dhw"` (`ev/mut_duty_space.log`): both D12 checks FAIL.
  - The body's M18, `if cooling_mode(inp):` changed to `if False:` (`ev/mut_M18.log`): FAILs the D12 rows check, `1 of 104`.
  - The body's M16 (my previous mutant), `_mode_for` with no `_disinfecting` (`ev/mut_M16.log`): FAILs the lead-write check, `1 of 104`. At 6d93d2af this mutant survived.
- RESULT bot pin: c57ccc5f "ci: pin killed mutants" is the merge's first parent. All 8 of its killed_by JSON files are blob-identical at 68bbcc65 (checked file by file). The merge adds only 4bad0506's side and resolves no conflict.
- RESULT vacuous-probe at head vs merge base: `VACUOUS-PROBE: PASS -- 4 changed production file(s); rule A 0, B 0, C 0 (5 line revert(s), 0 hand-owed)` (`ev/vacuous_probe.txt`).
- RESULT version: VERSION, the manifest, RELEASE_NOTES.md, tests/golden/ and both claim files are untouched in the three-dot diff. dev/governance/roles/ is unchanged on main since the merge base.
- RESULT finder's harness: the packet names none. The D12 checks are the fixer's; the mutants above are the reviewer's.
- RESULT CI: `merge_train.py classify 68bbcc65... --pr 4281` read `WAIT 68bbcc65d4d90601f722db3e62197157471cc5d1 pending: gate red: none` at every poll from 19:44 to 20:15 UTC (`ev/classify.log`), so the verdict carries `pending-ci: gate`. At 20:11 the check-runs API showed only `tests / coverage` and `tests / closures` still running. `tests / mutation` had finished without failing. The one `failure` was the early premature `gate` conclusion, which classify discounts (red: none).
