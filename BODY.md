R12-NZONE-PHYSICS. The zone groups R12-NZONE-SCHEMA stores now run in the heat model: any number of zones, 1 to 32, on one implicit step. Built on `design/r12-nzone-physics-r2` at `b41ce49608a797377389793b51e61d57ec20d171` as amended by `design/r12-nzone-physics-reconcile` at `78359e6f99eb15b8c45f1fbd36a3d6d74a04d687`.

stacked on `4623d0edbece451292d3d31bd79af3880a78a15b` (`handoff/r12-batch-b`), which holds main `b3809bfe1ab79c8c7047722d811c40d2c723494a`, R12-NZONE-SCHEMA (#4910), R12 plant shape part 2 (#4908) and the rest of batches A and B. The diff that is this group's own is `git diff 4623d0edbece451292d3d31bd79af3880a78a15b HEAD`.

No form writes zone groups yet, so no install runs the new step until R12-NZONE-CONFIG-FLOW. An install without them runs the arithmetic it ran before.

- `zone_physics.py` (new, pure): `build_step_operators` factors the coupled air and slab balance once per horizon step, `step_air_slab` takes the step, and `simulate_nzone` walks a batch. The pump's heat is handed in as kW, never as power, so the split over groups stays apart from the compressor's law.
- The step is backward Euler with each slab eliminated from its own balance. Its matrix has a non-negative inverse at any mass and step length, so the air and the slabs never need sub-steps. Only the draw through a valve is explicit, and `nzone_substeps` divides the step for that alone.
- `valve_store.py`: K-circuit draw, curve, top equilibrium and second-source split. `zone_bypasses_valve` answers for the house whether any circuit goes around the valve; the draw and the diagram read each group's own flag. An unvalved plant's `direct_excess_kw` is taken per circuit.
- The two-floor store laws moved from `thermal_model.py` to `valve_store.py`, and the body of `_simulate_step_two_zone` to `zone_physics.step_legacy_two_zone`, so both steps use one copy.
- `flow_meter.house_meter_refusal` asks `zone_bypasses_valve`, as `metered_step` and `source_lifts` do: a house meter is refused where any group's circuit goes around the valve, since the model would then not use it (design item dr2-1).
- `topology.py` and `process_plant.py` draw one place per group; `slab_seed.py` and `diagnosis.py` read the groups; `ThermalParameters.several_zones` decides which layouts the plant can have.

## Departures from the design note and the brief

- `presets.derive_zone_groups` is not built here. It is left to its caller's group, R12-NZONE-CONFIG-FLOW, which builds it with the zone-group editor. Nothing calls it before that, and an uncalled function turns `tests/structure.py` red on `dead_top_level_symbols`.
- The air product is `np.einsum`, not a BLAS product. `h @ S` gives a schedule alone another float than the same schedule as a batch row (K = 2 and up); `einsum` gives the same one for K = 1 to 32. The trajectory contract is bit for bit.
- "Exact balance under 1e-12 kWh" holds for 32 rooms of 0.01 kWh/K joined in a row at 5 kW/K. With every room joined to every other the worst of 64 random steps is 1.1e-11 kWh, and the check holds that case to 1e-10.
- The joined tanks' `g` in the sub-step count takes the pump's nominal heat, so the count is one figure per plant and a schedule alone is divided as its batch is. `coupling_flux_kw` still stops each sub-step at the tanks' equilibrium.
- `zone_groups.py` gains the groups as arrays and the state helpers; `StepOperators` has no field its step does not read.
- The checks are in `tests/features_surface.py`, not `tests/features_model.py`: `features_freeze.py` places a span by its modules, and it lists neither zone module.
- A group list with a circuit around the valve beside a wood tank is kept, and the plant then runs one tank with the wood heat folded in. `validate_zone_groups_payload` refuses the pair at a save.

## What the next groups meet

- R12-NZONE-SOLVER: `simulate_trajectory_batch` returns `zone_air` and `zone_slab`, `[B, K, n + 1]`, beside the house's tracks; `ThermalParameters.several_zones` is the condition its `buffer_modelled` callers need. `dhw`'s joint walk steps one step at a time, so it factors the operators at every step.
- R12-NZONE-CYCLE-SURFACE: a state without `zone_temperatures`, or with another number of them, opens every group at the house's room and slab. A `room_heat_kw` with one column per group is taken as is; one with any other number of columns is summed and shared by area.
- R12-NZONE-CONFIG-FLOW: `flow_meter.house_probe_suggestions` still asks `two_zone_enabled` alone, so behind a valve it offers the floor-return probe as the house return on a house with several groups. It only pre-fills a form; `several_zones` is the condition it needs.
- R12-NZONE-CARD-DOCS: the edges and the plant of a house with groups name `zone_<group id>` and no `upper_zone`. Its sensor slots still name the two floors' places.

## Alternatives

- Explicit Euler with more sub-steps: one step of the 32-room house ends more than 1000 K outside the range of its stores, so it would need close to 4000 sub-steps (155 kW/K x 0.25 h over 0.01 kWh/K).
- A factor per sub-step with the valve's conductance inside the matrix: the matrix would then differ per row and per step, and could not be shared by a batch.
- Keeping the two-floor laws in `thermal_model.py`: `zone_physics` would import it and close a cycle, or hold a second copy of the wood-tank bound.

## Head

`8a9f83efdd1415897ed42241f66e2bb544e3edbd`: the reviewed `11c74a8bf61cefcfff7315161719e217d0878372`, then, in order:

- R12 plant shape part 2 at `1a9285d3d9af805f185e58afab0afbb2e6dfa2af`. One conflict, a blank line in `tests/features_model.py`.
- Design item dr2-1, `0681457db1464ba08ec87dd99ffe37a1b6ecab4e`: the house meter's refusal, its check, and the two pins of the line it rewrites retired.
- The stack at `740a5e5f5e578543ec35194c3b8c7b0c1f1e7742`. No conflict.
- Batch A at `324ee832aae81a54ce0133ea46cbb16ec9301b94`. `entry_config.py`, `_WIRING`: the room and PV rows go, as batch A has it, and the zone groups' row stays. `store.py`, `DOMAINS`: the learners' sensor fields are batch A's, and the zone groups' learned splits stay beside them. `tests/features.py`, `_FR_LISTED`: batch A's keys and `zone_groups`. `tests/features_inputs.py` and `tests/features_surface.py`: both sides' sections.
- Batch B at `f563ce82d077ddf867d221d1406d098d21ba4d0b`, then its later tips `f452357c7f3f660bd2367f16ba45f03e7cc067bb` and `4623d0edbece451292d3d31bd79af3880a78a15b`. It holds the schema merged with batch A, so `entry_config.py`, `store.py` and `tests/features_inputs.py` are batch B's own files again, byte for byte. `tests/features_surface.py`: both sides' sections. `tests/seam_map.json` is batch B's file.
- Comments in `zone_physics.py`, `zone_groups.py`, `valve_store.py`, `thermal_model.py`, `topology.py` and `process_plant.py` cut or folded into docstrings. No statement changed.
- `tests/structure_budgets.json`: `class_excess_loc` and `module_excess_loc` recorded lower.
- `tests/closures.json`: three scripts read `silent_mode.py` since batch B imports it at module level.

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --probe --diff f452357c7f3f...HEAD --mutant 'custom_components/heatpump_optimizer/thermal_model.py:3697 GUARD_OFF' --cmd 'python3 tests/features_surface.py'`, the dispatch to the new step, at `436d31f525059471cb702b2bbf53575efe659224`:

- `PROOF custom_components/heatpump_optimizer/thermal_model.py:3697 GUARD_OFF: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`

`python3 tools/audit/seat/mutant_run.py --probe --diff f452357c7f3f...HEAD --mutant 'custom_components/heatpump_optimizer/flow_meter.py:254 LINE_REVERT' --cmd 'python3 tests/features_surface.py'`, the house meter's refusal, at `436d31f525059471cb702b2bbf53575efe659224`:

- `PROOF custom_components/heatpump_optimizer/flow_meter.py:254 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`

Every ledger-kind site on a line this diff adds was driven against the zone-group checks alone, and the few those leave to the older suites against whole scripts; Unpinned sites names the script that fails on each. Four sites no input can tell apart are triaged in `tests/mutation_ledger/survivor_triage/zone_physics.py/`.

The pins of the moved functions moved with them, with the text of their lines unchanged but for indentation and the dropped leading underscore. Pins of lines this diff rewrote are retired.

Carried survivor, `presets.py:BuildingPreset.validate GUARD_OFF ff65b899`: `tests/features_surface.py` exits 1 under it and passes on the head. It is pinned there and its row leaves `tests/mutation_survivors.json`.

## Null control

- `python3 tests/env_drift.py --all <merge base>`: no unclaimed drift and no stale fixture, 57 scenarios. No golden or claim file is edited.
- One explicit step of the same 32-room house ends more than 1000 K outside the range of its stores. A 50 Wh/K room heated by water at 45 °C ends above 60 °C when its draw is taken in one sub-step.
- Two floors run as two groups end within 0.05 K of the two-floor step over a day, and a tenth of the step brings them to under 0.15 of that gap.
- An install without groups has none in its parameters, its state or its trajectories.

## Figures

- At `436d31f525059471cb702b2bbf53575efe659224`, after which this group changed three closure rows and one comment and merged batch B's last tip, which touches `tools/`, governance records and `tests/closure.py`, each exits 0: `tests/features_surface.py`, `tests/features_model.py`, `tests/features_inputs.py`, `tests/features_dhw.py`, `tests/features_actuation.py`, `tests/features_cycle.py`, `tests/config_flow_steps.py`, `tests/doc_claims.py`, `tests/class_ratchet.py`, `tests/guard_pins.py`, `tests/typing_ruler.py`, `tests/deployment_shape.py`, `tests/arch_score_head.py`, `tests/validate.py`, `tests/edge.py`, `tests/md_tables.mjs`, `tests/closure.py no-copies` and `tests/env_drift.py --claims-only`. `tests/env_drift.py --all b3809bfe1ab7` with `GOLDEN_MODE=drift`: no unclaimed drift.
- Not run on the merged tree, and left to CI: the rest of the scoped gate, `tests/stress.py`, `tests/features.py`, `tests/features_plan.py`, `tests/arch_score.py` and `tests/optimality.py` among them. The last three pass at `5ece8ebb778921cf9f80e889f8f667867951efe9`, as does `tests/features.py`; the whole scoped gate but `tests/stress.py` passes at `0681457db1464ba08ec87dd99ffe37a1b6ecab4e`.
- `python3 tests/entities.py` at the same commit: 2 of 3331 fail, both under `## Red checks`.
- At the head: `python3 tests/structure.py` passes, and no budget is raised; `tests/features_surface.py`, `tests/guard_pins.py`, `tests/class_ratchet.py`, `tests/closure.py selftest` and `tests/closure.py no-copies` exit 0.
- `python3 tools/audit/check_scopes.py --repo . --ref HEAD`: D5 `s4` 4055 and `s7` 4472 of 4500.
- The new check on the house meter, `python3 tests/features_surface.py`: 1 of 924 fails before the one-line fix, none after it.
- At `11c74a8bf61cefcfff7315161719e217d0878372`: `tests/features_surface.py`, which holds 53 of this group's checks, `tests/features_model.py`, `tests/guard_pins.py`, `tests/typing_ruler.py`, `tests/structure.py`, `tests/deployment_shape.py`, `tests/arch_score_head.py` pass; `python3 tests/env_drift.py --all origin/main`: no unclaimed drift, no stale fixture, 57 scenarios.
- At `d793c3dd69bbf5f176e6dff0ad8c7ae99887c282`: `tests/entities.py`, `tests/features.py`, `tests/features_plan.py`, `tests/features_inputs.py`, `tests/features_cycle.py`, `tests/doc_claims.py`, `tests/class_ratchet.py`, `tests/validate.py`, `tests/edge.py`, `tests/backtest.py`, `tests/harness_headers.py` and `tests/stress.py` pass. After it one unused default and two comment lines went.
- The other scripts `python3 tests/closure.py select` names pass at `eef71b8894351fb1fe8b0b5ba5757bdf4e7209ff`. After it `custom_components/` moved in `diagnosis.py`'s last read, in how the two-floor step is handed the tank's capacity and the layout, and with main's #4843.
- `tests/stress.py`'s production-call channel refused an earlier head of this branch: 1.076 and 1.060 of main's calls on the valved two-floor families, over its 1.05. Part 2 alone adds one call per lone step and two per batch step; the moved body added more. The step now takes the capacity and the layout once. Calls per trajectory of 96 steps, main then head, alone and as a batch: plain valve 5117 to 5022 and 2345 to 2445, direct slab 5003 to 4908 and 2249 to 2349, two tanks 5751 to 5656 and 2633 to 2733.
- `class_excess_loc`, `module_excess_loc` and `methods_over_150` fall with this group and are recorded.
- `python3 tools/audit/archscore/score.py --diff f452357c7f3f HEAD`, this group alone, at `436d31f525059471cb702b2bbf53575efe659224`: `Architecture score: dS +2.3483 IMPROVES`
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
- Rule for the two-zone seams: `git grep -n 'two_zone_enabled\|slab_fed_direct' -- custom_components/heatpump_optimizer/{thermal_model,valve_store,topology,process_plant,presets,slab_seed,diagnosis,flow_meter}.py`. Each read is behind an `nzone_active` or `zone_groups` branch, or is one of: the layout cache key; `zone_heat_losses`, which takes the house's configured loss from the floors where they are set; `direct_limits`, whose third figure the zone step does not use; `describe_setup`'s `two_zone` flag and floor slots, R12-NZONE-CARD-DOCS'; the sensor advisor's rows, R12-NZONE-CYCLE-SURFACE's; `preset_from_config` and `house_probe_suggestions`, R12-NZONE-CONFIG-FLOW's.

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
| metered pump or house circuit | the metered heat is what the groups get; a house meter is refused where a group's circuit goes around the valve | goldens unchanged |

## Unpinned sites

- `custom_components/heatpump_optimizer/assistant.py:357 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/assistant.py:472 BOOLOP`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/assistant.py:472 CMP_BOUND`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/assistant.py:472 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/assistant.py:474 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/assistant.py:597 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/assistant.py:641 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/assistant_flow.py:232 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/config_flow.py:446 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/config_flow.py:451 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/config_flow.py:454 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/config_flow.py:459 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/config_flow.py:468 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/config_flow.py:470 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/config_flow.py:906 BOOLOP`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/config_flow.py:906 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/config_flow.py:908 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/config_flow.py:2306 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/config_flow.py:2312 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/config_flow.py:2442 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/config_flow.py:2778 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/config_flow.py:2783 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/config_flow.py:3360 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/config_flow.py:3640 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/config_flow.py:3658 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/config_flow.py:3661 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/config_flow.py:3690 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/config_flow.py:3697 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/config_flow.py:3907 BOOLOP`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/config_flow.py:3907 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/config_flow.py:3909 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/config_flow.py:3962 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/coordinator.py:533 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/coordinator.py:991 CMP_BOUND`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/coordinator.py:991 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/coordinator.py:996 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/coordinator.py:1238 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/coordinator.py:1644 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/coordinator.py:1650 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/coordinator.py:2927 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/coordinator.py:5072 BOOLOP`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/coordinator.py:5072 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/coordinator.py:5087 CLAMP_DROP`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/coordinator.py:5087 CMP_BOUND`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/coordinator.py:5087 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/coordinator.py:5090 CLAMP_DROP`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/coordinator.py:6666 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/coordinator.py:8872 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/coordinator.py:8878 BOOLOP`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/coordinator.py:8878 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/coordinator.py:8976 CMP_BOUND`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/coordinator.py:9106 CMP_BOUND`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/coordinator.py:9219 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/coordinator.py:9221 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/coordinator.py:9388 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/coordinator.py:10323 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/coordinator.py:10382 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/curve_learning.py:90 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/curve_learning.py:91 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/curve_learning.py:94 CLAMP_DROP`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/curve_learning.py:95 BOOLOP`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/curve_learning.py:95 CMP_BOUND*2`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/curve_learning.py:96 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/curve_learning.py:98 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/curve_learning.py:103 CMP_BOUND*2`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/curve_learning.py:103 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/curve_learning.py:211 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/dhw_learning.py:388 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/dhw_learning.py:390 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/dhw_learning.py:502 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/dhw_learning.py:523 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/dhw_learning.py:546 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/dhw_learning.py:585 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/diagnosis.py:71 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/duty_switch.py:669 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/duty_switch.py:685 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/entry_config.py:102 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/entry_config.py:117 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/entry_config.py:123 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/fabric_learning.py:424 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/fabric_learning.py:433 BOOLOP`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/fabric_learning.py:433 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/fabric_learning.py:438 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/fabric_learning.py:453 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/fabric_learning.py:455 BOOLOP`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/fabric_learning.py:455 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/fabric_learning.py:460 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/flow_lift.py:154 CMP_BOUND*2`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/flow_lift.py:156 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/flow_meter.py:254 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/freq_control.py:82 BOOLOP`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/freq_control.py:82 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/freq_control.py:95 BOOLOP`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/freq_control.py:95 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/freq_control.py:100 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/freq_control.py:109 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/freq_control.py:111 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/freq_control.py:113 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/freq_control.py:115 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/freq_control.py:123 BOOLOP`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/freq_control.py:123 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/freq_control.py:125 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/grid_fee.py:110 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/inputs.py:944 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/inputs.py:960 BOOLOP`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/inputs.py:961 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/inputs.py:964 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/issues.py:48 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/issues.py:96 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/issues.py:100 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/issues.py:102 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/issues.py:107 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/issues.py:108 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/issues.py:141 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/number_restore.py:76 BOOLOP`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/number_restore.py:76 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/price_model.py:1000 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/process_plant.py:139 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/process_plant.py:220 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/process_plant.py:222 BOOLOP`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/process_plant.py:222 CMP_BOUND`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/process_plant.py:222 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/process_plant.py:356 BOOLOP`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/process_plant.py:356 CMP_BOUND`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/process_plant.py:356 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/pump_arbiter.py:374 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/pump_arbiter.py:1892 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/pump_signals.py:214 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/pump_signals.py:216 BOOLOP`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/pump_signals.py:216 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/pump_signals.py:218 CLAMP_DROP`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/pump_signals.py:219 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/quick_setup.py:188 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/quick_setup.py:192 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/quick_setup.py:194 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/quick_setup.py:197 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/quiet_windows.py:761 BOOLOP`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/quiet_windows.py:761 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/quiet_windows.py:776 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/quiet_windows.py:784 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/room_record.py:67 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/room_record.py:139 BOOLOP`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/room_record.py:139 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/room_record.py:146 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/room_source.py:718 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/scenario_offer.py:168 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/scenario_offer.py:199 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/scenario_offer.py:269 BOOLOP`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/scenario_offer.py:270 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/scenario_offer.py:371 BOOLOP`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/scenario_offer.py:643 BOOLOP`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/scenario_offer.py:643 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/services.py:485 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/services.py:501 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/services.py:983 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/services.py:984 BOOLOP`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/services.py:1046 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/services.py:1060 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/services.py:1069 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/services.py:1399 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/services.py:1485 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/setpoint_check.py:229 CMP_BOUND`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/settings_index.py:154 BOOLOP`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/settings_index.py:154 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/settings_index.py:156 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/settings_index.py:160 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/settings_index.py:174 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/settings_index.py:181 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/settings_index.py:206 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/settings_index.py:208 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/settings_index.py:210 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/slab_seed.py:128 BOOLOP`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/slab_seed.py:128 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/slab_seed.py:134 BOOLOP`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/solve_gate.py:122 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/solve_gate.py:242 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/solve_gate.py:248 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/solve_gate.py:251 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/store.py:217 CMP_BOUND`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/store.py:223 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/store.py:232 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/store.py:974 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/store.py:976 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/store.py:979 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/store.py:982 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/store.py:1254 BOOLOP`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/store.py:1326 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/store.py:1329 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/store.py:1380 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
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
- `custom_components/heatpump_optimizer/thermal_model.py:675 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/thermal_model.py:2098 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/thermal_model.py:2118 GUARD_OFF`: moved with its function and unpinned where it stood; `mutation-autofix` drives it.
- `custom_components/heatpump_optimizer/thermal_model.py:2121 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/thermal_model.py:3210 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/thermal_model.py:3623 CLAMP_DROP`: pinned by `mutation-autofix`; `tests/features_model.py` fails on it.
- `custom_components/heatpump_optimizer/thermal_model.py:3697 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/thermal_model.py:3921 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/thermal_model.py:3925 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/thermal_model.py:4063 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/thermal_model.py:4068 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/topology.py:906 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/topology.py:926 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/topology.py:939 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/topology.py:942 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/topology.py:944 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/topology.py:1046 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/valve_store.py:98 CMP_BOUND`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/valve_store.py:98 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/valve_store.py:376 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/valve_store.py:459 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/valve_store.py:625 BOOLOP`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/valve_store.py:630 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/valve_store.py:632 BOOLOP`: pinned by `mutation-autofix`; `tests/features_model.py` fails on it.
- `custom_components/heatpump_optimizer/valve_store.py:632 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_model.py` fails on it.
- `custom_components/heatpump_optimizer/valve_store.py:813 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_model.py` fails on it.
- `custom_components/heatpump_optimizer/valve_store.py:983 GUARD_OFF`: moved with its function and unpinned where it stood; `mutation-autofix` drives it.
- `custom_components/heatpump_optimizer/valve_store.py:1018 CMP_BOUND*2`: moved with its function and unpinned where it stood; `mutation-autofix` drives it.
- `custom_components/heatpump_optimizer/valve_store.py:1022 GUARD_OFF`: moved with its function and unpinned where it stood; `mutation-autofix` drives it.
- `custom_components/heatpump_optimizer/valve_store.py:1029 CMP_BOUND*2`: moved with its function and unpinned where it stood; `mutation-autofix` drives it.
- `custom_components/heatpump_optimizer/valve_store.py:1033 CMP_BOUND`: moved with its function and unpinned where it stood; `mutation-autofix` drives it.
- `custom_components/heatpump_optimizer/valve_store.py:1033 GUARD_OFF`: moved with its function and unpinned where it stood; `mutation-autofix` drives it.
- `custom_components/heatpump_optimizer/valve_store.py:1090 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/valve_store.py:1117 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/valve_store.py:1179 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/valve_store.py:1198 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/valve_store.py:1220 CLAMP_DROP`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/valve_store.py:1227 CMP_BOUND*2`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/valve_store.py:1227 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/valve_store.py:1229 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/valve_store.py:1257 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/valve_store.py:1259 CLAMP_DROP`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/valve_store.py:1265 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/valve_store.py:1266 CLAMP_DROP`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/valve_store.py:1267 CLAMP_DROP`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/valve_store.py:1268 CLAMP_DROP`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/valve_store.py:1273 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:31 CONST`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/zone_groups.py:45 BOOLOP`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/zone_groups.py:45 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/zone_groups.py:54 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:106 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/zone_groups.py:108 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/zone_groups.py:112 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/zone_groups.py:114 RETURN_DEL`: moved with its function and unpinned where it stood; `mutation-autofix` drives it.
- `custom_components/heatpump_optimizer/zone_groups.py:118 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/zone_groups.py:120 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/zone_groups.py:124 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/zone_groups.py:126 RETURN_DEL`: moved with its function and unpinned where it stood; `mutation-autofix` drives it.
- `custom_components/heatpump_optimizer/zone_groups.py:130 GUARD_OFF`: moved with its function and unpinned where it stood; `mutation-autofix` drives it.
- `custom_components/heatpump_optimizer/zone_groups.py:135 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/zone_groups.py:137 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/zone_groups.py:139 CMP_BOUND*2`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/zone_groups.py:139 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/zone_groups.py:141 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/zone_groups.py:145 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/zone_groups.py:149 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/zone_groups.py:152 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/zone_groups.py:159 BOOLOP`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/zone_groups.py:159 CMP_BOUND`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/zone_groups.py:159 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/zone_groups.py:162 BOOLOP`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/zone_groups.py:162 CMP_BOUND`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/zone_groups.py:162 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/zone_groups.py:164 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/zone_groups.py:169 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/zone_groups.py:171 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/zone_groups.py:174 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/zone_groups.py:176 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/zone_groups.py:178 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/zone_groups.py:179 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/zone_groups.py:182 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/zone_groups.py:184 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/zone_groups.py:186 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/zone_groups.py:188 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/zone_groups.py:196 CMP_BOUND`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/zone_groups.py:196 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/zone_groups.py:200 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/zone_groups.py:205 GUARD_OFF`: moved with its function and unpinned where it stood; `mutation-autofix` drives it.
- `custom_components/heatpump_optimizer/zone_groups.py:207 GUARD_OFF`: moved with its function and unpinned where it stood; `mutation-autofix` drives it.
- `custom_components/heatpump_optimizer/zone_groups.py:209 RETURN_DEL`: moved with its function and unpinned where it stood; `mutation-autofix` drives it.
- `custom_components/heatpump_optimizer/zone_groups.py:214 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/zone_groups.py:222 BOOLOP`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/zone_groups.py:222 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/zone_groups.py:224 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/zone_groups.py:226 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/zone_groups.py:241 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/zone_groups.py:244 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/zone_groups.py:246 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/zone_groups.py:248 CMP_BOUND`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/zone_groups.py:248 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/zone_groups.py:255 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/zone_groups.py:260 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/zone_groups.py:263 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/zone_groups.py:265 CMP_BOUND`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/zone_groups.py:265 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/zone_groups.py:273 CMP_BOUND*2`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/zone_groups.py:273 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/zone_groups.py:284 CMP_BOUND*2`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/zone_groups.py:284 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/zone_groups.py:288 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/zone_groups.py:297 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/zone_groups.py:300 RETURN_DEL`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/zone_groups.py:313 BOOLOP`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/zone_groups.py:313 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/zone_groups.py:315 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/zone_groups.py:317 GUARD_OFF`: a line of batch B, for the body of the pull request it came with.
- `custom_components/heatpump_optimizer/zone_groups.py:319 RETURN_DEL`: moved with its function and unpinned where it stood; `mutation-autofix` drives it.
- `custom_components/heatpump_optimizer/zone_groups.py:329 GUARD_OFF`: moved with its function and unpinned where it stood; `mutation-autofix` drives it.
- `custom_components/heatpump_optimizer/zone_groups.py:349 RETURN_DEL`: moved with its function and unpinned where it stood; `mutation-autofix` drives it.
- `custom_components/heatpump_optimizer/zone_groups.py:380 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:390 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:417 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:434 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:463 CLAMP_DROP`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/zone_groups.py:464 CMP_BOUND`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/zone_physics.py:112 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/zone_physics.py:123 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/zone_physics.py:127 GUARD_OFF`: moved with its function and unpinned where it stood; `mutation-autofix` drives it.
- `custom_components/heatpump_optimizer/zone_physics.py:129 CLAMP_DROP`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/zone_physics.py:130 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/zone_physics.py:134 CLAMP_DROP`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/zone_physics.py:135 CLAMP_DROP`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/zone_physics.py:135 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/zone_physics.py:177 CLAMP_DROP`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/zone_physics.py:216 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/zone_physics.py:220 CLAMP_DROP*2`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/zone_physics.py:221 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/zone_physics.py:227 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/zone_physics.py:246 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/zone_physics.py:252 CLAMP_DROP*2`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/zone_physics.py:273 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/zone_physics.py:276 GUARD_OFF`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/zone_physics.py:278 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.
- `custom_components/heatpump_optimizer/zone_physics.py:373 RETURN_DEL`: pinned by `mutation-autofix`; `tests/features_surface.py` fails on it.

## Approval

Pending `@tvofi`'s approving review, on #4909. The one policy file in this diff, `dev/governance/dimensions/D15.md`, is #4909's edit, carried here by the stack; this group changes no policy file. It leaves this diff once #4909 is on main.

## Red checks

- `tests / mutation`: red by construction on the sites under `## Unpinned sites`; `mutation-autofix` pins the killed ones after the push.
- `tests/entities.py`, in `tests / fast`, two checks. "The unpinned total may only fall": 871 unpinned sites against `max_unpinned_sites` 779. Batch B alone reads 780. The other 91 are this group's, under `## Unpinned sites`; the total falls as `mutation-autofix` pins them, and the cap is not raised. "R12 N-log-flood barrier owners": `price_model.py`, `series_error` calls `prices_from_entity_state` with no owner. Both lines are batch B's, and this group does not touch the file. The cheaper detector for both is the script itself on the merged batch.
- Reds at commits this head carries from the pull requests below it, none at a commit of this group: `arch-score / arch-score`, `governance / instrument-self-tests`, `governance / policy-docs`, `governance / wave-script`, `pr-contract / pr-contract`, `tests / closures`, `tests / fast (3.14, 1/4)`, `tests / fast (3.14, 2/4)`, `tests / fast (3.14, 3/4)`, `tests / fast (3.14, 4/4)`, `tests / mutation-autofix`, `tests / replay`, `tests / typing`, and `tests / nightly-status`, which reports main's nightly run. They belong to those pull requests and are for their own `## Red checks` to answer. I did not re-check each one.

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
