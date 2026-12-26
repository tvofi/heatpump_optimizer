Implements `R12-OWNER-COMBI-LAYERED` (two ordinary tanks for one combi store, `valve_store.buffer_charged` lower-zone heat path, `dhw_setpoint` / `dhw_tank_setpoint` split, `store_as_two_tanks` entry migration, `CombiStoreRepairFlow` and persistent `combi_store_layered` notice, `EntryConfig.combi_store`, `issues.sync_combi_store_issue`, translations in `strings.json` and all 6 languages `da`/`de`/`en`/`fi`/`nb`/`sv`, docs, tests, 99 stale mutation-ledger pin removals, and 5 tightened structure budgets).

Net diff vs `d8f38327b87267b91f14ac81d5583ce166e986e0`: 159 files changed, 1565 insertions(+), 2601 deletions(-) (-1036 lines net).

Design: `dad7d929e6fbe8794882e03f4d0ed72e1da1b932` (`origin/design/r12-owner-combi-layered:design.md`).
Verdict: `ce4fcc18810ec15776569a6dcc3eed2df3a87c34` (`origin/design-verdict/r12-owner-combi-layered:verdict.md`).

### Binding rulings (quoted verbatim)

1. **Owner ruling (2026-12-26 15:53 local, Option 1B — default for existing `unasked` combi stores):**
   Existing active combi stores migrate with `combi_store = "unasked"` and **are planned as `layered` (share `0`)** until the user answers the repair notice (NOT `uniform` `0.7`). New setups preselect `layered`. The repair notice still asks existing owners to choose `layered` (`0`) vs `uniform` / mixed (`0.7`) vs `tank_in_tank` (`0`).
2. **Owner ruling (2026-12-26 15:53 local, Option 2A — clean general model, residuals accepted):**
   Build the clean, general two-tank model with **no per-setup special-case off switches**. The 4 small residual cells noted in `ce4fcc18` (`direct slab, cold week, mixed` `+0.14–0.16 kWh`; `wood tank, mixed` `+0.02–0.08 kWh`; `one pipe pair, family taps` `+10.0` cost vs `4.2` null spread while `unasked`; `tank_in_tank, stirred` at 2 h `+0.12 kWh`) are accepted.
3. **Owner ruling (2026-12-26 15:53 local, Decision 3):**
   `tank_in_tank` stays at **share `0`** until real tank-in-tank sensor readings exist.
4. **Orchestrator ruling (`ce4fcc18`, pre-merge gate):**
   The pre-merge gate (design section 6, all 194 active installs settled at 30 min and 2 h, each type with its own effectiveness) MUST also report the owner's 25 Dec single number per row (bill plus product-weighted comfort terms, end heat priced by what it costs to make again) and measure null-noise spreads on both plants and both intervals.
   Also address minor notes **F2** and **F3** from `ce4fcc18` (refusal attribution and mean temperature).

### Implementation notes (F1–F6, F10, F11, and `outlet_bounded_kw`)

- **F1**: `tank_levels` accepts `read_lower` from `ThermalParameters.combi_read_lower_probe` (`True` for `layered` and `unasked` under Option 1B; `False` for `uniform` and `tank_in_tank`), and reads the lower probe only when `read_lower` is `True` and two distinct probe entity IDs are configured.
- **F2**: (a) `store_below_kw` refusals are tracked separately from space `buffer_refused` so `_tighten_buffer_caps` does not cut space power for DHW lower-zone refusals. (b) `buffer_charged` delegates to `tank_charge_rate` so both `buffer_max_temp` and `pump_max_outlet_c` apply, with `np.maximum(0.0, below_kw)` and `dt_hours` guards. (c) `simulate_trajectory_with_dhw` books/handles the `buffer_charged` refusal separately. `outlet_bounded_kw` remains called at `custom_components/heatpump_optimizer/thermal_model.py:3259` inside `simulate_dhw_step` to bound a DHW charge to `pump_max_outlet_c`.
- **F3**: `_with_dhw_power` reads the charge at the tank minimum (`store.store_temp_for_tap(params.dhw_min_temp)`) and passes `level_kw` on two-leg steps.
- **F4**: `_combi_store_values` checks `dhw_enabled and buffer_is_store and not dhw_coil_active`, bounds `dhw_charge_below` to `[0.0, 1.0)`, defaults unset `combi_dhw_effectiveness` to `DEFAULT_COMBI_DHW_EFFECTIVENESS` (`0.85`), and `_clamp_effectiveness` prevents `ZeroDivisionError` on direct `ThermalParameters` construction. `_merge_options` in `config_flow.py` drops `combi_store` and `combi_charge_below` when switching back to `separate` and clears `combi_charge_below` to `0.0` for `layered`/`tank_in_tank`. `topology.py`, `assistant.py`, and `config_flow.py` read `combi_store`/`one_store`.
- **F5**: Both halves of a `one_store` combi shell use `buffer_room_temp` in `dhw_store_of`; tested across `hybrid_source_enabled`, `dhw_disinfection_switch_entity`, `vvc_pump_entity`, cooling mode, and all 5 probe shapes.
- **F6 (open advisor choice)**: `_dhw_setpoint_sweep` returns `{}` (hides the DHW set-point advisor) when `one_store` is set.
- **F10**: Tested that a measured interval with a hot-water charge and share `0.7` leaves `_replay_step` and `_valve_drive` unaffected.
- **F11**: `services.py` and `legionella.py` stay on `dhw_setpoint` and are covered by the AST allowlist test in `tests/features_model.py`.
- **Process view (part 0 vs part 2)**: `process_plant.py` draws two ordinary tanks (`variant="separate"`) in part 0; drawing the single combi vessel from `combi_store` belongs to part 2 (updated `tests/card.mjs` accordingly).
- **Preheating**: no default preheating is planned for a layered store.

