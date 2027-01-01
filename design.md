# design/r13-speed: starts side by side, and one valved walk (R13-SEAM-SPEED)

Second round. Findings D9-s1-02 (#5434), D14-s3-06 (#5432), D9-s3-04 (#5508); ADR-R13-007. Base: `handoff-wip/r13-step-kernel-wip` at 7cff53f5ae, called "before". Prototype: `prototype/round2.patch` on that head, called "after". Times are CPU over `reference_solve` sampled through the solve, times 0.115 s: seconds on a Pi 4 as round 1 counts them, good to about 10 %.

## In short

- **Solves get 1.8 to 4.2 times faster, and no schedule or cost moves.** 48 houses were solved on both trees. Only the count of work done (`work_spent`) differs, in 3 one-zone houses: up by a fifth at most, from starts that run again.
- **Two steps.** All starts of a solve descend in one batch. Behind a valve the tank's bounds are asked of many sub-steps at once.
- **One owner per law.** The free step is `_valved_flows` itself with its bounds left to the caller, not a second spelling.
- **22 of 48 houses stay over 60 s.** They are listed below; the owner decides about them.

## Shape

1. **Starts side by side.** `_with_continuation` and `_multi_start_minimize` in `optimizer.py` hand their descents to the existing `run_together` in `lockstep.py`. `MAX_BATCH_ROWS` goes from 97 to 388, four gradients. `run_sequentially` goes, and `run_in_order` no longer runs the first start alone. A start that overtook one which met the supply ceiling runs again, as `run_in_order` already does.
2. **Under a budget, in order.** `Work.cap` gives a run a quarter of what is left when it starts. So where `work.current().budget` is set, both places run one start after the other. Plans were equal in 5 of 5 houses at 30,000 units and in the one tried at 18,750.
3. **One valved step, asked now or later.** `_valved_flows` and `nzone_valve_delivery` read `asked`, a field of `_Step` in the first. With it false they leave out the tank's ceilings, the wood tank's ceiling and, with one tank, what the tank can back. They return what those bounds need (`_Asks`). `_bound_at` then calls the same `tank_charge_rate` and `tank_bounded_draw` over all sub-steps kept. Where one binds, the steps before it stand.
4. **Two tanks ask what each can give on the way.** The wood tank's share needs it in every sub-step. Left out, the parts can also miss the draw in its last bit, and plans moved in the prototype.
5. **No house pays for a bound that keeps binding.** `_Reach` walks by the whole law after a bound, for twice as many steps each time a free run met one again, and as long as one binds. It lives for one trajectory call, across spans.
6. **At most 72 sub-steps are kept** before the bounds are asked. Without it a 10 l tank took up to 37 MB.
7. **The pump's law is folded once a step.** `carnot_law`, `map_law` and `priced_law` in `cop_law.py` return the law as a function of the water. They take the place of `carnot_ratio` and `priced`; `map_cop` calls `map_law`. Each law has one spelling. `_batch_cop` becomes `_batch_cop_law(...)(tank)`. The pump heat becomes an object with `at(step, rows)`, which removes reflective writes.
8. **`wood_share` skips branches no row is in.** Same values.
9. **The stamp goes** (`assign_dropping_stamp`, `_stamp`): `_prepared_plant` compares the fields. Both reflective writes of `zone_physics.py` go with it. Comparing costs 1.9 µs a step (the review's figure).

`simulate_trajectory_batch`, payloads, entities, settings and stored data stay as they are. `solve_gate.py` needs no change, nor does `work.py`.

| fact | owner |
|---|---|
| draw, wood side, balance, ceilings | `valve_store.py`, called by `_valved_flows` alone |
| when the bounds are asked | `_run_span`, `_Reach`, `_bound_at` in `zone_physics.py` |
| COP as a function of the water | `cop_law.py` |
| which starts share a batch | `lockstep.py` |

## Every kind, with its figure

Each row is a whole solve of 96 steps; kinds come from the setup's options (`prototype/houses.py`). The form takes buffers from 10 l, and its default is 35 l.

| seconds, before and after | 10 l | 20 l | 35 l | 60 l | 100 l | 200 l | 300 l | 750 l |
|---|---|---|---|---|---|---|---|---|
| one tank | **612, 169** | **303, 97** | 165, 49 | 113, 37 | 66, 22 | 36, 14 |  | 15, 7 |
| one tank, one zone | **145, 62** |  | 52, 20 |  | 13, 5 |  |  |  |
| one tank, hot water | **447, 110** |  | 137, 41 |  |  |  |  |  |
| two tanks | **1416, 440** |  | **554, 172** | **537, 174** | **248, 95** | 118, 44 |  | 41, 18 |
| two tanks, one zone |  |  | 51, 22 |  | 12, 5 |  |  |  |
| two tanks, hot water |  |  | **385, 106** |  | 92, 34 |  |  |  |
| joined tanks |  |  | **1462, 454** |  | **449, 135** | **281, 88** |  | 76, 30 |
| slab shunt |  |  | 153, 50 |  |  |  |  |  |
| upper valved, slab direct | **332, 105** |  | 142, 47 |  |  |  |  |  |
| valve set by the plan |  |  | 175, 47 |  |  |  |  |  |
| COP map | **823, 235** |  | **340, 81** |  |  |  |  |  |
| two tanks, COP map |  |  |  |  | **497, 197** | 185, 60 |  |  |
| bent emitters |  |  | 115, 32 |  |  |  |  |  |
| three zones |  |  | **208, 79** |  |  |  |  |  |
| two tanks, three zones |  |  |  |  | **268, 91** |  |  |  |
| second source |  |  | **579, 264** | **312, 175** |  |  |  | 46, 20 |
| wood coil |  |  | **361, 126** |  | 186, 59 |  |  |  |
| combi store, layered |  |  |  |  |  |  | 37, 12 |  |
| combi store, uniform |  |  |  |  |  |  | 37, 12 |  |
| combi store, tank in tank |  |  |  |  |  |  | 38, 13 |  |
| combi store, layered, one zone |  |  |  |  |  |  | 8, 3 |  |
| pump on or off only |  |  | 171, 56 |  |  |  |  |  |
| four-way valve, two tanks |  |  |  |  | **246, 96** |  |  |  |

**Bold: over 60 s after.** Three stand on the limit: 62 (one zone, 10 l), 60 (two tanks, COP map, 200 l) and 59 (wood coil, 100 l). Memory grows by 7 to 18 MB a solve (`ru_maxrss`; B5 allows 32). Not run: pairs of the rare kinds, such as a second source with a COP map.

**Per gradient batch, 30 kinds** (`prototype/pair.txt`): the walk makes 28 faster, by 1.03 to 1.75 times with one start. The second source is level within the noise (about 5 %): each of its sub-steps is asked, as before. All 30 are equal to the bit, each row alone and in a batch.

| kind | one start, before and after, ms | four starts |
|---|---|---|
| tank at its ceiling, 35 l | 174, 152 | 206, 178 |
| wood tank at its ceiling | 215, 207 | 252, 229 |
| second source, 60 l | 522, 528 | 656, 621 |
| the same, held at 45 °C | 500, 494 | 568, 566 |

**Why the rest stays slow.** The time is sub-steps times gradients. Fewer sub-steps move plans, which ADR-R13-007 refuses. A second source adds its own steps inside each sub-step; folding those was not tried.

## One limit

60 s on a Pi 4 is about 520 reference solves on any machine. The check is per kind, in the rows of R13-STRESS-GUARD: a kind under the limit may not rise above it. A kind above it stands in a list with its figure, which may only fall. The "30-second" comment in `optimizer.py` goes.

- **#5508.** `summer/1z/space/valve` is recorded at 1.54 and cost 4.40 in round 1's measurement. Re-record it with the reason, and print every row that has drifted by more than the per-merge factor.
- **#5432.** Calls on the replayed day: 4,876,150 before, 4,807,785 after; 4,049,228 on 23 December. This design does not bring December's count back. Gate the exact count in `tests/replay.py` so that it may only fall. What is left is spread over other modules.

## Alternatives refused

- **A free walk of its own with buffers reused** (round 1). Faster per batch for one tank (91 against 141 ms, four starts) and up to 1.4 times slower than before at a ceiling. It spells the draw, the wood side and the balance again.
- **The bounds left out for two tanks too.** No faster, and it needs the last-bit repair of point 4.
- **A hand-written COP in the walk.** 5 to 12 % faster, and a second spelling.
- **The first start alone, the rest after it**, as `run_in_order` does today. Up to 18 % slower in four of five houses, with the same extra work. So all start together, short horizons too.
- **582 rows a batch.** No clear gain over 388 in five of six houses, and up to 4 MB more.
- **One matrix per sub-step, fewer sub-steps, longer spans.** As in round 1: they move plans or win nothing.

## Evidence, by file

Failing first: the listed figures in `tests/stress.py`; the call count in `tests/replay.py`; reflective writes at most 13 in `tools/audit/archscore/counters.py`. Guards, green from the start:

1. `tests/features_surface.py`: the walk equals `_valved_flows` asked in every sub-step, to the bit, over the 30 kinds of `prototype/kinds.py`. Its null arm shows that each bound did bind in some row.
2. `tests/features_plan.py`: with a budget, a solve equals the same solve run one start at a time.
3. `tests/features_model.py` has the unread tank: the COP of a tank that reads no number is the reference's. The prototype broke it once, and `fmax` holds it.

Pins that change by name: in `tests/guard_pins.py` the four "lockstep:" pins on `MAX_BATCH_ROWS`, on 97 and 98 rows, on `run_in_order` and on `run_sequentially`; "STEP-SPEED only what can be edited in place is watched"; the pins that read `_stores_backing`'s share as an array, which is `None` for the whole draw. In `tests/features_model.py` the calls of `carnot_ratio`. In `tests/features_plan.py` "the continuation moves every two-floor start", which compares the batch it is handed.

Mutation targets: each bound dropped from `_bound_at`; the kept steps one too many; `_Reach` never asking again; the budget's order; the re-run of an overtaken start; the last-bit branch in `_stores_backing`.

**Run on the prototype.** `tests/env_drift.py --all` against "before": no drift in 57 scenarios, so no golden is claimed. `tests/features_model.py` (its five calls of `carnot_ratio` rewritten), `tests/features_surface.py` and `tests/physics_metamorphic.py` pass. `tests/features_plan.py` and `tests/guard_pins.py` fail only on the pins named above, two of which I stood in for to read the rest. Not run: `tests/features.py`, `tests/stress.py`, the replayed day's CPU ratio, a real Pi.

## Budgets

`tests/structure.py` refuses the prototype: functions over complexity 15 up 2, over 25 up 1, module excess up 7, one member name and one import. The fixer splits `_run_span` in three (the standing tank, the valved walk, the books), which should pay the first two. No raise is asked for. Architecture score, before to after: dS 0, no metric rises, so no copy is added and no function gets an eleventh parameter. Reflective writes read 14 against 15; the pump heat as an object takes away the two that hang on functions.

## Order and neighbours

1. Starts side by side, the budget's order, the pins. Alone this gives most of the gain for two tanks (review: 252 to 107 at 100 l).
2. The laws folded per step, the pump heat as an object, the stamp gone (#5432).
3. The walk and its equality test (#5434).
4. The limit, its list, the re-recorded row (#5508), on R13-STRESS-GUARD.

**Files:** `lockstep.py`, `optimizer.py`, `zone_physics.py`, `thermal_model.py`, `valve_store.py`, `cop_law.py`, `zone_groups.py`. The lead has allowed `thermal_model.py` and `valve_store.py`, after R13-SEAM-STEP-KERNEL. `cop_law.py` and `zone_groups.py` are new to the roster's list: the second changes one line (`sum_circuits` adds two circuits directly). **Needed from the kernel:** `_valved_flows`, `step_nodes`, `_Step`, `_Flows` and `StepOperators.laws` as at 7cff53f5ae.

**To R13-QUICK-SOLVE:** a quick solve has one start, so only the walk helps it: about 1.4 to 1.5 times per batch in most kinds. From the plan's estimates that is about 8 s with one zone and a tank, 28 s with two, 23 to 31 s with a wood tank. Not measured.

**A home sees** the same plan, sooner. No setting, entity or stored value changes.
