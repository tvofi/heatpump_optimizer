R12-NZONE-PHYSICS. The zone groups R12-NZONE-SCHEMA stores now run in the heat model: any number of zones, 1 to 32, on one implicit step. Built on `design/r12-nzone-physics-r2` at `b41ce49608a797377389793b51e61d57ec20d171` as amended by `design/r12-nzone-physics-reconcile` at `78359e6f99eb15b8c45f1fbd36a3d6d74a04d687`.

stacked on `2d9479b74e15db7a5bca0523d4694e53dc01b3b5` (R12-NZONE-SCHEMA, `handoff/r12-fix-nzone-schema`) and stacked on `5d8cfe4d2524a4cac31f143eb0a92b75d2f6cd40` (R12 plant shape part 2, `handoff/r12-fix-plant-shape-f-p2`). #4905 and #4859 are on main and in the merge base. The diff that is this group's own is `git diff 5d8cfe4d2524a4cac31f143eb0a92b75d2f6cd40 HEAD` less the schema's files.

No form writes zone groups yet, so no install runs the new step until R12-NZONE-CONFIG-FLOW. An install without them runs the arithmetic it ran before.

- `zone_physics.py` (new, pure): `build_step_operators` factors the coupled air and slab balance once per horizon step, `step_air_slab` takes the step, and `simulate_nzone` walks a batch. The pump's heat is handed in as kW, never as power, so the split over groups stays apart from the compressor's law.
- The step is backward Euler with each slab eliminated from its own balance. Its matrix has a non-negative inverse at any mass and step length, so the air and the slabs never need sub-steps. Only the draw through a valve is explicit, and `nzone_substeps` divides the step for that alone.
- `valve_store.py`: K-circuit draw, curve, top equilibrium and second-source split. `zone_bypasses_valve` answers for the house whether any circuit goes around the valve; the draw and the diagram read each group's own flag. An unvalved plant's `direct_excess_kw` is taken per circuit.
- The two-floor store laws moved from `thermal_model.py` to `valve_store.py`, and the body of `_simulate_step_two_zone` to `zone_physics.step_legacy_two_zone`, so both steps use one copy.
- `topology.py` and `process_plant.py` draw one place per group; `slab_seed.py` and `diagnosis.py` read the groups; `ThermalParameters.several_zones` decides which layouts the plant can have.

## Departures from the design note and the brief

- `presets.derive_zone_groups` is not built. Nothing calls it before the zone-group editor, and an uncalled function is what the mandate of 2026-12-24 took out of this group's scope, for `dead_top_level_symbols`. Its caller is R12-NZONE-CONFIG-FLOW, which builds it with the editor. Pending the orchestrator's confirmation: that ruling names three other functions and not this one.
- The air product is `np.einsum`, not a BLAS product. `h @ S` gives a schedule alone another float than the same schedule as a batch row (K = 2 and up); `einsum` gives the same one for K = 1 to 32. The trajectory contract is bit for bit.
- "Exact balance under 1e-12 kWh" holds for 32 rooms of 0.01 kWh/K joined in a row at 5 kW/K. With every room joined to every other the worst of 64 random steps is 1.1e-11 kWh, and the check holds that case to 1e-10.
- The joined tanks' `g` in the sub-step count takes the pump's nominal heat, so the count is one figure per plant and a schedule alone is divided as its batch is. `coupling_flux_kw` still stops each sub-step at the tanks' equilibrium.
- `zone_groups.py` gains the groups as arrays and the state helpers; `StepOperators` has no field its step does not read.
- The checks are in `tests/features_surface.py`, not `tests/features_model.py`: `features_freeze.py` places a span by its modules, and it lists neither zone module.
- A group list with a circuit around the valve beside a wood tank is kept, and the plant then runs one tank with the wood heat folded in. `validate_zone_groups_payload` refuses the pair at a save.

## What the next groups meet

