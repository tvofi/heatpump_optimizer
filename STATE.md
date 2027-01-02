# State, fix-r13-seam-pins
Base: refs/heads/handoff-wip/r13-solve-record-wip at 50cd7ce74c (main 4989674191). Code: refs/heads/handoff-wip/r13-seam-pins-wip. Server hpo-burst, folder /srv/ci/fix/fpn, the base beside it in /srv/ci/fix/fpn-base, readings in /srv/ci/fix/fpn-out.

## The cut (ADR-R13-005), built
`manual_plan` owns three answers; everybody else asks them.
1. `pinned_on(pins)` and `pinned_off(pins)`, for one pin or a row. A free pin (NaN) is neither. `_pin_is_free` is gone, and so are all ten comparisons with 0.5 outside manual_plan (optimizer, dhw_planner, dhw_charges.forced_off_steps, solve_lead.held_kw; the last two are not in the group's file list, its fitness check asks for them).
2. `release_for(pins, short, over)`: which forced-off steps to free for a breach. `short` marks the steps the solved plan leaves under their line. Freed are the short steps that are forced off, and before each stretch of them the fewest forced-off steps, latest first, with which `over` stays at or above 0 over the whole stretch. `over` takes the freed steps and walks the plan: K over the line at each step's end. More heat never makes a line harder to keep, so the count is found by bisection, one walk per look. Where no run-up keeps the line, all before it go (as today). At least one step goes while there is one at or before the breach, so a round cannot stand still.
3. `released_steps(ordered, left)`: the off pins an order had and the plan no longer has.
The optimizer supplies the two walks and the breach lines (`_room_over`, `_tank_over`, `_release_pins`): the house by the solve's own walk at the headroom of `_space_scope`; the tank by the walk the published plan runs, charged at the planner's run power (`dhw_charges.run_levels`), not at the room a step leaves, which would make its run-up too short.
The loop stays: three rounds, each with a new solve, then the channel's off pins are dropped whole. The lines checked after a solve are unchanged, so what may ship is too: no breach, or no off pin left that could have caused it.
`_safety_release_steps`, `_preceding_off`, `_expand_off_blocks`, the two release sets and the give-up loop in `optimize` are gone. `optimize` has the solve split into `_posed` and `_solve`.

## Settled by measurement
- #5166, the finder's harness F1: heat run in the first 4 h of an off order, mean 8.264 kWh on the base, 0.0 here in every cell; its control (off for 4 h only) 0.0 at both ends.
- The line a run-up is judged on is the floor itself, and the requirement itself. Single plans, 18 kinds of house under 6 orders (`once-few-1.out`): solves per plan 1.68 before, 1.70 after, most 2 and 3. Lowest room under its floor -0.159 K at both ends (an order that breaches nothing). Steps released 29.4 to 18.6.
- Null control of the same run: 0 of 34 plans without a release moved.
- Two channels off at once: 2 solves in all kinds but winter_mild (3). The two walks each take the other channel's present plan; no order between them is needed.
- Processor time: 0.96 of the base where something is released, 1.00 where nothing is ordered.
- What an honoured order costs: predicted cost 64.17 to 73.02, mean of the same cases. The base voided the order and planned freely.

## Open
- A replanned day (`--reading day`): each replan derives the release afresh, so a run that a release has just begun may be forced off again a step later. Running for six cases (day1-*.json, started 01:07Z). If starts go up against the base: `ManualOverride.record_solve` keeps the end of the run safety began, `channel_pins` leaves the steps before it free, and they count as released. No edit of coordinator.py. It may not key on the pump running alone: the finder's house has it running when the order is given.

## Next
1. Read the day probe, decide the memory, then all kinds (`once` without --few; `day` without --only).
2. Suites on the server, queued behind the load limit: `/srv/ci/fix/fpn-out/suites.2.log`.
3. Ledger entries under tests/mutation_ledger/killed_by for the functions that are gone; classify dev/audit/harnesses/r13_seam_pins.py; tidy its main guard.
4. archscore at both ends, the #5457 harness at both ends, structure, no-copies, doc_claims, mypy, closures, pins.
5. BODY.md, TITLE.txt, the final branch.

## Edits coordinator.py
None, none planned.

## Ruled out
- The finder's twelve steps: fits one kind of house.
- A solve per growing piece: 4 to 6 solves for a slow floor.
- Renaming the private function.
- All candidate run-ups walked as one batch: the tank's walk is a scalar loop.
