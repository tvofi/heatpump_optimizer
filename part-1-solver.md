# Part 1: R13-PER-ROOM-SOLVER-ALLOC

Contract: `design.md`, C1 to C3, C7 to C9, C13, C14, E7. Base 4a44a6f34277cbe03b5208247b718418bf136c6e. Writes nothing to any device.

## Owning seam

`room_alloc.py` (new, pure, no Home Assistant import) owns the choice of ceilings. `zone_physics.py` and `valve_store.py` gain what a thermostat does to a circuit; `optimizer.py` only calls. `coordinator.py` is not touched: the result travels in `OptimizationResult`.

## Shape

The ceiling is itself the unknown. Nothing chooses heat per room first and turns it into a ceiling afterwards.

1. **The thermostat law**, `openings(ceilings, air, shares, floor, lift)` (new): a room's opening is clip((ceiling - air) / band + 0.5, 0, 1); a room we do not control enters with the setpoint its thermostat reports, a silent one with the last it reported, one that is off with 0, one without a thermostat as open (C7, C8). Then C9's common lift. Off or silent counts as 0 in the sum of C9 and nowhere else. Every reader uses this one function: the rollout, the gradient, the judge, and part 2 on measured temperatures. So "open" means one thing everywhere.
2. **Physics.** `simulate_nzone(..., ceilings=None)`. A circuit's conductance is its own times its opening, in `_unvalved_flows` and `nzone_valve_delivery`. With None no line of today's path runs differently: a branch, not a multiplication by one, so the last bit holds. The opening is explicit in the step, so `nzone_substeps` adds the thermostat's slope: conductance times the greatest water-to-room difference, over the band, over the circuit's mass, held to the same `EULER_MONOTONE_MAX_RATIO`.
3. **Without a throttling valve** the pump makes the planned heat as long as the water can carry it through the open circuits. `circuit_supply(heat, conductance, node)` (new, in `valve_store.py`) is (heat + sum of conductance x node) / sum of conductance: the water a set of circuits needs. Supply = `circuit_supply` of the open circuits, at least `curve_flow_temp` as today (without that figure, `circuit_supply` alone), at most `direct_limits` and at most `circuit_supply` of all circuits plus `room_left` (C14). Heat over that is refused, as today. COP falls by the ratio of `flow_lift_factor` at the two supply temperatures (`compute_cop` drops a `flow_temp` handed to it unless `cop_flow_carnot` is on). This term exists only in a controlled house, so today's houses keep their COP.
   - **The command** is made by the same function: `command_shift(heat, openings, node, room_left)` (new, `room_alloc.py`) = `circuit_supply` of the open circuits minus that of all, between 0 and `room_left`. Part 1 returns it per step beside the ceilings and applies it to nothing; part 2 adds it at the two writers.
4. **Behind a throttling valve** the water is given and the heat follows. A circuit draws its opened conductance times (inlet - emitter), the inlet being min(tank, curve) as today, or the tank for a group that `bypasses_valve`. Closing a room gives the others nothing at once; its heat stays in the tank, and the pump is planned again on a warmer tank. No equation asks that the room heats sum to a set figure, so none can lack a solution. The COP is priced on the tank already.
   - **The curve** is set by `nzone_flow_set`, unchanged, on the full shares. It does not read the openings, because the device does not: a manual or smart_read valve keeps its curve, and a written one turns a target into a curve the same way (`flow_target_for_indoor` calls the same function).
   - **What a smart_write valve is sent** is unchanged: the plan's `valve_target` (`_derive_hold_schedule`, `_command_valve_target`), indoor or flow. The candidate below is solved with the targets of the plan in hand.
   - A second source in series (`source_lifts`) heats only what the circuits draw, so a closed room lowers it; its fuel is in the objective already.
5. **Choosing**, `plan_ceilings(problem, start) -> ceilings` (new): the pump's heat held, minimise the solver's own objective over one ceiling per room and block, between C3's bounds, by L-BFGS-B. The gradient is the batched finite difference the outer solver already runs (`fd_gradient.py`), measured first with 32 rooms; a backward pass over `StepOperators` is written only if the D9 budget fails, because it would be a second copy of the rollout. Starts: the ceilings of the last plan; with none, the setpoints found, and each room's highest planned temperature in the block, where its thermostat begins to limit. The better one goes on. Rounded up to the device's step. In a block with forecast heat the pump cannot turn down, C9 sets both bounds to the upper one.
6. **Blocks.** Four equal blocks a day, from the start of the day, for every room. A slab room needs no rule: the slab is in the rollout. A room's lower bound is C3's, the wanted temperature plus half the band. In the block that is running, the lower bound of a ceiling is the command that stands, so the plan never counts on a drop part 2 would not make.
7. **One judge, one physics** (C13).
   - Today's plan is solved as today. It is what runs until the first write, and it starts the rest.
   - *First plan:* `_solve_space` with the thermostat law, every thermostat where it is, solved until solving again gains nothing. That is its reserve against a false gain.
   - *Candidate:* `plan_ceilings`, then `_solve_space` with the ceilings fixed. Twice: from the first plan, and from the plan with all our rooms open, unless the thermostats were found open. The second is what makes the result not depend on where they were found.
   - Adopt a candidate only if `_better_objective(first, candidate) is candidate`, which is how a valve's hold schedule is adopted today. Otherwise the first plan stands and the command to each thermostat is the setpoint found. No margin, no second model: the next cycle starts from these ceilings.
8. **One yardstick.** `zone_caps`, `thermostat_demand_kw` and `held_zones` do not change and never see a ceiling. Both plans are priced with the same `_settlement_caps`, and the reference for the saving is built once, before any ceiling exists.

