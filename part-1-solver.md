# Part 1: R13-PER-ROOM-SOLVER-ALLOC

Contract: `design.md`, C1 to C3, C7 to C9, C13, C14, E7, E8. Verdict read at `4a44a6f34277cbe03b5208247b718418bf136c6e` (Batch D, not an ancestor of `origin/main`); `origin/main` is `d8f38327b87267b91f14ac81d5583ce166e986e0` (v11.3.1, where `68cabfb91f` removed idle `ZoneActuationSlot`). Round 5 aligns E8 with `zone_physics.py:299` per verdict `ef8b1df72d8145cf4c05e05b785ee9712996b95a`. Writes nothing to any device.

## Owning seam

`room_alloc.py` (new, pure, no Home Assistant import) owns the choice of ceilings. `zone_physics.py` gains what a thermostat does to an unvalved circuit; `valve_store.py` gains only `circuit_supply` (throttling-valve delivery is unchanged under E8 in this first cut); `optimizer.py` only calls. `coordinator.py` is not touched: the result travels in `OptimizationResult`.

## Shape

The ceiling is itself the unknown. Nothing chooses heat per room first and turns it into a ceiling afterwards. In this re-cut, E8 keeps houses behind a throttling valve (`not mixing_valve.is_throttling(p.mixing_valve_mode)` to enter, matching `zone_physics.py:299`, regardless of `buffer_tank_volume`) as today (`throttled_valve`) until `R13-VALVE-UA-LEARN` learns `valve_ua` from the tank residual.

1. **The thermostat law**, `openings(ceilings, air, shares, floor, lift)` (new): a room's opening is clip((ceiling - air) / band + 0.5, 0, 1); a room we do not control enters with the setpoint its thermostat reports, a silent one with the last it reported, one that is off with 0, one without a thermostat as open (C7, C8). Then C9's common lift. Off or silent counts as 0 in the sum of C9 and nowhere else. Every reader uses this one function: the rollout, the gradient, the judge, and part 2 on measured temperatures. So "open" means one thing everywhere.
2. **Physics.** `simulate_nzone(..., ceilings=None)`. A circuit's conductance is its own times its opening, in `_unvalved_flows` only (`nzone_valve_delivery` is untouched under E8 in this first cut). With None no line of today's path runs differently: a branch, not a multiplication by one, so the last bit holds. The opening is explicit in the step, so `nzone_substeps` adds the thermostat's slope: conductance times the greatest water-to-room difference, over the band, over the circuit's mass, held to the same `EULER_MONOTONE_MAX_RATIO`.
3. **Without a throttling valve** the pump makes the planned heat as long as the water can carry it through the open circuits. `circuit_supply(heat, conductance, node)` (new, in `valve_store.py`) is (heat + sum of conductance x node) / sum of conductance: the water a set of circuits needs. Supply = `circuit_supply` of the open circuits, at least `curve_flow_temp` as today (without that figure, `circuit_supply` alone), at most `direct_limits` and at most `circuit_supply` of all circuits plus `room_left` (C14). Heat over that is refused, as today. COP falls by the ratio of `flow_lift_factor` at the two supply temperatures (`compute_cop` drops a `flow_temp` handed to it unless `cop_flow_carnot` is on). This term exists only in a controlled house, so today's houses keep their COP. `curve_flow_temp` (`thermal_model.py:2922` on `origin/main`, `2971` at `4a44a6f342`) stays unpolluted by the shift because Part 2 carries Point 2's rule (`supply - shift_in_force` in `_fold_flow_lift`).
   - **The command** is made by the same function: `command_shift(heat, openings, node, room_left)` (new, `room_alloc.py`) = `circuit_supply` of the open circuits minus that of all, between 0 and `room_left`. Part 1 returns it per step beside the ceilings and applies it to nothing; part 2 adds it at the two writers.
