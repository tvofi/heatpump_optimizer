Fix review: merge bb6453f804247d79e56f114912d3d3692802a7a6

bus-nonce: c5cfa5322488ad7d5d4a21e01778ad53

## Verdict

This is round 2, a delta over the reviewed head 0f2daeaccd0b4221f68992a5a95bcbe9796e3425. The delta is one commit, bb6453f804 `ci: merge main`, which merges main aa8f3a2fe3. `review_carry.py 0f2daeac bb6453f8` prints FRESH-REVIEW because the branch's own diff changed: main took #3988 (`fix/r11-d3-pins-fabric-pr`), which carries this PR's content. Because of that, `tests/guard_pins.py`, `tests/mutation_ledger/` and `dev/audit/rounds/round11/D3/pins-fabric/` are byte-identical between the reviewed head, main aa8f3a2fe3 and this head. The PR's own diff against main now has two files: `dev/programme/delivery/3994.md` (one delivery row) and `tests/closures.json` (the `tests/guard_pins.py` timing goes from 21.6 to 22.7 s). Neither moves a budget, golden fixture, claim file, `VERSION`, manifest version or notes heading. `git merge-tree --write-tree origin/main bb6453f8` exits 0 with `LEDGER-MERGE: resolved tests/closures.json`.

## Evidence

- RESULT delta scope: `git diff 0f2daeac bb6453f8 -- custom_components` names only `manifest.json` (the v10.1.13 stamp) and `www/heatpump-optimizer-card.js`, both from main. Neither is a file the 34 pins mutate (`coordinator.py`, `fabric_learning.py`, `price_model.py`), and this PR's own diff writes no production line, so the review is not widened (ev/delta_production_paths.txt).
- RESULT suite: `env PYTHONPATH=tests/hastub python3 tests/guard_pins.py` at bb6453f8 prints `ALL 295 GUARD PIN CHECKS PASSED`, rc 0 (ev/guard_pins_head_tail.log).
- RESULT mutation proof: `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh guard_pins` re-run at bb6453f8 on Linux, because main's production changes since the reviewed head could have moved a patched line (ev/run_guard_pins.log). It reads `SURVIVED NULL` and 34 of 34 `KILLED`, EXIT=0: every pin still kills its mutant at this head.
- RESULT previous findings: the two residuals of the 0f2daeac verdict (four surviving CMP_BOUND sibling sites; `3e72e988` naming `tests/features.py`) are carried to #3755 and unchanged by this delta. Its three notes were paperwork and need nothing at this head.
- RESULT CI: `merge_train.py classify bb6453f8 --pr 3994` prints `GREEN bb6453f804247d79e56f114912d3d3692802a7a6 pending: none red: none`, rc 0 (ev/classify.log). No owed red at this head, so no `## Red checks` answer is owed.
- RESULT merge: ev/merge_tree.log, rc 0.

## Notes

- Note: body-stale: the body's `## Head` section ends at 0f2daeac. It does not name bb6453f8, nor that #3988 already landed every pin and ledger row this PR's title claims, which leaves the PR's own diff at a delivery row and a timing. Whether to merge it or close it as landed is the orchestrator's call. Carry: dismissed: paperwork, the reviewed code is on main via #3988
- Note: figure: the body's "285 guard pin checks pass" reads 295 at this head, as at the previous head. Carry: dismissed: paperwork, already noted at 0f2daeac