`OptimizationResult.room_ceilings`: None, or per group id a series. Beside it `room_gain`, the judged gain over the first plan, also when refused, and `command_shift`, a series in kelvin. Part 1 shows them in diagnostics and stores nothing.

## Data flow

Before: options -> `zone_configs` -> `_solve_space` -> plan. After, only with a room that passes E1 and E5: today's plan -> first plan -> `plan_ceilings` -> `_solve_space` with ceilings -> `_better_objective` -> `command_shift`. In shadow today's plan is what is returned to run.

## Invariants

One definition of the comfort terms (`zone_solver.py`). Pump, free and source heat equal delivered plus stored, lost and refused heat, to 1e-9 kWh, in every layout. The hot-water plan is not re-opened.

## Alternatives that lost

- **Heat per room first, then a ceiling from it** (round 1). Many openings must become one number per block; taking the peak temperature shuts every room at its own peak, a fixed addition gives the gain away (the review's measurement), and behind a valve the heat balance can have no solution.
- **Heat and ceilings in one solve.** The spike's `joint`. Of 21 cases it is better in 16, by up to 9 % in thirteen and by 13 to 30 % in three (small emitter and fire without a tank, fire with a written valve), and worse in two; but the outer solver works by finite differences, one rollout per unknown and gradient.
- **Judging in shifted models**, 15 % either way (round 1). Two extra judges with an invented figure. A wrong loss is the product's learner's to correct (`house_heat_loss_scale`, the ratios of `zone_learning.py`); part 1 reads the corrected parameters like every other solve and adds no learner. `diagnosis.py` compares predicted with measured for the whole house only, and is not used.
- **Only the found setpoints as the start.** The descent stops near them: with thermostats 1 K over, the plan was up to 11 in J worse in two days than today's code.
- **A curve that follows the openings.** It would model a valve no one has.

## Sibling sites

By `git grep -n "emitter_share\|valve_ua(\|zone_caps\|thermostat_demand_kw\|held_zones" -- custom_components/heatpump_optimizer`. Changed: `simulate_nzone`, `_unvalved_flows`, `_valved_flows`, `nzone_substeps`, `nzone_valve_delivery`. Unchanged on purpose: the three yardsticks and `nzone_flow_set` (above); `_flow_target`, `flow_setpoint_for_level` and `_power_to_displace_schedule` (they give today's command and never see an opening; the shift is added after them); `_nzone_top_equilibrium` and `_settled_groups` (the tank's charge ceiling and the thermostat reference, both of the house without ceilings); `zone_groups.py` (stores the share); `sysid.py` (does not arm with groups); `zone_learning.replay_params` (measured calling); `step_implicit_nzone` (measured steps, never a ceiling). The readers in `thermal_model.py`, `pump_schedule.py` and `coordinator.py` work on the whole house before a ceiling exists; the fixer reads each to its tail.

## Evidence

- Failing first: `tests/features_plan.py`, four rooms, sun in one, once without a tank and once behind a valve: today's plan has no `room_ceilings`, and the plant's number is above the one the ceilings give.
- `tests/room_plant.py` built here, with its own check: energy balance per layout, and agreement with a hand-solved single room.
- **Yardstick:** both plans get the same `_settlement_caps` object and one reference; the published saving's reference is byte-identical with and without ceilings. Mutation: hand `zone_caps` the opened share.
- **One physics.** One room with a thermostat we do not set, at the wanted temperature: `room_gain` is 0 to 1e-9 with no controlled ceiling free to move, and with one it is the gain of that ceiling alone. A silent room gives the same first plan as one reporting the same setpoint, and counts 0 in C9. Mutations: solve the first plan without the law; plan a silent room at 0.
- **The command.** In the plant with a pump that fixes water, the leaky house and the small emitter, found at the wanted temperature: no more in J and no more time under than the first plan's house. Run the learner of the losses in every arm. Mutations: shift 0; shift from the planned instead of the reported setpoints; `room_left` ignored in the plan. `command_shift` is 0.0 exactly with every circuit open.
- Metamorphic, `tests/physics_metamorphic.py`: ceilings far above the rooms give the plan without ceilings to 1e-9; swapping two rooms swaps the result; equal rooms get None; lowering one ceiling never warms that room; behind a valve, closing one room never cools another through the water and never lowers the tank.
- `nzone_flow_set` returns the same curve with and without ceilings; the target sent to a smart_write valve is the plan's.
- Null control: every golden fixture byte-identical; no claim file entry.
- **The lower bound.** The small emitter without a tank, its emitters 15 % weaker than the model's, found at the wanted temperature: no more in J than today's code. Mutation: bound at the room's minimum.
- Mutation targets: the 0.5 in the law, the common lift, the judge, the branch on None, the second start, the slope in `nzone_substeps`.
- Cost: solve time with 4, 8 and 32 rooms on the D9 target. Not measured yet. Expected: up to four more pump solves with more sub-steps in a controlled house (first plan, plan with our rooms open, two candidates), two once the ceilings of the last plan are the start; unchanged for all others. Over the D9 budget the second start is taken once a day, not dropped.

## D12

The umbrella's matrix, both arms in the plant. Its rows for layout, valve mode, tank size, emitter, sources and pump kind are this part's to run; until part 2 the plant applies the ceilings directly.

## Order and hot files

After R12-NZONE-CARD-DOCS. Hot: `optimizer.py`, `zone_physics.py`, `valve_store.py`. No coordinator slot. New lines live in `room_alloc.py`; the calls in `optimizer.py` stand at a cap and are paid by moving the lines that fold group trajectories for the result into `zone_solver.py`. The architecture score: `design.md`, Order and budgets.