4. **Behind a throttling valve — deferred under E8 (`throttled_valve`).** Neither `origin/main` nor `4a44a6f342` learns `valve_ua`, and `design.md` shows why that causes Point 1's repeatable loss when emitters are weaker than configured. `nzone_valve_delivery`, `_valved_flows`, `nzone_flow_set`, and `valve_target` are untouched in this first cut. Once `R13-VALVE-UA-LEARN` lands (with its harness committed and all 5 round-3 cells cleared at 30 min across the full weather set, including `equal rooms | leaky light`; `recut-valve.txt` §3 is exploratory only), the same `openings` law extends to `nzone_valve_delivery` with no change to the outer shape.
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

Before: options -> `zone_configs` -> `_solve_space` -> plan. After, only with a room that passes E1, E5 and E8: today's plan -> first plan -> `plan_ceilings` -> `_solve_space` with ceilings -> `_better_objective` -> `command_shift`. In shadow today's plan is what is returned to run.

## Invariants

One definition of the comfort terms (`zone_solver.py`). Pump, free and source heat equal delivered plus stored, lost and refused heat, to 1e-9 kWh, in every layout. The hot-water plan is not re-opened. Behind a throttling valve (`mixing_valve.is_throttling(p.mixing_valve_mode)`, matching `zone_physics.py:299`, regardless of `buffer_tank_volume`), `room_ceilings` is None and `command_shift` is None.

## Alternatives that lost

- **Heat per room first, then a ceiling from it** (round 1). Many openings must become one number per block; taking the peak temperature shuts every room at its own peak, a fixed addition gives the gain away, and behind a valve the heat balance can have no solution.
- **Heat and ceilings in one solve.** The spike's `joint`. Better in 16 of 21 cases, worse in 2; too many outer finite-difference unknowns.
- **Judging in shifted models**, 15 % either way (round 1). Two extra judges with an invented figure. A wrong loss is the product's learner's to correct (`house_heat_loss_scale`, `zone_learning.py`).
- **Build a `valve_ua` learner inside Part 1.** Requires `coordinator.py` and `store.py`, breaking Part 1's hot-file boundary and enlarging the re-cut; carried as `R13-VALVE-UA-LEARN` instead, with its proof recorded in `design.md` and `answers.md`.
- **Only the found setpoints as the start.** The descent stops near them: with thermostats 1 K over, the plan was up to 11 in J worse in two days than today's code.
- **A curve that follows the openings.** It would model a valve no one has.

## Sibling sites

