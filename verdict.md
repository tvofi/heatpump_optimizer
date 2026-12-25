Fix review: merge 7c0516c9522b6be76637908cbfed33ffc8168779
pending-ci: gate

Group R12-MOVE-M2-SOLVE-PIPELINE, part P3. First round. Dispatched at 2ff318e6 on base 7b2942ed; the handoff moved twice during the review (7fd308d0, then 7c0516c9, both on base 628118b0).

## What carries between the heads

- 2ff318e6 to 7fd308d0: this part's patch under `custom_components/` is identical line for line. The new base changes only how `climate.py`, `entity.py` and `switch.py` read the live mode. Outside the mutation ledger the part's patch differs in one place, `tests/rolling.py`, which now calls `run_action` instead of importing `tests/solve_state.py`.
- 7fd308d0 to 7c0516c9: one line, `inherited_excess_loc` 811 to 810 in `tests/structure_budgets.json`. The tree measures 810, so the row is earned. The body does not mention it.
- Measured at 2ff318e6 and carried: the raising listener, the mutants, the coordinator captures, the rich solves, the class ratchet. Measured at 7fd308d0: the group solves again, both install matrices, `tests/guard_pins.py`, structure, score. At 7c0516c9: `tests/features_cycle.py` (69 checks pass), three of the random installs, and the measured 810.

## The null: a move changes no behaviour

The harnesses are the reviewer's own (not the fixer's), on the tree's `tests/plants.py` rig, with the solver run in process. Floats are compared by their exact bits. `solve_time_ms` is left out.

1. **Zone groups, whole solves.** Two cycles each: everything handed to the solver, its whole result, the action, plan, instants, failure count, fuse verdict and published payload. Every leaf is equal between base and head.

| groups | plain | fuse guard, fuse advisor running | tariff, PV, away, learned floor, pinned hours, forecast listener |
|---|---|---|---|
| 1 | equal | equal | equal |
| 2 | equal | equal | equal |
| 3 | equal | equal | equal |
| 6 | equal | equal | equal |
| none | not run | equal | not run |
| two floors | not run | equal | not run |

   Controls: the power schedule differs between the group counts; a room 0.05 degrees warmer moves the hash; dropping the warm start on the head moves the hash.

2. **Install matrix (the order of 25 December).** 20 named installs through two whole update cycles, service calls included: no hot water, no actuator, buffer, combi store, manual and written valve, curve, frequency, meters, duty control, the pump reporting cooling, the pump on hot water only, second heat source, two floors with mixed emitters, 2, 3 and 6 groups with stores, valves and a fuse, immersion and wood, on/off with price tiles. All 20 are equal.
3. **Random installs.** 28 seeded installs, one whole cycle each. Each optional entity key is present with probability one half, over seven layouts (one zone, two floors in two emitter mixes, 1, 2, 3 and 6 groups), with store, valve, modulation, duty, fuse, tariff, PV, quiet hours and hot water drawn. All 28 are equal, service calls included.
   This samples the pairs `enumerate.py d12-cells --pairs` lists; it does not cover them all. The comfort and cost measures of an independent plant were not run: with equal solver inputs, plans and service calls they cannot differ.
4. The six coordinator captures of `tests/golden.py` are equal. Version files, release notes and claim files are untouched.

## The five departures

1. Batch C's changes carried into the moved function: sound. All are present, in the base's order but for the listener case below.
2. `provenance` and `issued` added, the experiment an effect of its own: sound. The order at run time is the design's, and `n_stale_step_actuation.py` reads 26 on both trees, so no seam was hidden.
3. `SolveRecord` no longer builds the optimizer: sound, and closer to the design, which calls the module pure. `n_leaf_imports_solver.py` reads 0 on both trees.
4. Specific names: sound, no effect on behaviour.
5. Named types: sound.

The condition on the released pins (recorded before the plan is taken) holds: the swapped order is killed.

## The case read and not run: a forecast listener that raises

Run through eight whole cycles, 30 minutes apart, on both trees.

| listener | tree | failure count | plan age | repair issue | what the pump gets |
|---|---|---|---|---|---|
| raises from the second solve on | base | 1 to 7 | grows to 210 min | raised at the third | writes stop once the plan counts as stale, at 120 min |
| the same | head | stays 1 | 0 | never | follows the new plan, step by step, as without the fault |
| raises from the first solve on | base | 1 to 8 | none | raised at the third | nothing |
| the same | head | stays 1 | 0 | never | nothing |
| never raises (control) | both | 0 | 0 | none | equal on both trees |

So the body's reading is right, but it leaves out two effects: the repair issue is never raised, and the hand-back after a stale plan never happens. In the first case the head is the better one: the plan is new and the pump follows it. In the second case the head is quieter about a pump that gets no command. This does not block. The one listener is the debug collector, it raises only on a malformed horizon, and its encoder took every horizon of the rich solves above. The atomic commit is the approved design's rule, and the design's own table keeps a like result for an experiment that raises.

## Mutation

- The suite reads production source for a store of a read-only name: putting back the plain assignment of `_current_action` is killed by `tests/features_cycle.py`.
- Eight further defects of the reviewer's are killed there: pins recorded after the commit, `landed`, `planning` or the step stamp dropped, the tail before the experiment, the advisor's baseline ignored, its stored verdict not loaded, the guard's switch ignored. The reload's plan age dropped is killed by `tests/features.py`. An inert edit survives.
- Survivors are under Notes.

## Numbers

Structure passes, no row rises. Architecture score re-derived at 7fd308d0: dS +0.1463, `coord_footprint` 2446 to 2382, `coordinator_multiassigned_attrs` 96 to 89. The seven attributes have one writer now, so the fall is earned. The head merges cleanly with main. `tests/entities.py` and the whole gate were not run here. The red history of the range was not read here. `carry_audit.py check` counted no finding item in this file, with a carry removed as well, so it says nothing about the carries below; they were checked by eye.

## Notes

Note: behaviour: a raising forecast listener no longer leads to the repair issue or the hand-back (table above). A fence round the `issued` effect, like the one the tail's steps have, would settle it on any later edit of this file. Carry: dismissed: the only registered listener cannot raise on a horizon the coordinator builds

Note: tests: three edits survive `tests/features_cycle.py`, `tests/debug_collect.py`, `tests/finite_boundary.py` and `tests/features.py`: the fit of an experiment not adopted in the solve's tail, the weather provenance read after the solve, and the pins read before away mode is resolved. The last changes nothing today, since resolving away writes no override. Two more survive the cycle suite and were not run against `tests/features.py`: the next cycle's interval not set in the tail, and a second clock reading for the horizon. The statements are moved ones and this part removes no check of them. Carry: dismissed: gaps in checks older than this part, not opened by the move

Note: body: it names head 7fd308d0, says six structure rows fall where seven do, and says no behaviour changes where the listener case does. Carry: dismissed: paperwork the body refresh at the final head settles

Note: performance: in one random install (one group, seed row 17) the fuse advisor's what-if computes for many minutes in its worker process: the whole cycle took about 17 minutes on the head in this box. The base sits in the same worker call and ends with the same answer; its own time was not taken. Carry: dismissed: one drawn install, same work on the base, not this part's

RESULT groups 1,2,3,6 whole solves equal=yes
RESULT named installs equal=20/20
RESULT random installs equal=28/28
RESULT listener-raises departure=confirmed blocking=no