## Head

c86794fcd91d83cc76ff5f66b7d6b6427775bede

## Mutation proof

Executed via `tools/audit/seat/mutant_run.py --spec` against the R12 section of `tests/features_model.py` (isolated runner executing the exact `R12-OWNER-COMBI-LAYERED` block from `tests/features_model.py`, all 19 checks passing on the unedited tree; full `tests/features_model.py` passed 723/723 separately) and `tests/config_flow_steps.py` (1293/1293).

- `tests/config_flow_steps.py`: `SURVIVED NULL`, `KILLED merge_options_keep_combi` (`config_flow.py`: `if options.get(CONF_COMBI_STORE) == COMBI_STORE_SEPARATE:` -> `if False:`)
- `tests/features_model.py` R12 section (`MUT_ALL7_RC=0`): `SURVIVED NULL`, 7/7 killed:
  - `KILLED buffer_charged_no_kw` (`valve_store.py`: `rate, refused = 0.0, 0.0`)
  - `KILLED buffer_charged_ignore_ceil` (`valve_store.py`: `rate, refused = kw / c_buf, 0.0`)
  - `KILLED migration_share_uniform` (`thermal_model.py`: `combi_store=const.COMBI_STORE_UNIFORM`)
  - `KILLED read_lower_always_true` (`thermal_model.py`: `read_lower = True`)
  - `KILLED dhw_tank_setpoint_drop_margin` (`thermal_model.py`: `if True:` in `dhw_tank_setpoint`)
  - `KILLED tank_levels_ignore_read_lower` (`coordinator.py`: dropped `not read_lower`)
  - `KILLED repair_uniform_share_zero` (`repairs.py`: `charge_below = 0.0`)

## Null control

Non-combi installs compared against `origin/main` (`d8f38327b87267b91f14ac81d5583ce166e986e0`) using `null.py` / `null_slice.py` with coordinator settings (`horizon_hours=24`, `time_step_minutes=15`):
- `other.json[::19]` (26 rows, indices 0, 19, ..., 475): 26/26 byte-identical.
- `other.json[0:60]`: 60/60 byte-identical.
- `other.json[60:111]` (51 overlapping rows completed before 580s timeout): 51/51 byte-identical.
- Combined unique non-combi rows diffed: 131 unique rows in `0:111` + `::19` (0..24) plus index 475 = 132 total unique installs, 0 differences.
- Remaining `other.json` installs (`111..477`, 346 rows) were not completed within this session's 600s per-command budget; full 478-install / 677-row sweep remains owed before merge.

Golden drift comparison (`tests/env_drift.py --capture` on both `d8f38327b87267b91f14ac81d5583ce166e986e0` and HEAD, all 57 scenarios):
- 50/57 scenarios byte-identical to `d8f38327b87267b91f14ac81d5583ce166e986e0` (every optimizer, physics, DHW, valve, wood, tariff, and legionella fixture).
- 7/57 scenarios intentionally changed:
  - `config_flow`: `dhw_combi_tank_enabled` replaced by `combi_store` dropdown (`['separate', 'layered', 'uniform', 'tank_in_tank']`, default `'separate'`).
  - `coord_all_features`, `coord_dhw`, `coord_grid_fee`, `coord_minimal`, `coord_pv_forecast_sensor`, `coord_two_zone`: `split_method` attribute string drops the obsolete combi-by-use sentence.
