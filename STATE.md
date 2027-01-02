# State, fix-r13-seam-pins (paused 2027-01-02, written 01:40Z)
Code: refs/heads/handoff-wip/r13-seam-pins-wip at 08392783df, tree clean. It holds the base refs/heads/handoff-wip/r13-solve-record-wip up to 71af840365. That branch has moved on since (7638c5c400): not merged yet.
Server hpo-burst. /srv/ci/fix/fpn is the work tree, /srv/ci/fix/fpn-base the base at 50cd7ce74c, /srv/ci/fix/fpn-pb and fpn-pc two trees with one changed line each (below), /srv/ci/fix/fpn-out the readings and scripts. Python with numpy: /srv/ci/venv-ci/bin/python.
Left running: `suites.sh 2` waits for a load under 32, then runs in /srv/ci/fix/fpn, one after another, manual_plan guard_pins features_plan features_dhw optimality dst_checks block_duty features. Log fpn-out/suites.2.log, outputs fpn-out/<suite>.2.out. None had started at 01:36Z.

## Built (ADR-R13-005)
`manual_plan` owns three answers; everybody else asks them.
1. `pinned_on(pins)`, `pinned_off(pins)`, for one pin or a row; a free pin (NaN) is neither. `_pin_is_free` and all ten comparisons with 0.5 outside manual_plan are gone (optimizer, dhw_planner, dhw_charges.forced_off_steps, solve_lead.held_kw; the last two are not in the group's file list, its fitness check asks for them).
2. `release_for(pins, short, over)`: the forced-off steps to free for a breach. The short steps that are forced off, and before each stretch of them the fewest forced-off steps, latest first, with which `over` stays at or above 0 over the stretch, found by bisection. Where no run-up keeps the line, all before it. At least one step goes while there is one at or before the breach.
3. `released_steps(ordered, left)`: the off pins an order had and the plan no longer has.
The optimizer supplies the walks and the breach lines (`_room_over`, `_tank_over`, `_release_pins`). The tank is charged at the planner's run power (`dhw_charges.run_levels`). The loop stays: three rounds, each with a new solve, then the channel's off pins go whole. The lines checked after a solve are unchanged. `_safety_release_steps`, `_preceding_off`, `_expand_off_blocks`, the two release sets and the give-up loop are gone; `optimize` has the solve split into `_posed` and `_solve`.

## Measured (base 50cd7ce74c against the production code of b221a7b7ed, before the merge; none of it run again after the merge)
- #5166, the finder's harness F1: heat run in the first 4 h of an off order, mean 8.264 kWh on the base, 0.0 here in every cell; its control (off for 4 h only) 0.0 at both ends.
- Single plans, 18 kinds of house under 6 orders (once-few-1.out): solves per plan 1.68 to 1.70, most 2 to 3. Lowest room -0.159 K at both ends. Steps released 29.4 to 18.6. Predicted cost 64.17 to 73.02, as the order is now kept. Null control: 0 of 34 plans without a release moved. Processor time 0.96 of the base where something is released.
- A replanned day, 20 h off, a plant losing 1.15 times the modelled heat, 5 cases (day1-*.json). Three lines for the run-up: the floor (in the branch now), floor + 0.15 K (fpn-pb), the floor at 0.85 of the headroom (fpn-pc).

| | base | floor | + 0.15 K | 0.85 |
|---|---|---|---|---|
| lowest room, K under its floor, worst case | -0.251 | -0.546 | -0.264 | -0.264 |
| one zone, lowest room | -0.05 | -0.24 | -0.20 | -0.20 |
| most K h a case is colder than on the base | | 2.026 | 0.924 | 0.924 |
| lowest tank, K | -0.419 | -0.419 | -0.626 | -0.626 |
| starts, mean | 2.80 | 3.00 | 2.60 | 2.80 |

  No memory of a begun release is needed on these cases: once begun it runs on. The branch as it stands leaves a house colder than the base when the model is 15 % off; the line has to change before handoff.
- Tests run by name, all pass: in tests/manual_plan.py the three new ones (the two that read behaviour fail on the base), test_give_up_is_per_channel, test_release_always_resolves, test_safety_release; in tests/guard_pins.py the 21 pins on releases.

## Not run
Any suite to its end on this code; tests/features.py since its edit (it compiles); structure, no-copies, doc_claims, archscore, mypy, the #5457 harness, closures, mutation pins. On the base structure.py has one FAIL of its own: module_excess_loc 16340 over 16331.

## Left, in this order
1. The line. Put it at floor + 0.15 K, the line a forced-off step is already checked against, so `_release_pins` and `_room_over` read one line. Then two questions of the readings: one zone is still 0.15 K lower than on the base (try a wider line), and floor/floor leaves the tank 0.63 K under its requirement where the base has 0.02 (the run-up takes the whole pump).
2. Merge the base, move fpn-base to the same base commit, run the matrices over all kinds (`once` without --few, `day` without --only) and the finder's F1 again.
3. Read the suites; repair what they name.
4. Ledger entries under tests/mutation_ledger/killed_by for the functions that are gone; classify dev/audit/harnesses/r13_seam_pins.py (its sibling r13_solve_record.py is in the closures of class_ratchet, entities and harness_headers).
5. archscore at both ends with the dS line, the #5457 harness at both ends, structure, no-copies, doc_claims, mypy, the scoped gate, closures, pins.
6. BODY.md, TITLE.txt, the final branch handoff-wip/r13-seam-pins, RESULT.md with `Fix done:`.

## Next command
    ssh hpo-burst 'cd /srv/ci/fix/fpn; git status --short; cat /srv/ci/fix/fpn-out/suites.2.log; grep -H -E "FAIL|Traceback" /srv/ci/fix/fpn-out/*.2.out | head -40; git -C /srv/ci/fix/fpn-pb diff'
then step 1, with the replanned day for a tree T:
    PYTHONPATH=tests/hastub:tests:custom_components /srv/ci/venv-ci/bin/python dev/audit/harnesses/r13_seam_pins.py --reading day --before /srv/ci/fix/fpn-base --after T --jobs 8 --keep <before.json> --keep-after <after.json>

## Other branches
handoff-wip/r13-repairs-joined and r13-hotfix-freq-split touch none of my production files; both change tests/structure_budgets.json. No edit of coordinator.py, none planned.

## Ruled out
- The finder's twelve steps: fits one kind of house. A solve per growing piece: 4 to 6 solves for a slow floor. Renaming the private function. All candidate run-ups walked as one batch: the tank's walk is a scalar loop.

## User texts
README, docs/configuration.md, docs/dashboard-card.md ("releases just the slots it has to") and strings.json already say what the code now does; none changed.