- R12-NZONE-SOLVER: `simulate_trajectory_batch` returns `zone_air` and `zone_slab`, `[B, K, n + 1]`, beside the house's tracks; `ThermalParameters.several_zones` is the condition its `buffer_modelled` callers need. `dhw`'s joint walk steps one step at a time, so it factors the operators at every step.
- R12-NZONE-CYCLE-SURFACE: a state without `zone_temperatures`, or with another number of them, opens every group at the house's room and slab. A `room_heat_kw` with one column per group is taken as is; one with any other number of columns is summed and shared by area.
- R12-NZONE-CARD-DOCS: the edges and the plant of a house with groups name `zone_<group id>` and no `upper_zone`. Its sensor slots still name the two floors' places.

## Alternatives

- Explicit Euler with more sub-steps: one step of the 32-room house ends more than 1000 K outside the range of its stores, so it would need close to 4000 sub-steps (155 kW/K x 0.25 h over 0.01 kWh/K).
- A factor per sub-step with the valve's conductance inside the matrix: the matrix would then differ per row and per step, and could not be shared by a batch.
- Keeping the two-floor laws in `thermal_model.py`: `zone_physics` would import it and close a cycle, or hold a second copy of the wood-tank bound.

## Head

`11c74a8bf61cefcfff7315161719e217d0878372`: R12-NZONE-SCHEMA and R12 plant shape part 2 merged in at the heads named above.

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --probe --diff origin/main...HEAD --mutant 'custom_components/heatpump_optimizer/thermal_model.py:3730 GUARD_OFF' --cmd 'python3 tests/features_surface.py'`, the dispatch to the new step:

- `PROOF custom_components/heatpump_optimizer/thermal_model.py:3730 GUARD_OFF: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`

Every ledger-kind site on a line this diff adds was driven against the zone-group checks alone, and the few those leave to the older suites against whole scripts; Unpinned sites names the script that fails on each. Four sites no input can tell apart are triaged in `tests/mutation_ledger/survivor_triage/zone_physics.py/`.

The pins of the moved functions moved with them, with the text of their lines unchanged but for indentation and the dropped leading underscore. Pins of lines this diff rewrote are retired.

Carried survivor, `presets.py:BuildingPreset.validate GUARD_OFF ff65b899`: `tests/features_surface.py` exits 1 under it and passes on the head. It is pinned there and its row leaves `tests/mutation_survivors.json`.

## Null control

- `python3 tests/env_drift.py --all <merge base>`: no unclaimed drift and no stale fixture, 57 scenarios. No golden or claim file is edited.
- One explicit step of the same 32-room house ends more than 1000 K outside the range of its stores. A 50 Wh/K room heated by water at 45 °C ends above 60 °C when its draw is taken in one sub-step.
- Two floors run as two groups end within 0.05 K of the two-floor step over a day, and a tenth of the step brings them to under 0.15 of that gap.
- An install without groups has none in its parameters, its state or its trajectories.

## Figures

- At the head: `tests/features_surface.py`, which holds the 53 new checks, `tests/features_model.py`, `tests/guard_pins.py`, `tests/typing_ruler.py`, `tests/structure.py`, `tests/deployment_shape.py`, `tests/arch_score_head.py` pass; `python3 tests/env_drift.py --all origin/main`: no unclaimed drift, no stale fixture, 57 scenarios.
- At `d793c3dd69bbf5f176e6dff0ad8c7ae99887c282`: `tests/entities.py`, `tests/features.py`, `tests/features_plan.py`, `tests/features_inputs.py`, `tests/features_cycle.py`, `tests/doc_claims.py`, `tests/class_ratchet.py`, `tests/validate.py`, `tests/edge.py`, `tests/backtest.py`, `tests/harness_headers.py` and `tests/stress.py` pass. After it one unused default and two comment lines went.
- The other scripts `python3 tests/closure.py select` names pass at `eef71b8894351fb1fe8b0b5ba5757bdf4e7209ff`. After it `custom_components/` moved in `diagnosis.py`'s last read, in how the two-floor step is handed the tank's capacity and the layout, and with main's #4843.
- `tests/stress.py`'s production-call channel refused an earlier head of this branch: 1.076 and 1.060 of main's calls on the valved two-floor families, over its 1.05. Part 2 alone adds one call per lone step and two per batch step; the moved body added more. The step now takes the capacity and the layout once. Calls per trajectory of 96 steps, main then head, alone and as a batch: plain valve 5117 to 5022 and 2345 to 2445, direct slab 5003 to 4908 and 2249 to 2349, two tanks 5751 to 5656 and 2633 to 2733.
- `python3 tests/structure.py`: passes; `class_excess_loc`, `module_excess_loc` and `methods_over_150` fall and are recorded. No raise.
- `python3 tools/audit/archscore/score.py --diff origin/main HEAD`: `Architecture score: dS +1.9855 IMPROVES`
- Mutants of the lines this diff adds: `tests/mutation_table.py`'s `candidates`, each driven against the zone-group section of `tests/features_surface.py`; the dispositions are under Unpinned sites.
- Scalar and batch twin on two joined tanks under the pump's outlet limit, the two-floor step: 60 random plants of 48 steps, each of which refuses heat; their buffer, room and refusal are bit for bit alike. The same check with the coupling flux left in the pump's heat refuses 6.0 kW where 4.5 are owed.
- Memory of one gradient batch, 97 schedules of 96 steps, `tracemalloc` peak behind a valve: 2.3 MB for 4 groups, 12.6 MB for 32 (budget 32 MB, `D9-criteria.md` B5).
- Time of the same batch and of one schedule alone, one BLAS thread, Intel Xeon at 2.10 GHz, best of five; a Raspberry Pi is taken as five times slower, not measured:

Each cell is the batch, then the schedule alone.

| groups | no valve, ms | valve, 500 L, ms | valve, 35 L, ms |
|---|---|---|---|
| one zone, older step | 1.7 / 0.6 | 3.6 / 1.4 | 25.2 / 9.5 |
| two floors, older step | 3.0 / 1.1 | 5.9 / 2.4 | 39.5 / 14.4 |
| 1 | 4.4 / 3.8 | 8.0 / 6.7 | 55.9 / 48.9 |
| 2 | 6.0 / 3.8 | 10.3 / 6.9 | 72.7 / 51.0 |
| 4 | 6.6 / 3.9 | 11.4 / 7.1 | 78.2 / 51.9 |
| 8 | 8.0 / 4.3 | 13.9 / 8.1 | 90.0 / 60.4 |
| 16 | 11.5 / 4.6 | 19.4 / 9.0 | 110.5 / 60.8 |
| 32 | 21.7 / 6.1 | 33.2 / 12.1 | 171.1 / 71.3 |

Behind a valve a 35 L tank needs eight sub-steps or more in every model, the older ones too.
- Rule for the two-zone seams: `git grep -n 'two_zone_enabled\|slab_fed_direct' -- custom_components/heatpump_optimizer/{thermal_model,valve_store,topology,process_plant,presets,slab_seed,diagnosis}.py`. Each read is behind an `nzone_active` or `zone_groups` branch, or is one of: the layout cache key; `zone_heat_losses`, which takes the house's configured loss from the floors where they are set; `direct_limits`, whose third figure the zone step does not use; `describe_setup`'s `two_zone` flag and floor slots, R12-NZONE-CARD-DOCS'; the sensor advisor's rows, R12-NZONE-CYCLE-SURFACE's; `preset_from_config`, R12-NZONE-CONFIG-FLOW's.

## Setup matrix

Checked by the zone-group section of `tests/features_surface.py`. The 384 setups are 8 group counts, 6 plants, with and without a second source, a room's own source and a combi store's draw; in each, a schedule stepped alone, run whole and run as a batch row agree bit for bit.

| setup | behaviour with zone groups | without them |
|---|---|---|
| no valve | the pump's heat splits by emitter share; what a circuit cannot pass at the hottest flow is refused, circuit by circuit | goldens unchanged |
| valve, one tank | each circuit draws at the curve, bounded by what the tank holds | goldens unchanged |
| a circuit around the valve | it draws at the tank's own temperature, whichever emitter it has | goldens unchanged |
| wood tank, separate or joined | several groups draw by `wood_share`; joined tanks carry the coupling flux; one group, or a lost probe, folds the wood heat into the one tank | goldens unchanged |
| second source in series | tops every circuit up; none on two tanks or around the valve | goldens unchanged |
| combi store | its net draw is held to what the store has | goldens unchanged |
| a room's own heat source | one column per group is that group's; any other count is summed and shared by area | goldens unchanged |
| metered pump or house circuit | the metered heat is what the groups get | goldens unchanged |

## Unpinned sites

- `custom_components/heatpump_optimizer/diagnosis.py:71 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/entry_config.py:102 GUARD_OFF`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/entry_config.py:117 RETURN_DEL`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/entry_config.py:123 GUARD_OFF`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/process_plant.py:138 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/process_plant.py:214 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/process_plant.py:221 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/process_plant.py:223 BOOLOP`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/process_plant.py:223 CMP_BOUND`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/process_plant.py:223 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/process_plant.py:357 BOOLOP`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/process_plant.py:357 CMP_BOUND`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/process_plant.py:357 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/slab_seed.py:128 BOOLOP`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/slab_seed.py:128 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/slab_seed.py:134 BOOLOP`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/thermal_model.py:270 CLAMP_DROP`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/thermal_model.py:271 CLAMP_DROP`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/thermal_model.py:273 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/thermal_model.py:410 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/thermal_model.py:421 BOOLOP`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/thermal_model.py:421 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/thermal_model.py:634 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/thermal_model.py:639 CMP_BOUND`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/thermal_model.py:639 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/thermal_model.py:658 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/thermal_model.py:675 RETURN_DEL`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/thermal_model.py:687 CLAMP_DROP`: a line of R12 plant shape part 2, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/thermal_model.py:687 RETURN_DEL`: a line of R12 plant shape part 2, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/thermal_model.py:2131 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/thermal_model.py:2151 GUARD_OFF`: moved with its function and unpinned where it stood; `mutation-autofix` drives it.
- `custom_components/heatpump_optimizer/thermal_model.py:2154 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/thermal_model.py:2307 RETURN_DEL`: a line of R12 plant shape part 2, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/thermal_model.py:2316 GUARD_OFF`: a line of R12 plant shape part 2, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/thermal_model.py:2318 CLAMP_DROP*3`: a line of R12 plant shape part 2, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/thermal_model.py:2318 RETURN_DEL`: a line of R12 plant shape part 2, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/thermal_model.py:3243 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/thermal_model.py:3435 GUARD_OFF`: a line of R12 plant shape part 2, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/thermal_model.py:3656 CLAMP_DROP`: pinned by `mutation-autofix`; `tests/features_model.py` fails on it.
- `custom_components/heatpump_optimizer/thermal_model.py:3730 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/thermal_model.py:3954 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/thermal_model.py:3958 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/thermal_model.py:4096 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/thermal_model.py:4101 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/topology.py:920 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/topology.py:933 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/topology.py:936 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/topology.py:938 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/topology.py:943 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/topology.py:1041 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/valve_store.py:98 CMP_BOUND`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/valve_store.py:98 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/valve_store.py:199 CLAMP_DROP`: a line of R12 plant shape part 2, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/valve_store.py:200 CLAMP_DROP`: a line of R12 plant shape part 2, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/valve_store.py:201 GUARD_OFF`: a line of R12 plant shape part 2, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/valve_store.py:203 CLAMP_DROP*2`: a line of R12 plant shape part 2, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/valve_store.py:204 CLAMP_DROP*2`: a line of R12 plant shape part 2, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/valve_store.py:204 RETURN_DEL`: a line of R12 plant shape part 2, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/valve_store.py:363 RETURN_DEL`: a line of R12 plant shape part 2, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/valve_store.py:376 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/valve_store.py:426 CLAMP_DROP`: a line of R12 plant shape part 2, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/valve_store.py:439 RETURN_DEL`: a line of R12 plant shape part 2, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/valve_store.py:459 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/valve_store.py:463 CLAMP_DROP*2`: a line of R12 plant shape part 2, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/valve_store.py:625 BOOLOP`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/valve_store.py:630 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/valve_store.py:632 BOOLOP`: pinned by `mutation-autofix`; `tests/features_model.py` fails on it.
- `custom_components/heatpump_optimizer/valve_store.py:632 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_model.py` fails on it.
- `custom_components/heatpump_optimizer/valve_store.py:813 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_model.py` fails on it.
- `custom_components/heatpump_optimizer/valve_store.py:980 GUARD_OFF`: moved with its function and unpinned where it stood; `mutation-autofix` drives it.
- `custom_components/heatpump_optimizer/valve_store.py:1054 CMP_BOUND*2`: moved with its function and unpinned where it stood; `mutation-autofix` drives it.
- `custom_components/heatpump_optimizer/valve_store.py:1058 GUARD_OFF`: moved with its function and unpinned where it stood; `mutation-autofix` drives it.
- `custom_components/heatpump_optimizer/valve_store.py:1065 CMP_BOUND*2`: moved with its function and unpinned where it stood; `mutation-autofix` drives it.
- `custom_components/heatpump_optimizer/valve_store.py:1069 CMP_BOUND`: moved with its function and unpinned where it stood; `mutation-autofix` drives it.
- `custom_components/heatpump_optimizer/valve_store.py:1069 GUARD_OFF`: moved with its function and unpinned where it stood; `mutation-autofix` drives it.
- `custom_components/heatpump_optimizer/valve_store.py:1126 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/valve_store.py:1153 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/valve_store.py:1215 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/valve_store.py:1234 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/valve_store.py:1256 CLAMP_DROP`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/valve_store.py:1263 CMP_BOUND*2`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/valve_store.py:1263 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/valve_store.py:1265 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/valve_store.py:1293 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/valve_store.py:1295 CLAMP_DROP`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/valve_store.py:1301 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/valve_store.py:1302 CLAMP_DROP`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/valve_store.py:1303 CLAMP_DROP`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/valve_store.py:1304 CLAMP_DROP`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/valve_store.py:1309 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:31 CONST`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/zone_groups.py:45 BOOLOP`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/zone_groups.py:45 RETURN_DEL`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/zone_groups.py:50 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:55 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:100 GUARD_OFF`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/zone_groups.py:102 RETURN_DEL`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/zone_groups.py:106 GUARD_OFF`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/zone_groups.py:108 RETURN_DEL`: moved with its function and unpinned where it stood; `mutation-autofix` drives it.
- `custom_components/heatpump_optimizer/zone_groups.py:112 GUARD_OFF`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/zone_groups.py:114 RETURN_DEL`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/zone_groups.py:118 GUARD_OFF`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/zone_groups.py:120 RETURN_DEL`: moved with its function and unpinned where it stood; `mutation-autofix` drives it.
- `custom_components/heatpump_optimizer/zone_groups.py:124 GUARD_OFF`: moved with its function and unpinned where it stood; `mutation-autofix` drives it.
- `custom_components/heatpump_optimizer/zone_groups.py:129 GUARD_OFF`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/zone_groups.py:131 GUARD_OFF`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/zone_groups.py:133 CMP_BOUND*2`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/zone_groups.py:133 GUARD_OFF`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/zone_groups.py:135 RETURN_DEL`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/zone_groups.py:139 GUARD_OFF`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/zone_groups.py:143 GUARD_OFF`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/zone_groups.py:146 RETURN_DEL`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/zone_groups.py:154 BOOLOP`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/zone_groups.py:154 CMP_BOUND`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/zone_groups.py:154 GUARD_OFF`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/zone_groups.py:157 BOOLOP`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/zone_groups.py:157 CMP_BOUND`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/zone_groups.py:157 GUARD_OFF`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/zone_groups.py:159 RETURN_DEL`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/zone_groups.py:164 GUARD_OFF`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/zone_groups.py:166 GUARD_OFF`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/zone_groups.py:169 GUARD_OFF`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/zone_groups.py:171 GUARD_OFF`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/zone_groups.py:173 GUARD_OFF`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/zone_groups.py:174 GUARD_OFF`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/zone_groups.py:177 GUARD_OFF`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/zone_groups.py:179 GUARD_OFF`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/zone_groups.py:181 GUARD_OFF`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/zone_groups.py:183 RETURN_DEL`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/zone_groups.py:192 CMP_BOUND`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/zone_groups.py:192 GUARD_OFF`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/zone_groups.py:196 GUARD_OFF`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/zone_groups.py:202 GUARD_OFF`: moved with its function and unpinned where it stood; `mutation-autofix` drives it.
- `custom_components/heatpump_optimizer/zone_groups.py:204 GUARD_OFF`: moved with its function and unpinned where it stood; `mutation-autofix` drives it.
- `custom_components/heatpump_optimizer/zone_groups.py:206 RETURN_DEL`: moved with its function and unpinned where it stood; `mutation-autofix` drives it.
- `custom_components/heatpump_optimizer/zone_groups.py:211 RETURN_DEL`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/zone_groups.py:219 BOOLOP`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/zone_groups.py:219 GUARD_OFF`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/zone_groups.py:221 GUARD_OFF`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/zone_groups.py:223 RETURN_DEL`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/zone_groups.py:238 GUARD_OFF`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/zone_groups.py:241 GUARD_OFF`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/zone_groups.py:243 GUARD_OFF`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/zone_groups.py:245 CMP_BOUND`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/zone_groups.py:245 GUARD_OFF`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/zone_groups.py:252 RETURN_DEL`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/zone_groups.py:257 GUARD_OFF`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/zone_groups.py:260 GUARD_OFF`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/zone_groups.py:262 CMP_BOUND`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/zone_groups.py:262 GUARD_OFF`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/zone_groups.py:271 CMP_BOUND*2`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/zone_groups.py:271 GUARD_OFF`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/zone_groups.py:282 CMP_BOUND*2`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/zone_groups.py:282 GUARD_OFF`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/zone_groups.py:286 GUARD_OFF`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/zone_groups.py:295 GUARD_OFF`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/zone_groups.py:298 RETURN_DEL`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/zone_groups.py:311 BOOLOP`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/zone_groups.py:311 GUARD_OFF`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/zone_groups.py:313 GUARD_OFF`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/zone_groups.py:315 GUARD_OFF`: a line of R12-NZONE-SCHEMA, disposed of in that handoff's body.
- `custom_components/heatpump_optimizer/zone_groups.py:317 RETURN_DEL`: moved with its function and unpinned where it stood; `mutation-autofix` drives it.
- `custom_components/heatpump_optimizer/zone_groups.py:327 GUARD_OFF`: moved with its function and unpinned where it stood; `mutation-autofix` drives it.
- `custom_components/heatpump_optimizer/zone_groups.py:347 RETURN_DEL`: moved with its function and unpinned where it stood; `mutation-autofix` drives it.
- `custom_components/heatpump_optimizer/zone_groups.py:374 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:378 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:388 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:415 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:432 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:461 CLAMP_DROP`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:462 CMP_BOUND`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/zone_physics.py:105 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/zone_physics.py:116 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/zone_physics.py:120 GUARD_OFF`: moved with its function and unpinned where it stood; `mutation-autofix` drives it.
- `custom_components/heatpump_optimizer/zone_physics.py:122 CLAMP_DROP`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/zone_physics.py:123 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/zone_physics.py:127 CLAMP_DROP`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/zone_physics.py:128 CLAMP_DROP`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/zone_physics.py:128 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/zone_physics.py:168 CLAMP_DROP`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/zone_physics.py:206 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/zone_physics.py:210 CLAMP_DROP*2`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/zone_physics.py:211 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/zone_physics.py:217 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/zone_physics.py:236 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/zone_physics.py:242 CLAMP_DROP*2`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/zone_physics.py:263 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/zone_physics.py:266 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/zone_physics.py:268 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/zone_physics.py:363 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.

## Red checks

- `tests / mutation`: red by construction on the sites under `## Unpinned sites`; `mutation-autofix` pins the killed ones after the push.

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