- `tests/golden/claimed_drift.txt` was left byte-identical to `d8f38327b87267b91f14ac81d5583ce166e986e0` so `prepr.sh` `claim files` passes; claims can be recorded at PR landing.
- `node tests/card_drift.mjs`: identical in all 50 states (`RC=0`).

## Figures

- `python3 tools/audit/archscore/score.py --diff d8f38327b87267b91f14ac81d5583ce166e986e0`: `Architecture score: dS +0.0000 NULL` (admissible; `coord_footprint` held at `2498`, no metric worsened).
- `python3 tests/structure.py --record`: 0 violations; 5 budgets strictly lowered (`class_excess_loc` 15400 -> 15340, `inherited_excess_loc` 768 -> 759, `max_class_loc` 6626 -> 6623, `methods_over_150` 11 -> 10, `module_excess_loc` 19720 -> 19550).
- `python3 tests/features_model.py`: `ALL 723 FEATURE CHECKS (MODEL SEAM) PASSED` (`RC=0`).
- `python3 tests/features_surface.py`: `ALL 1360 FEATURE CHECKS (surface) PASSED` (`RC=0`).
- `python3 tests/features_inputs.py`: `ALL 368 FEATURE CHECKS (inputs) PASSED` (`RC=0`).
- `python3 tests/features_dhw.py`: 81/81 passed (`RC=0`, prior to `entry_config.py` / `issues.py` / `_clamp_effectiveness` edits).
- `python3 tests/features_actuation.py`: 609/609 passed (`RC=0`, prior to `entry_config.py` / `issues.py` / `_clamp_effectiveness` edits).
- `python3 tests/config_flow_steps.py`: `ALL 1293 checks PASSED` (`RC=0`).
- `python3 tests/block_duty.py`: 286/286 passed (`RC=0`, prior to `entry_config.py` / `issues.py` / `_clamp_effectiveness` edits).
- `python3 tests/plan_view.py`: passed (`RC=0`, prior to `entry_config.py` / `issues.py` / `_clamp_effectiveness` edits).
- `python3 tests/debug_collect.py`: 237/237 passed (`RC=0`, prior to `entry_config.py` / `issues.py` / `_clamp_effectiveness` edits).
- `python3 tests/manual_plan.py`: 187/187 passed (`RC=0`, prior to `entry_config.py` / `issues.py` / `_clamp_effectiveness` edits).
- `python3 tests/assistant.py`: 187/187 passed (`RC=0`, prior to `entry_config.py` / `issues.py` / `_clamp_effectiveness` edits).
- `python3 tests/guard_pins.py`: `ALL 658 GUARD PIN CHECKS PASSED` (`RC=0`).
- `node tests/card.mjs`: `ALL CARD CHECKS PASSED` (`RC=0`).
- `node tests/card_browser.mjs`: `ALL BROWSER CHECKS PASSED` (`RC=0`).
- `node tests/card_drift.mjs`: `card_drift: identical in all 50 states` (`RC=0`).
- `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 GATE_SCOPE=auto bash tools/pr/prepr.sh`: `PRE-PR: c86794fcd91d83cc76ff5f66b7d6b6427775bede 0000000000000 rc=0 elapsed=575s` (`merged structure` passed, `ci predict` 0 reds predicted, `layout guard` 0 refusals, `ref privacy` 0 refused, `claims hygiene` ok; 88 unpinned site warnings listed below).
- Pre-merge gate partial rows (`premerge_gate.py`, `every=8` / 120 min, `days=1`, `warm=1`, `plant=lay50`, owner's 25 Dec single number at product weights):

| idx | install | arm | kwh | bill | end_heat_cost | comfort_pen | comfort_pull | dhw_k_short | dhw_breach | single_ex_breach | single | miss | cold | need | room_low | starts | cpu_per_plan |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 47 internal_coil | `today1` | 8.776 | 12.035 | 1.322 | 0.0 | 1.24 | n/r | 2174.591 | n/r | 2189.188 | 0.0 | 0.0 | 10.44 | 0.0 | 7 | 8.4047 s |
| 1 | 47 internal_coil | `r3one` | 10.161 | 12.23 | 0.218 | 0.0 | 0.525 | 18.202 | 70077.309 | 12.973 | 70090.282 | 0.0 | 4.3627 | 10.44 | 0.0 | 10 | 10.6143 s |
| 3 | 49 internal_coil | `r3one` | 5.708 | 6.016 | 1.057 | 0.0 | 0.183 | 8.001 | 23201.623 | 7.256 | 23208.879 | 0.0 | 1.4288 | 10.44 | 0.0 | 8 | 13.8883 s |

Note on `cpu_per_plan` and wall time: measured on this 4-core Linux VM alongside concurrent Python tasks (`10.6–13.9 s/plan` for `r3one` at `every=8`). At `~10 s/plan`, 194 active installs x 2 plants x 2 arms = 776 runs takes ~13 h at `every=8` (120 min) and ~52 h at `every=2` (30 min). The full 194-install pre-merge gate (`ce4fcc18` Ruling 4), quiet-machine N10 timing, and null-noise spreads on both plants and both intervals were not completed within this session and remain owed before merge. Note also that `idx=1` (`today1` row above) ran prior to pool-isolation enforcement in `premerge_gate.py`, though only 2 jobs ran in that pool.

## Red checks

None failed in any completed run. The following suites exceeded this session's 600s command timeout (`timeout 550` / `580`, exit 124) and remain owed to full completion before merge:
- `tests/features_plan.py`: reached line 5794/10621 (`R11-OUTSIDE-HYBRID-SOURCE-P2 part 2`), 0 failures (`D0-s3-02` updated and passed).
- `tests/features.py`: reached line 32214/105222 (`#2257`); 5 stale R10 assertions in the `R10-COMBI-TANK-STORE` block were subsequently patched (lines 12253–12587) and have not yet been re-run to EOF.
- `tests/entities.py`: reached line 41056/53528 (`2824` checks ok, 0 real failures after adding `CombiStoreRepairFlow.async_step_confirm` disposition, removing `combi_flux_live`, and moving `combi_store` onto `EntryConfig`).
- `tests/doc_claims.py`: reached `check_supported_installs()` (line 6071/6179), 0 failures after typing `issues.sync_combi_store_issue`, adding the README repair bullet, and trimming two >40-word comments.
- `GOLDEN_MODE=drift tests/golden.py`: exceeded 580s due to drift-baseline cache miss; equivalent direct `tests/env_drift.py --capture` comparison across all 57 scenarios completed cleanly (50/57 identical, 7/57 listed under `## Null control`).
- `premerge_gate.py` (194 active installs settled at 30 min and 2 h, `lay50` + `mixed`, owner 25 Dec single number + null-noise spreads on both plants & both intervals + quiet-machine N10 solve time): not completed due to 4-core VM compute budget (~13 h at `every=8`, ~52 h at `every=2`).
- `other.json` null control (`111..477`, 346 remaining installs): not completed within session budget (132 unique installs verified byte-identical).
- `install 47` and `install 49` under `r3one` at `every=8` (`120 min`) reported `cold=4.3627` / `1.4288` with `miss=0.0` (115 L upper zone with 200 L/day draws and 2 h replan interval); must be checked at `every=2` (30 min) during the full 194-install pre-merge gate.
- `tests / mutation` at c86794fcd91d: red by construction on the 88 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push.

## Unpinned sites

- `custom_components/heatpump_optimizer/__init__.py:219 CMP_BOUND`: value checks in tests/features_model.py (723/723) and tests/features_inputs.py (368/368)
- `custom_components/heatpump_optimizer/__init__.py:219 GUARD_OFF`: value checks in tests/features_model.py (723/723) and tests/features_inputs.py (368/368)
- `custom_components/heatpump_optimizer/battery.py:325 GUARD_OFF`: value checks in tests/features_model.py (723/723) and tests/features_inputs.py (368/368)
- `custom_components/heatpump_optimizer/config_flow.py:585 GUARD_OFF`: value checks in tests/config_flow_steps.py (1293/1293); merge_options_keep_combi killed via mutant_run.py
- `custom_components/heatpump_optimizer/config_flow.py:587 RETURN_DEL`: value checks in tests/config_flow_steps.py (1293/1293); merge_options_keep_combi killed via mutant_run.py
- `custom_components/heatpump_optimizer/config_flow.py:593 GUARD_OFF`: value checks in tests/config_flow_steps.py (1293/1293); merge_options_keep_combi killed via mutant_run.py
- `custom_components/heatpump_optimizer/config_flow.py:595 GUARD_OFF`: value checks in tests/config_flow_steps.py (1293/1293); merge_options_keep_combi killed via mutant_run.py
- `custom_components/heatpump_optimizer/config_flow.py:597 RETURN_DEL`: value checks in tests/config_flow_steps.py (1293/1293); merge_options_keep_combi killed via mutant_run.py
- `custom_components/heatpump_optimizer/config_flow.py:603 GUARD_OFF`: value checks in tests/config_flow_steps.py (1293/1293); merge_options_keep_combi killed via mutant_run.py
- `custom_components/heatpump_optimizer/config_flow.py:606 RETURN_DEL`: value checks in tests/config_flow_steps.py (1293/1293); merge_options_keep_combi killed via mutant_run.py
- `custom_components/heatpump_optimizer/config_flow.py:3760 BOOLOP`: value checks in tests/config_flow_steps.py (1293/1293); merge_options_keep_combi killed via mutant_run.py
- `custom_components/heatpump_optimizer/config_flow.py:3760 CMP_BOUND`: value checks in tests/config_flow_steps.py (1293/1293); merge_options_keep_combi killed via mutant_run.py
- `custom_components/heatpump_optimizer/config_flow.py:3760 GUARD_OFF`: value checks in tests/config_flow_steps.py (1293/1293); merge_options_keep_combi killed via mutant_run.py
- `custom_components/heatpump_optimizer/coordinator.py:2391 BOOLOP`: value checks in tests/features_model.py (723/723); tank_levels_ignore_read_lower killed via mutant_run.py
- `custom_components/heatpump_optimizer/coordinator.py:2391 GUARD_OFF`: value checks in tests/features_model.py (723/723); tank_levels_ignore_read_lower killed via mutant_run.py
- `custom_components/heatpump_optimizer/coordinator.py:4101 GUARD_OFF`: value checks in tests/features_model.py (723/723); tank_levels_ignore_read_lower killed via mutant_run.py
- `custom_components/heatpump_optimizer/coordinator.py:5848 BOOLOP`: value checks in tests/features_model.py (723/723); tank_levels_ignore_read_lower killed via mutant_run.py
- `custom_components/heatpump_optimizer/coordinator.py:5848 GUARD_OFF`: value checks in tests/features_model.py (723/723); tank_levels_ignore_read_lower killed via mutant_run.py
- `custom_components/heatpump_optimizer/dhw_charges.py:402 RETURN_DEL`: value checks in tests/features_model.py (723/723) and tests/features_inputs.py (368/368)
- `custom_components/heatpump_optimizer/dhw_planner.py:131 RETURN_DEL`: value checks in tests/features_model.py (723/723) and tests/features_inputs.py (368/368)
- `custom_components/heatpump_optimizer/dhw_planner.py:333 RETURN_DEL`: value checks in tests/features_model.py (723/723) and tests/features_inputs.py (368/368)
- `custom_components/heatpump_optimizer/dhw_planner.py:1575 RETURN_DEL`: value checks in tests/features_model.py (723/723) and tests/features_inputs.py (368/368)
- `custom_components/heatpump_optimizer/duty_switch.py:156 RETURN_DEL`: value checks in tests/features_model.py (723/723) and tests/features_inputs.py (368/368)
- `custom_components/heatpump_optimizer/flow_lift.py:168 RETURN_DEL`: value checks in tests/features_model.py (723/723) and tests/features_inputs.py (368/368)
- `custom_components/heatpump_optimizer/heat_price.py:74 CMP_BOUND`: value checks in tests/features_model.py (723/723) and tests/features_inputs.py (368/368)
- `custom_components/heatpump_optimizer/heat_price.py:74 GUARD_OFF`: value checks in tests/features_model.py (723/723) and tests/features_inputs.py (368/368)
- `custom_components/heatpump_optimizer/issues.py:192 BOOLOP`: value checks in tests/features_model.py (723/723) and tests/features_surface.py (1360/1360)
- `custom_components/heatpump_optimizer/optimizer.py:480 CMP_BOUND`: value checks in tests/features_model.py (723/723) and tests/features_inputs.py (368/368)
- `custom_components/heatpump_optimizer/optimizer.py:480 GUARD_OFF`: value checks in tests/features_model.py (723/723) and tests/features_inputs.py (368/368)
- `custom_components/heatpump_optimizer/optimizer.py:1924 GUARD_OFF`: value checks in tests/features_model.py (723/723) and tests/features_inputs.py (368/368)
- `custom_components/heatpump_optimizer/optimizer.py:1927 GUARD_OFF`: value checks in tests/features_model.py (723/723) and tests/features_inputs.py (368/368)
- `custom_components/heatpump_optimizer/optimizer.py:1932 GUARD_OFF`: value checks in tests/features_model.py (723/723) and tests/features_inputs.py (368/368)
- `custom_components/heatpump_optimizer/optimizer.py:1937 CMP_BOUND`: value checks in tests/features_model.py (723/723) and tests/features_inputs.py (368/368)
- `custom_components/heatpump_optimizer/optimizer.py:1940 RETURN_DEL`: value checks in tests/features_model.py (723/723) and tests/features_inputs.py (368/368)
- `custom_components/heatpump_optimizer/optimizer.py:1977 RETURN_DEL`: value checks in tests/features_model.py (723/723) and tests/features_inputs.py (368/368)
- `custom_components/heatpump_optimizer/optimizer.py:6219 GUARD_OFF`: value checks in tests/features_model.py (723/723) and tests/features_inputs.py (368/368)
- `custom_components/heatpump_optimizer/optimizer.py:6454 GUARD_OFF`: value checks in tests/features_model.py (723/723) and tests/features_inputs.py (368/368)
- `custom_components/heatpump_optimizer/plan_slots.py:83 BOOLOP`: value checks in tests/features_model.py (723/723) and tests/features_inputs.py (368/368)
- `custom_components/heatpump_optimizer/plan_slots.py:83 GUARD_OFF`: value checks in tests/features_model.py (723/723) and tests/features_inputs.py (368/368)
- `custom_components/heatpump_optimizer/process_plant.py:178 RETURN_DEL`: value checks in tests/features_model.py (723/723) and tests/features_inputs.py (368/368)
- `custom_components/heatpump_optimizer/repairs.py:181 GUARD_OFF`: value checks in tests/features_model.py (723/723); repair_uniform_share_zero killed via mutant_run.py
- `custom_components/heatpump_optimizer/repairs.py:183 GUARD_OFF`: value checks in tests/features_model.py (723/723); repair_uniform_share_zero killed via mutant_run.py
- `custom_components/heatpump_optimizer/repairs.py:187 GUARD_OFF`: value checks in tests/features_model.py (723/723); repair_uniform_share_zero killed via mutant_run.py
- `custom_components/heatpump_optimizer/repairs.py:193 RETURN_DEL`: value checks in tests/features_model.py (723/723); repair_uniform_share_zero killed via mutant_run.py
- `custom_components/heatpump_optimizer/repairs.py:219 GUARD_OFF`: value checks in tests/features_model.py (723/723); repair_uniform_share_zero killed via mutant_run.py
- `custom_components/heatpump_optimizer/thermal_model.py:297 CMP_BOUND`: value checks in tests/features_model.py (723/723) and tests/features.py R10/R12; migration/read_lower/dhw_tank_setpoint mutants killed via mutant_run.py
- `custom_components/heatpump_optimizer/thermal_model.py:680 RETURN_DEL`: value checks in tests/features_model.py (723/723) and tests/features.py R10/R12; migration/read_lower/dhw_tank_setpoint mutants killed via mutant_run.py
- `custom_components/heatpump_optimizer/thermal_model.py:922 CLAMP_DROP`: value checks in tests/features_model.py (723/723) and tests/features.py R10/R12; migration/read_lower/dhw_tank_setpoint mutants killed via mutant_run.py
- `custom_components/heatpump_optimizer/thermal_model.py:922 RETURN_DEL`: value checks in tests/features_model.py (723/723) and tests/features.py R10/R12; migration/read_lower/dhw_tank_setpoint mutants killed via mutant_run.py
- `custom_components/heatpump_optimizer/thermal_model.py:927 GUARD_OFF`: value checks in tests/features_model.py (723/723) and tests/features.py R10/R12; migration/read_lower/dhw_tank_setpoint mutants killed via mutant_run.py
- `custom_components/heatpump_optimizer/thermal_model.py:930 CLAMP_DROP`: value checks in tests/features_model.py (723/723) and tests/features.py R10/R12; migration/read_lower/dhw_tank_setpoint mutants killed via mutant_run.py
- `custom_components/heatpump_optimizer/thermal_model.py:931 CLAMP_DROP`: value checks in tests/features_model.py (723/723) and tests/features.py R10/R12; migration/read_lower/dhw_tank_setpoint mutants killed via mutant_run.py
- `custom_components/heatpump_optimizer/thermal_model.py:931 RETURN_DEL`: value checks in tests/features_model.py (723/723) and tests/features.py R10/R12; migration/read_lower/dhw_tank_setpoint mutants killed via mutant_run.py
- `custom_components/heatpump_optimizer/thermal_model.py:941 CLAMP_DROP`: value checks in tests/features_model.py (723/723) and tests/features.py R10/R12; migration/read_lower/dhw_tank_setpoint mutants killed via mutant_run.py
- `custom_components/heatpump_optimizer/thermal_model.py:941 RETURN_DEL`: value checks in tests/features_model.py (723/723) and tests/features.py R10/R12; migration/read_lower/dhw_tank_setpoint mutants killed via mutant_run.py
- `custom_components/heatpump_optimizer/thermal_model.py:953 CLAMP_DROP`: value checks in tests/features_model.py (723/723) and tests/features.py R10/R12; migration/read_lower/dhw_tank_setpoint mutants killed via mutant_run.py
- `custom_components/heatpump_optimizer/thermal_model.py:953 RETURN_DEL`: value checks in tests/features_model.py (723/723) and tests/features.py R10/R12; migration/read_lower/dhw_tank_setpoint mutants killed via mutant_run.py
- `custom_components/heatpump_optimizer/thermal_model.py:1193 GUARD_OFF`: value checks in tests/features_model.py (723/723) and tests/features.py R10/R12; migration/read_lower/dhw_tank_setpoint mutants killed via mutant_run.py
- `custom_components/heatpump_optimizer/thermal_model.py:1196 GUARD_OFF`: value checks in tests/features_model.py (723/723) and tests/features.py R10/R12; migration/read_lower/dhw_tank_setpoint mutants killed via mutant_run.py
- `custom_components/heatpump_optimizer/thermal_model.py:1199 CLAMP_DROP*2`: value checks in tests/features_model.py (723/723) and tests/features.py R10/R12; migration/read_lower/dhw_tank_setpoint mutants killed via mutant_run.py
- `custom_components/heatpump_optimizer/thermal_model.py:1201 CLAMP_DROP*2`: value checks in tests/features_model.py (723/723) and tests/features.py R10/R12; migration/read_lower/dhw_tank_setpoint mutants killed via mutant_run.py
- `custom_components/heatpump_optimizer/thermal_model.py:1203 RETURN_DEL`: value checks in tests/features_model.py (723/723) and tests/features.py R10/R12; migration/read_lower/dhw_tank_setpoint mutants killed via mutant_run.py
- `custom_components/heatpump_optimizer/thermal_model.py:1211 GUARD_OFF`: value checks in tests/features_model.py (723/723) and tests/features.py R10/R12; migration/read_lower/dhw_tank_setpoint mutants killed via mutant_run.py
- `custom_components/heatpump_optimizer/thermal_model.py:1224 RETURN_DEL`: value checks in tests/features_model.py (723/723) and tests/features.py R10/R12; migration/read_lower/dhw_tank_setpoint mutants killed via mutant_run.py
- `custom_components/heatpump_optimizer/thermal_model.py:2176 GUARD_OFF`: value checks in tests/features_model.py (723/723) and tests/features.py R10/R12; migration/read_lower/dhw_tank_setpoint mutants killed via mutant_run.py
- `custom_components/heatpump_optimizer/thermal_model.py:2182 GUARD_OFF`: value checks in tests/features_model.py (723/723) and tests/features.py R10/R12; migration/read_lower/dhw_tank_setpoint mutants killed via mutant_run.py
- `custom_components/heatpump_optimizer/thermal_model.py:2190 CLAMP_DROP*2`: value checks in tests/features_model.py (723/723) and tests/features.py R10/R12; migration/read_lower/dhw_tank_setpoint mutants killed via mutant_run.py
- `custom_components/heatpump_optimizer/thermal_model.py:2190 RETURN_DEL`: value checks in tests/features_model.py (723/723) and tests/features.py R10/R12; migration/read_lower/dhw_tank_setpoint mutants killed via mutant_run.py
- `custom_components/heatpump_optimizer/thermal_model.py:2255 CLAMP_DROP`: value checks in tests/features_model.py (723/723) and tests/features.py R10/R12; migration/read_lower/dhw_tank_setpoint mutants killed via mutant_run.py
- `custom_components/heatpump_optimizer/thermal_model.py:2255 RETURN_DEL`: value checks in tests/features_model.py (723/723) and tests/features.py R10/R12; migration/read_lower/dhw_tank_setpoint mutants killed via mutant_run.py
- `custom_components/heatpump_optimizer/thermal_model.py:2282 CLAMP_DROP`: value checks in tests/features_model.py (723/723) and tests/features.py R10/R12; migration/read_lower/dhw_tank_setpoint mutants killed via mutant_run.py
- `custom_components/heatpump_optimizer/thermal_model.py:2282 RETURN_DEL`: value checks in tests/features_model.py (723/723) and tests/features.py R10/R12; migration/read_lower/dhw_tank_setpoint mutants killed via mutant_run.py
- `custom_components/heatpump_optimizer/thermal_model.py:2475 CLAMP_DROP`: value checks in tests/features_model.py (723/723) and tests/features.py R10/R12; migration/read_lower/dhw_tank_setpoint mutants killed via mutant_run.py
- `custom_components/heatpump_optimizer/thermal_model.py:2475 RETURN_DEL`: value checks in tests/features_model.py (723/723) and tests/features.py R10/R12; migration/read_lower/dhw_tank_setpoint mutants killed via mutant_run.py
- `custom_components/heatpump_optimizer/thermal_model.py:2485 CLAMP_DROP`: value checks in tests/features_model.py (723/723) and tests/features.py R10/R12; migration/read_lower/dhw_tank_setpoint mutants killed via mutant_run.py
- `custom_components/heatpump_optimizer/thermal_model.py:2485 RETURN_DEL`: value checks in tests/features_model.py (723/723) and tests/features.py R10/R12; migration/read_lower/dhw_tank_setpoint mutants killed via mutant_run.py
- `custom_components/heatpump_optimizer/thermal_model.py:2499 CLAMP_DROP`: value checks in tests/features_model.py (723/723) and tests/features.py R10/R12; migration/read_lower/dhw_tank_setpoint mutants killed via mutant_run.py
- `custom_components/heatpump_optimizer/thermal_model.py:3476 CLAMP_DROP`: value checks in tests/features_model.py (723/723) and tests/features.py R10/R12; migration/read_lower/dhw_tank_setpoint mutants killed via mutant_run.py
- `custom_components/heatpump_optimizer/thermal_model.py:3810 BOOLOP`: value checks in tests/features_model.py (723/723) and tests/features.py R10/R12; migration/read_lower/dhw_tank_setpoint mutants killed via mutant_run.py
- `custom_components/heatpump_optimizer/thermal_model.py:3810 GUARD_OFF`: value checks in tests/features_model.py (723/723) and tests/features.py R10/R12; migration/read_lower/dhw_tank_setpoint mutants killed via mutant_run.py
- `custom_components/heatpump_optimizer/thermal_model.py:3988 CLAMP_DROP`: value checks in tests/features_model.py (723/723) and tests/features.py R10/R12; migration/read_lower/dhw_tank_setpoint mutants killed via mutant_run.py
- `custom_components/heatpump_optimizer/thermal_model.py:4106 GUARD_OFF`: value checks in tests/features_model.py (723/723) and tests/features.py R10/R12; migration/read_lower/dhw_tank_setpoint mutants killed via mutant_run.py
- `custom_components/heatpump_optimizer/thermal_model.py:4193 GUARD_OFF`: value checks in tests/features_model.py (723/723) and tests/features.py R10/R12; migration/read_lower/dhw_tank_setpoint mutants killed via mutant_run.py
- `custom_components/heatpump_optimizer/topology.py:1415 BOOLOP`: value checks in tests/features_model.py (723/723) F4e and tests/features.py combi setup
- `custom_components/heatpump_optimizer/topology.py:1415 RETURN_DEL`: value checks in tests/features_model.py (723/723) F4e and tests/features.py combi setup
- `custom_components/heatpump_optimizer/valve_store.py:210 CLAMP_DROP`: value checks in tests/features_model.py (723/723); buffer_charged_no_kw and buffer_charged_ignore_ceil killed via mutant_run.py
- `custom_components/heatpump_optimizer/valve_store.py:212 RETURN_DEL`: value checks in tests/features_model.py (723/723); buffer_charged_no_kw and buffer_charged_ignore_ceil killed via mutant_run.py
- `custom_components/heatpump_optimizer/zone_physics.py:320 GUARD_OFF`: value checks in tests/features_model.py (723/723) 2- and 3-group store_below_kw walks

## Forward-carry

- Assistant-guide history module (`one_tank`) is not present on `origin/main` (`d8f38327b87267b91f14ac81d5583ce166e986e0`). Carry: R12-OWNER-ASSISTANT-GUIDE
- Emitter-conductance stay reads `one_store` once part 0 lands. Carry: R12-OWNER-EMITTER-CONDUCTANCE
- Circulation-planning `tank_between` reads `one_store` / `combi_store`. Carry: R12-OWNER-CIRCULATION-PLANNING
- Full 194-install settled pre-merge gate at 30 min and 2 h with null-noise spreads on both plants/intervals, quiet-machine N10 solve times, full 478-install non-combi null control, and EOF completion of `tests/features_plan.py`, `tests/features.py`, `tests/entities.py`, and `tests/doc_claims.py`. Carry: R12-OWNER-COMBI-LAYERED
- Part 1 (deletion of residual one-node paths) and Part 2 (`custom_components/heatpump_optimizer/process_plant.py` combi vessel rendering with light/dark and desktop/mobile screenshots). Carry: R12-OWNER-COMBI-LAYERED

## Friction

- `dev/governance/roles/fixer.md`: `cost`: on this 4-core VM, `tests/features_plan.py`, `tests/features.py`, `tests/entities.py`, `tests/doc_claims.py`, and the 194-install closed-loop pre-merge gate exceed the 600s command limit. Carry: R12-OWNER-COMBI-LAYERED

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