By `git grep -n "emitter_share\|valve_ua(\|zone_caps\|thermostat_demand_kw\|held_zones" -- custom_components/heatpump_optimizer`. Changed: `simulate_nzone`, `_unvalved_flows`, `nzone_substeps`; `valve_store.py` gains `circuit_supply` only. Unchanged on purpose: `nzone_valve_delivery`, `_valved_flows`, `nzone_flow_set` (deferred under E8); the three yardsticks (above); `_flow_target`, `flow_setpoint_for_level` and `_power_to_displace_schedule` (they give today's command and never see an opening; the shift is added after them); `_nzone_top_equilibrium` and `_settled_groups`; `zone_groups.py` (restores `ZoneActuationSlot` via `R12-NZONE-CONFIG-FLOW` after `68cabfb91f` removed it on `origin/main`); `sysid.py` (does not arm with groups); `zone_learning.replay_params` (measured calling); `step_implicit_nzone` (measured steps, never a ceiling). Flow-curve bias learning is owned by Part 2's Point 2 carry (`coordinator.py` `_fold_flow_lift` -> `flow_lift.py` `FlowCurveBias.observe`), and `thermal_model.py` `curve_flow_temp` (`2922` on `origin/main`, `2971` at `4a44a6f342`) reads the unshifted bias once that carry lands.

## Evidence

- Failing first: `tests/features_plan.py`, four rooms without a tank, sun in one: today's plan has no `room_ceilings`, and the plant's number is above the one the ceilings give. And behind a throttling valve (`mixing_valve.is_throttling(p.mixing_valve_mode)`, including a small buffer `< 100.0` L such as default `35.0` L), `room_ceilings` is None and `command_shift` is None (E8 `throttled_valve`).
- `tests/room_plant.py` built here, with its own check: energy balance per layout, and agreement with a hand-solved single room. Every test house runs with settings proven read, the coordinator's own settings, and a settled start; closed-loop re-planning runs at **30 minutes** (the product's own interval) with **2 hours** beside it, across multiple weathers reporting mean and spread (standard error, min, max). Wrong-model rows count as rows that may not get worse.
- **Carry (verdict note 4): minimum flow plus water-fixing pump.** `tests/room_plant.py` runs C9 (`floor > 0`) together with a pump told a water temperature (C14), because C9's lift changes C14's shift in the same call.
- **Carry (verdict note 5): paired null definition.** Deterministic `today` vs `today` on the same weather seed differs by `0.00`. The noise floor of the new code path is the spread of `rule(no-op, equal rooms) - today` on the same weather seed across weather seeds; any repeatable rise above that floor fails the row.
- **Yardstick:** both plans get the same `_settlement_caps` object and one reference; the published saving's reference is byte-identical with and without ceilings. Mutation: hand `zone_caps` the opened share.
- **One physics.** One room with a thermostat we do not set, at the wanted temperature: `room_gain` is 0 to 1e-9 with no controlled ceiling free to move, and with one it is the gain of that ceiling alone. A silent room gives the same first plan as one reporting the same setpoint, and counts 0 in C9. Mutations: solve the first plan without the law; plan a silent room at 0.
- **The command.** In the plant with a pump that fixes water, the leaky house and the small emitter, found at the wanted temperature: no more in J and no more time under than the first plan's house. Run the learner of the losses in every arm. Mutations: shift 0; shift from the planned instead of the reported setpoints; `room_left` ignored in the plan. `command_shift` is 0.0 exactly with every circuit open.
- Metamorphic, `tests/physics_metamorphic.py`: ceilings far above the rooms give the plan without ceilings to 1e-9; swapping two rooms swaps the result; equal rooms get None; lowering one ceiling never warms that room.
- Null control: every golden fixture byte-identical; no claim file entry.
- **The lower bound.** The small emitter without a tank, its emitters 15 % weaker than the model's, found at the wanted temperature: no more in J than today's code. Mutation: bound at the room's minimum.
- Mutation targets: the 0.5 in the law, the common lift, the judge, the branch on None, the second start, the slope in `nzone_substeps`, E8 `throttled_valve` check.
- Cost: solve time with 4, 8 and 32 rooms on the D9 target. Not measured yet. Expected: up to four more pump solves with more sub-steps in a controlled house (first plan, plan with our rooms open, two candidates), two once the ceilings of the last plan are the start; unchanged for all others. Over the D9 budget the second start is taken once a day, not dropped.

## D12

The umbrella's matrix, both arms in the plant. Its non-throttled rows (no valve, `mixing_valve_mode == none` at any buffer volume, emitters, room sources, free hydronic heat, pump kind, wrong model) are this part's to run; throttling-valve rows (`mixing_valve.is_throttling(p.mixing_valve_mode)`, including small buffer `< 100.0` L / default `35.0` L) assert E8 (`room_ceilings is None`, `command_shift is None`, reason `throttled_valve`). Until part 2 the plant applies the ceilings directly.

## Order and hot files

After R12-NZONE-CARD-DOCS (and `ZoneActuationSlot` restored in `zone_groups.py` by R12-NZONE-CONFIG-FLOW). Hot: `optimizer.py`, `zone_physics.py`, `valve_store.py` (`circuit_supply` only). No coordinator slot. New lines live in `room_alloc.py`; the calls in `optimizer.py` stand at a cap and are paid by moving the lines that fold group trajectories for the result into `zone_solver.py`. The architecture score: `design.md`, Order and budgets.

