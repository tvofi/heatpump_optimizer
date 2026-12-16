Fix review: merge c9c2ead7ee7421dc4ba15ed8860350117b99c1b6

bus-nonce: 55864a61046895723a4b38cc1933c6b8
pending-ci: tests / closures, tests / coverage

## Scope

Round: a later round, scoped to the delta from the reviewed head c330432a54109459ff6a9d16ee04c03f4b2eda9b (fix-review.md step 12; packet `## Review scope: delta`). The delta c330432a..c9c2ead7 is 6b8cfd70 (closures re-record), fe9dda94 (merge of origin/main 2c6ade6f), and c9c2ead7 (no-ff merge of a581e240, which carries 52eb3aa4/22fcf216/a581e240). The branch's own diff against each merge base (three-dot: `git diff cf026a60...c330432a` and `git diff 2c6ade6f...c9c2ead7`, compared file by file on their +/- lines) differs only in four files: tests/closures.json, tests/golden/claimed_drift.txt, tests/golden/config_flow.json and tests/structure_budgets.json. No production (custom_components/) line of the branch's diff moved, so nothing widens.

golden-stale resolved? yes.

## Evidence

- `PYTHONPATH=tests/hastub python3 tests/golden.py --only config_flow` in a worktree at c9c2ead7: `ALL 1 GOLDEN SCENARIOS UNCHANGED`, exit=0 (ev/golden_config_flow.txt). Null control: the prior verdict's run at c330432a printed `DIFF config_flow` on both find_setting option lists, exit=1.
- Fixture delta, `git diff 2c6ade6f...c9c2ead7 -- tests/golden/config_flow.json` (ev/fixture_branch.diff): the seed's buffer_room_temp_entity, the field in the seeded and plain plant_room renders, and the two find_setting `options` strings. Parsed by `ast.literal_eval` and compared as sets of `value` (ev/find_setting_options.txt): plain 216 -> 217, seeded 241 -> 242, added only `building/buffer_room_temp_entity` in each, nothing removed, the order of the existing entries kept.
- `python3 tests/env_drift.py --all` at c9c2ead7: `CLAIMED config_flow: 5 leaves moved`, `NO UNCLAIMED DRIFT: 56 scenario(s) checked against origin/main`, `NO STALE FIXTURE: 56 committed fixture(s) still match what this tree computes`, exit=0 (ev/env_drift_all.txt). Every other fixture is byte-identical; the claim's count (5: 3 fields plus 2 option lists) matches the moved leaves.
- Claim file: `claims-for: 10.4.4` equals VERSION 10.4.4; the only config_flow line is this branch's, and it describes only this setting (the three plant_room/seed fields and the find_setting option); main's R11-OUTSIDE-SETTINGS-FIND line is not carried (main's stamp emptied it). The prior verdict's second Block bullet (claim names 3 leaves, 5 move) is resolved.
- Budgets: `python3 tests/structure.py` at c9c2ead7 reads `class_excess_loc 16812 <= 16812`, `max_class_loc 7524 <= 7524`, `module_excess_loc 21545 <= 21545`, rc=0 (ev/structure.txt), equal to the recorded values (ev/budgets.diff). Against the merge base 2c6ade6f's record: class_excess_loc 16814 -> 16812, max_class_loc 7529 -> 7524, module_excess_loc 21530 -> 21545 (+15, the raise budget-raise-gate holds for the owner, unchanged from the prior rounds).
- Mutation re-check (round note R11-RCA-MUTATION-VACUOUS): vacuous_probe (proto/vacuous-probe, base 2c6ade6f, body = live PR body) prints rule C 4 at coordinator.py:4336, :5592 and optimizer.py:3852, :6269 (ev/vacuous_probe.txt). Each line is unchanged from the reviewed head; I reverted each to its base text at c9c2ead7 (ev/line_reverts.txt): optimizer.py:6269 -> tests/features_model.py 3 of 197 FAILED (the buffer-room probe readers and the 60 °C charge-ceiling checks, ev/mutant_6269_fails.txt); optimizer.py:3852 -> 2 of 197 FAILED; coordinator.py:5592 -> 2 of 197 FAILED; coordinator.py:4336 -> NameError `inlet` (a stop, as the verdict at 40f7fe76 measured) and tests/features_inputs.py FAILED. Baseline: features_model 197 PASSED, features_inputs 75 PASSED. None survives; reviewer-built measurement, not the fixer's.
- VERSION, manifest version, RELEASE_NOTES.md: `git diff 2c6ade6f...c9c2ead7` over those paths is empty (ev/version_check.txt).
- Merge with main: `git merge-tree --write-tree origin/main c9c2ead7` exits 0 at origin/main a331d3f6 (`LEDGER-MERGE: resolved tests/closures.json`; ev/merge_tree.txt).
- tests/closures.json delta: 6b8cfd70 and 22fcf216 add settings_index.py to tests/features_inputs.py's closure (the c330432a `tests / closures` red); the `tests / closures` CI job is the detector (ev/check_runs.txt).
- CI: `merge_train.py classify c9c2ead7 --pr 4154` polled from 08:05 to 08:45 UTC, every read `WAIT c9c2ead7ee7421dc4ba15ed8860350117b99c1b6 pending: gate red: none` (ev/classify.txt). Live check runs at 08:45 UTC (ev/check_runs.txt): tests / closures and tests / coverage in progress; tests / mutation, tests / fast (3.14) shards, tests / typing, validate / validate-hacs, tests / closure-scope success; budget-raise-gate red (the owner's raise approval, which follows this verdict); tests / replay red, which is outside the `merge_train.py owed-reds` set, so neither answered nor a block. PR head read back by REST: c9c2ead7ee7421dc4ba15ed8860350117b99c1b6.
- Not run: tests/features.py under the line reverts (one baseline run exceeded 7 minutes and was stopped, ev/line_reverts_aborted.txt); the killing checks above already fail. `golden.py` under venv-ha not run; hastub is the fixture's own re-record instruction.

## Findings

- Note: proof-line-unmeasured: vacuous_probe rule C 4 (coordinator.py:4336, :5592; optimizer.py:3852, :6269) have no killed-by line in the body; each measured killed here (Evidence) and none changed in this delta. Body paperwork, not a survivor. Carry: dismissed: measured killed by this verdict; lines unchanged by this delta
