# Part 1: R13-PER-ROOM-SOLVER-ALLOC

Contract: `design.md`, C2, C3, C8, C9, E7. Base 4a44a6f34277cbe03b5208247b718418bf136c6e. Writes nothing to any device.

## Owning seam

`room_alloc.py` (new, pure, no Home Assistant import) owns the choice of ceilings. `zone_physics.py` gains what a ceiling does to a room; `optimizer.py` only calls. `coordinator.py` is not touched: the result travels in `OptimizationResult`.

## Shape

1. **Physics.** `simulate_nzone(..., ceilings=None)`, an array of K rooms by n steps. A room's emitter opens by clip(ceiling + 0.5 - room temperature, 0, 1), the proportional band of a radiator thermostat; an uncontrolled room is 1. The delivery then uses `emitter_share` times that opening, in both the unvalved branch and `nzone_valve_delivery`. With None, no line of today's path runs differently: a branch, not a multiplication by one, so the last bit holds.
2. **The missing cost.** The same heat through fewer open emitters needs warmer water. Behind a throttling valve: the tank follows from the delivery the open area allows, and COP is priced on the tank already. Without one: supply temperature = `curve_flow_temp` of today, or what the open area needs if that is higher, and the COP falls by the ratio of `flow_lift_factor` at the two supply temperatures (`compute_cop` drops a `flow_temp` handed to it unless `cop_flow_carnot` is on, so handing it over would price nothing); heat the open area cannot take at the supply limit is not delivered. This term exists only with ceilings, so today's houses keep their COP.
3. **Allocation**, `allocate(problem) -> ceilings | None` (new). Given the solved pump heat, choose heat per room and step: minimise comfort terms (as `comfort_terms`) plus price times the loss from warmer water, subject to 0 <= room heat <= emitter limit, sum = delivered heat, and C9. The rooms are linear in heat (`StepOperators`) and the water temperature is a maximum over rooms of affine terms, so the problem is convex once the COP slope is fixed at the solved plan. Solved by projected gradient with the backward (adjoint) pass over `StepOperators`: one pass forward and one back per iteration, whatever the number of rooms.
4. **Ceilings from heat.** Blocks of at most 6 hours, cut at each room's day and night boundary; slab rooms by boundary only. The block's ceiling is the highest planned temperature in it while the room takes heat, else its minimum; clipped by C3; a manual change replaces it (C6).
5. **C9** is applied to the ceilings: open the controlled room with the least added cost until the open shares sum to 1; a room under a person's change is never one of them; return None when that fails.
6. **One more solve** of the pump's plan with these ceilings fixed, by the same `_solve_space`, started from the plan in hand; then allocate once more. No further turns.
7. **Judge.** Both plans are rolled out by the full model and priced by the same objective the solver uses, in three models: nominal; losses +15 % with mass -15 %; losses -15 % with mass +15 %. The ceilings are kept only if they win in all three by more than the margin: 1 % of the day's cost or 0.5 K2h of comfort at its weight, whichever is larger (assumption, set by the plant's noise). Else the result has no ceilings and the first plan is returned unchanged, bit for bit.

`OptimizationResult.room_ceilings`: None, or per group id a series. Beside it `room_gain`, the judged gain also when it was refused. Part 1 shows it in diagnostics and stores nothing; part 2 keeps the days that E7 counts, so those days start with part 2. The first plan is always solved first and alone, so a refusal costs time and changes nothing.

## Data flow

Before: options -> `zone_configs` -> `_solve_space` -> plan. After, only with a room that passes E1 and E5: the same, then allocate -> solve again -> judge -> plan with or without ceilings.

## Invariants

The comfort terms have one definition (`zone_solver.py`). The building cost stays a function of zones and temperatures only, and the power cost of power only, as the R12-NZONE-SOLVER design left them. `sum` of room heat equals delivered heat to 1e-9 kWh. The hot-water plan is not re-opened.

## Alternatives that lost

- **A general QP package.** The integration ships numpy and scipy only.
- **Ceilings as more variables of the outer solver**, as the spike does: 16 for four rooms, 128 for 32, each a rollout per gradient. Good for a spike, too slow on the target.
- **Skip the second solve.** The first plan spreads its heat for open rooms; without a second solve the comfort gain stays and the bill's does not.
- **Judge in one model.** Point 4 of the spike.

## Sibling sites

By `git grep -n "emitter_share\|valve_ua(\|zone_caps\|thermostat_demand_kw\|held_zones" -- custom_components/heatpump_optimizer`. Changed: `zone_physics.py`, `valve_store.py`, and in `zone_solver.py` the functions `zone_caps`, `thermostat_demand_kw` and `held_zones`: caps and demand must read the opening too, or a closed room still asks for heat. Not changed: `zone_groups.py` (stores the share), `sysid.py` (does not arm with groups), and the readers in `thermal_model.py`, `pump_schedule.py` and `coordinator.py`, which work on the whole house before any ceiling exists; the fixer confirms each by reading it to its tail. `zone_learning.replay_params` already scales the emitter by calling and stays. `step_implicit_nzone` serves replays of measured steps and gets the measured calling, never a ceiling.

## Evidence

- Failing first: `tests/features_plan.py`, four rooms, sun in one: today's plan has no `room_ceilings` and the plant's number is above the one the ceilings give.
- `tests/room_plant.py` built here, with its own check: energy balance, and agreement with a hand-solved single room.
- Metamorphic, in `tests/physics_metamorphic.py`: ceilings far above the rooms give the plan without ceilings to 1e-9; swapping two rooms swaps the result; equal rooms get None; lowering one ceiling never warms that room.
- Adjoint against finite differences, 1e-6 relative, K of 1, 4 and 32.
- Null control: every golden fixture byte-identical; no claim file entry.
- Mutation targets: the 0.5 K opening, the C9 sum, each of the three judges, the branch on None.
- Cost: solve time with 4, 8 and 32 rooms on the D9 target. Expected about twice today's for a house with rooms (a second solve), unchanged for all others; not measured yet.

## D12

The umbrella's matrix, both arms in the plant. Its rows for layout, valve mode, tank size, emitter and pump kind are this part's to run; until part 2, the plant applies the ceilings directly.

## Order and hot files

After R12-NZONE-CARD-DOCS. Hot: `optimizer.py`, `zone_physics.py`, `valve_store.py`. No coordinator slot. New lines live in `room_alloc.py`; the calls in `optimizer.py` stand at a cap and are paid by moving the lines that fold group trajectories for the result into `zone_solver.py`.
