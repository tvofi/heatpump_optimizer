# State, fix-r13-seam-pins
Base: refs/heads/handoff-wip/r13-solve-record-wip at 50cd7ce74c (main 4989674191). Code: refs/heads/handoff-wip/r13-seam-pins-wip. Server hpo-burst, folder /srv/ci/fix/fpn, readings in /srv/ci/fix/fpn-out.

## The cut (ADR-R13-005)
`manual_plan` owns three answers; everybody else asks them.
1. `pinned_on(pins)` and `pinned_off(pins)`, for one pin or a row. A free pin (NaN) is neither. `_pin_is_free` goes. All ten comparisons with 0.5 outside manual_plan go: optimizer (seven), dhw_planner, dhw_charges.forced_off_steps, solve_lead.held_kw. The last two are not in the group's file list; its fitness check asks for them.
2. `release_for(pins, short, margins)`: which forced-off steps to free for a breach. `short` marks the steps the solved plan leaves under their line. Freed are the short steps that are forced off, and before each stretch of them the fewest forced-off steps, latest first, with which the pump at full power keeps the line over the whole stretch. Where no run-up does, all before it (as today). `margins` is a walk: a row per candidate, K over the line at each step's end.
   Always at least one step is freed while there is one at or before the breach, so a round cannot stand still.
3. The optimizer supplies the two walks: the house as one batch (the solve's own walk, at the headroom of `_space_scope`, with the start losses), the tank with the planner's tank walk at the charge power a step leaves (`room_kw`).
The loop stays: three rounds, each with a new solve, then the channel's off pins are dropped whole. What is checked after a solve does not change, so what may ship does not either: no breach, or no off pin left that could have caused it.
`_preceding_off`, `_expand_off_blocks`, the two release sets and the give-up loop in `optimize` go into that rule.

## To be settled by measurement
a. The line a run-up is judged on: the floor itself (the check lets a free step dip 0.25 K) or the line of a forced-off step (floor + 0.15 K); the same for the tank (requirement, or 0.5 K under it).
b. Solves per plan against the base, and how often the third round is reached, over the kinds of house.
c. A replanned day: starts, lowest room, lowest tank, heat in the ordered-off hours.

## Edits coordinator.py
None planned.

## Ruled out
- The finder's twelve steps: fits one kind of house.
- A solve per growing piece: 4 to 6 solves for a slow floor.
- Renaming the private function.
