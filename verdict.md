Fix review: merge 1b55d6c249f85445144f2adef6f1097a9fe0d52e

bus-nonce: 12fcb162e446a6386d916b9157b76e56

## Summary

Round 2 of PR #4339. This is a delta review, `git diff c9abe0422351510b88908cf83d506103f072b440 1b55d6c249f85445144f2adef6f1097a9fe0d52e`, judged on the PR's own commits: 572b662fef, dffe7af6bc, 12cc961da0, 0b5c071095, 845a6d1ec0, d32044aaaf, f2277842d5 and cc059ebd50. The main merges are not judged. The prior block (`fix-incomplete`: get_temp_bounds floored every holiday hour at min_temp) is resolved. The PR took repair (a). On a holiday date, `OptimizationConfig.get_temp_bounds` now lowers the floor to a saved holiday target below it: the day target in the day window, the night target outside it. `raised_floor` receives that lowered floor through `_comfort_bounds`. `away_floor_drops` attributes the drop. The curve learner's comfort evidence now passes `when=now`. The delta adds no new defect inside the PR's class.

## Evidence

- Head reviewed: 1b55d6c249f85445144f2adef6f1097a9fe0d52e (`ev/HEAD.txt`). It matches the body's `## Head`.
- The live PR head has moved to `e1be8680e366fe7535576771928389783f92646e`. That is a github-actions `ci: pin killed mutants` commit on top of this head, adding 3 ledger files and no other change. `review_carry.py 1b55d6c2 e1be8680` prints `CARRY`.
- Scenario from the prior block, the owner's numbers (min 19.5, holiday 19.5 day / 18 night). The PR's solve check drives `HeatPumpOptimizer.optimize` over a second holiday night. Its rows (one zone, two zones, mold floor 18.6, room lift 0.5, plus a null control with no holiday date) pass at this head under all four CI kernels:
  - Kernels run: SkylakeX, Haswell, Sandybridge, Nehalem.
  - `cloud-setup.sh --kernels` printed `red on none` (`ev/kernels_mini.txt`).
  - The harness is the reviewer's own extract of the PR's four new `tests/entities.py` checks with the file's preamble (`ev/mini_rev_harness.py`). It is disclosed as mine, not the finder's.
- Mutation proof, re-run by me (`ev/mutants.txt`, driver `ev/mutants_driver.py`). The checks named in the body fail on every production line of the fix:
  - M1, delete `floor = min(floor, setback)`: KILLED (3 checks fail, including the solve rows).
  - M2, `min` changed to `max`: KILLED (4).
  - M3, drop the holiday-date test: KILLED (2, the drops check and the curve-floor check). The solve check alone does not kill it: its null-control row stays inside 19.0-19.5 even with an 18 floor. Recorded as evidence only; the mutant is killed.
  - M4, swap the day and night setbacks: KILLED (3).
  - M5, coordinator `when=now` dropped: KILLED (1, the curve-floor check `[19.0, 19.0]`).
  - M6 refactor mutant, `_comfort_pair` ignores the day override: survives the mini harness. The full `tests/guard_pins.py` kills it with `R11-D3-PINS-solver e4affa9b holiday beats weekend` and `8365c259 weekend day-end hour` (`ev/m6_full.txt`, `ev/m6_guard_pins_fails.txt`).
- `vacuous_probe.py` printed `VACUOUS-PROBE: PASS -- 5 changed production file(s); rule A 0, B 0, C 0 (4 line revert(s), 0 hand-owed)` (`ev/vacuous_probe.txt`).
- Merge: `git merge-tree --write-tree origin/main 1b55d6c2...` printed rc 0, tree 3967d7b2c3 (`ev/merge_tree.txt`).
- VERSION, manifest, RELEASE_NOTES.md and both claim files are untouched in the three-dot diff from the merge base 88f91c73b8.
- The structure budget moved down only: `module_excess_loc` 21592 -> 21587 (0b5c071095), with the reason in the commit message. It is earned by the `_comfort_pair` fold, which removes the duplicated holiday/weekend override blocks. The 16 ledger rows deleted in d32044aaaf belong to sites the rewrite removed, and CI's mutation table re-derived the count at this head.
- CI:
  - The cloud CI ref `ciproxy/4339-1b55d6c2` RESULT.md reads `VERDICT: PASS` at exactly this head (`ev/ciproxy_RESULT.md`): `MODE: SCOPED -- 37 script(s) run`, and selftests, structure, policy_lint, brief_lint and closure-no-copies all rc 0. Per the owner ruling of 2026-12-16 it stands in place of the GitHub gate.
  - `merge_train.py classify 1b55d6c2... --pr 4339` printed `RED 1b55d6c249f85445144f2adef6f1097a9fe0d52e pending: none red: gate` (`ev/classify.txt`).
  - The GitHub reds at this head are `gate`, `tests / mutation` and `tests / nightly-status` (`ev/checks_non_green.txt`). `tests / mutation` printed `MUTATION TABLE REFUSED -- 596 unpinned site(s) against 593 ... 3 of them added by this diff` (`ev/ci_mutation_job_tail.txt`). That is the killed-unpinned class `ci-autofix.md` repairs, and the bot did repair it at e1be8680.
  - The body's `## Red checks` answers `tests / mutation`. `nightly-status` is not in the owed-reds set (`ev/owed_reds.txt`).
  - `review_packet.py` refused with `head-ready` (classify unreadable: GraphQL 403 from this sandbox) and with `moved-head` (e1be8680, explained above).
- Round: second review of this PR (round 2). No re-cut is owed.
- seat_comms: init and the heartbeat loop ran under topic `rev-4339`. No commands were received.

## Findings

- Follow-up: two runtime rails still compare the house against plain `min_temp` on a delivered holiday setback:
  - `pump_schedule.space_pump_should_run(floor_temp=min_temp)` at `coordinator.py:4624`: with a zone below 19.8 it keeps the space circulation pump on for "a zone is within 0.3 °C of its comfort floor".
  - `_guard_floor_hold` at `coordinator.py:8615`: with a zone under 19.5 it releases power-guard suppression ("floor takes precedence").
  - So on every holiday night planned down to 18 °C the pump-loss trim and the power guard are off.
  - The away setback already behaves the same way on main: `away.solve_bands` lowers `min_temp` only inside the solve, and neither rail reads it.
  - No test covers either rail under a setback (scout grep over `tests/`).
  - This costs efficiency, not comfort or safety. It sits outside the solve-floor class this PR fixes, so it is not a block. Carry: dismissed: pre-existing shared pattern with the away setback on main (rails read plain min_temp); orchestrator to route to a D16/D1 seam owner, no live destination known to this seat

## Notes

- Note: ci-red-at-head: GitHub `gate` is red at this head through `tests / mutation`'s killed-unpinned refusal. The bot pinned those mutants at e1be8680, which carries this verdict. The cloud CI ref is PASS at this head. Carry: dismissed: repaired by mutation-autofix at e1be8680, answered in the body's Red checks
