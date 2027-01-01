# Audit Round 13 — D12-s1-twin (`neon-high`)

- **Dimension**: D12 (Generalization)
- **Scope**: `D12-s1` (`M1`, `M6` across all D12 files)
- **Baseline SHA**: `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`
- **Machine**: Linux x86_64, 4 vCPU, Python 3.14.7 (venv-ci), Node v22.23.5 (shared box B4)
- **Exposure**: none (baseline-only; paired finder directory `dev/audit/rounds/round13/D12/s1/` and earlier round reports not read; `gh` not run)
- **Provisional timing note**: all wall/CPU/`load1`/`thread_factor` figures are `provisional: true` (shared box B4); exact counts and boolean results are final.

## Coverage Summary

| Step | Enumerator | Universe | Examined | Not reached | Redispatched |
|---|---|---:|---:|---:|---|
| `D12.M1` | `python3 -I tools/audit/enumerate.py d12-cells --pairs` | 28671 | 28671 | 0 | `C1..C81` all examined |
| `D12.M6` | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s1-twin/m6_shrink_perturbation.py` | 11 | 11 | 0 | `C82` examined |

- **Levels (240)**: 199 witnessable levels via `product_reads.py generality` (`generality.tsv`, `d12_ledger_s0..s8.py`; `RESULT read=generality universe=28671 examined=199 levels=199 pairs=0 reached-only=0`, prior wrapper timed out at 600s after `RESULT`); 39 stub-runnable non-witnessable levels (`energy_unit`, `flow_unit`, `house_size`, `language`, `operation_mode`, `power_unit`, `tank_volume`, `temperature_unit`) directly exercised in `m1_surfaces_and_levels.py` (57/57) and in `m1_all_pairs_solve.py` (lacking observables only in `tools/audit/product_reads.py`, `D12-s1-73`); 2 HA version levels (`C1` `2025.6.0`, `C2` `2026.12.4`) directly examined in isolated real Home Assistant virtualenvs (`h74_ha2026_mqtt_import.py --real`, `tests/ha_floor.py verify-inside`, `tests/ha_contract.py --contracts-only`, `config_flow`/`options_flow`/`coordinator._build_data_dict()` smoke).
- **Surfaces (6)**: 5 blueprints + 1 card examined in `m1_surfaces_and_levels.py` and `card_rig.mjs` (992 `plant_cells`).
- **Two-axis pairs (28,425, `C5..C80`)**: ALL 28,425 canonical pairs (exact set equality verified against `enumerate.py d12-cells --pairs`: `missing=0 extra=0`) swept in both `m1_all_pairs.py` (static/model/topology/presets/grid_fee/unit/service/summary plane) and `m1_all_pairs_solve.py` (`gm.execute_row` at 1h/60m incl. config-flow validators vs `expected_refusals` + `HeatPumpOptimizer.optimize()` + `HeatPumpOptimizerCoordinator._build_data_dict()`/`_forecast_arrays()`): `pairs_done=28425`, `pairs_failed=0`, `pairs_coord_failed=0`, `pairs_refused=1633`, `pairs_combi_missed=27953` (`elapsed_s=3189.93s`, `worker_max_thread_factor=1.6532`, `thread_factor=1.2962`, `load1=6.01`, `swapins=0`, provisional). Plus 711 `combi_tank` pairs re-run with `--fix-combi` (`combi_missed`: `472 -> 0`, `coord_failed=0`, `refused=19`, 2 `plant_without_a_combi_store` hits on `mixing_valve_mode=none` where `buffer_is_store=False` and `expected_refusals` matches `tank_in_tank`).
- **Instrument limits noted (not unreached cells)**: `tools/audit/product_reads.py` lacks observables for 10 axes / 41 levels (`D12-s1-73`) and emits `pairs=0` on `d12_ledger_s0..s8.py` (one config per level). Full 28,425-pair solves used `gm`'s default `1h/60m` smoke horizon; the 73 covering-array rows also ran at `6h/30m` (`generality_matrix.py --all`). `homeassistant==2025.6.0` required pinning `pycares<5` (`4.11.0`) in the temp Python 3.13 venv for upstream `aiodns` compatibility.
- **Known open baseline finding**: `D12-s3-03` (`heat_energy.py`, medium) cited and not re-filed.

## Findings (`D12-s1-71`..`D12-s1-74`)

### `D12-s1-71` (`D12.M6`, medium, `P2`, `bug`) — DHW-disabled plants leave `legionella_cycle_active` True and leak DHW state
- **Harness**: `dev/audit/rounds/round13/D12/s1-twin/h71_dhw_off_legionella.py`
- **Executed result** (preserved from prior run): `baseline_leaked_signals=4`, `baseline_due_in_hours=-72.0 h`, `baseline_view_extra_dhw_fields=3`, `baseline_view_next_window_h=6.0 h`, `null_control_legionella_active=1`, `perturbed_leaked_signals=0` (`load1=6.01`, `thread_factor=0.9997`, provisional).
- **Divergent siblings**: `legionella.py:86,732-733,883,938-939` and `legionella_notices.py:69,128` guard with `params.dhw_enabled and params.legionella_cycle_active`; `legionella.py:517,860`, `coordinator.py:3405,5383`, `thermal_model.py:980`, and `dhw_planner.py:467` omit `dhw_enabled`.
- **Expected golden drift**: `tests/golden/coord_grid_fee.json`, `tests/golden/coord_minimal.json`, `tests/golden/coord_pv_forecast_sensor.json`, `tests/golden/coord_two_zone.json`.

### `D12-s1-72` (`D12.M1`, medium, `N-vocabulary-drift`, `bug`) — `generality_matrix` maps `combi_tank` presets to `CONF_COMBI_STORE`
- **Harness**: `dev/audit/rounds/round13/D12/s1-twin/h72_generality_matrix_combi.py`
- **Executed result** (preserved from prior run): `covering_rows=73`, `baseline_missed_rows=36` (`ext_active=0/19`, `coil_active=0/17`, `tit_active=19/19`), `perturbed_missed_rows=0` (`ext_active=19/19`, `coil_active=17/17`), `full_horizon_h=6 h`, `full_step_min=30 min` (`load1=6.17`, `thread_factor=1.0000`, provisional). Confirmed on all 28,425 pairs in `m1_all_pairs_solve.py` (`pairs_combi_missed=27953`; `472 -> 0` on the 711-pair `combi_tank` `--fix-combi` pass).
- **Root cause**: `tests/generality_matrix.py:113` puts `CONF_COMBI_STORE` in `OPTION_AXIS_KEYS["combi_tank"]`, contradicting line 556 (`COMBI_STORE_LAYERED` for non-`tank_in_tank` presets) and bypassing line 404's refusal check. Line 1566 help text claims `24h/15m` while `FULL_HORIZON_H=6.0`, `FULL_STEP_MIN=30`.

### `D12-s1-73` (`D12.M1`, low, `I2`, `bug`) — `objective.json` omits 3 optional entity/sensor fields; `product_reads.py` lacks 10 axes (41 levels)
- **Harness**: `dev/audit/rounds/round13/D12/s1-twin/h73_objective_inventory.py`
- **Executed result** (preserved from prior run): `population_levels=240`, `omitted_entity_fields=3` (`CONF_COMPRESSOR_FREQ_SENSOR`, `CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES`, `CONF_ROOM_TEMPERATURE_ENTITIES`), `perturbed_omitted_entity_fields=0`, `unwitnessable_axes=10`, `unwitnessable_levels=41`, `perturbed_unwitnessable_levels=38`, `unmapped_select_keys=10` (`load1=6.17`, `thread_factor=1.0000`, provisional).
- **Note**: `dev/audit/config/objective.json` is owner-gated.

### `D12-s1-74` (`D12.M1`, high, `P11`, `bug`) — `coordinator.py` top-level `mqtt` import breaks Home Assistant `2026.12.4` without `paho-mqtt`
- **Harness**: `dev/audit/rounds/round13/D12/s1-twin/h74_ha2026_mqtt_import.py`
- **Executed result**:
  - `venv-ci` (simulated missing `paho`): `modules_total=159`, `baseline_failed_modules=11`, `perturbed_failed_modules=0`, `null_control_failed_modules=0`, `mqtt_in_after_deps=1`, `mqtt_in_deps=0`, `paho_in_reqs=0`, `top_level_mqtt_imports=1`, `top_level_after_dep_imports=5` (`load1=6.42`, `thread_factor=1.0000`, provisional).
  - Real `homeassistant==2026.12.4` (Python 3.14, no `paho-mqtt`, `--real`): `baseline_failed_modules=11`, `perturbed_failed_modules=0` (lazy `mqtt`), `null_control_failed_modules=0` (`load1=6.62`, `thread_factor=1.0000`, provisional). Failing modules: `assistant_flow`, `binary_sensor`, `button`, `climate`, `config_flow`, `coordinator`, `datetime`, `diagnostics`, `sensor`, `services`, `switch`.
  - Real `homeassistant==2025.6.0` (Python 3.13, no `paho-mqtt`, `--real`): `baseline_failed_modules=0`, `perturbed_failed_modules=0`, `null_control_failed_modules=0` (`load1=6.64`, `thread_factor=1.0000`, provisional).
- **Root cause**: `coordinator.py:37` executes `from homeassistant.components import mqtt` at module scope solely for a single `try/except` call inside `_async_setup_ecl110_state_subscription()` (`coordinator.py:3251`). `manifest.json` lists `"mqtt"` only in `after_dependencies`, not `dependencies`, and omits `paho-mqtt` from `requirements`. In HA `2026.12.4`, `homeassistant/components/mqtt/__init__.py:38` -> `debug_info.py:15` -> `models.py:13` executes `from paho.mqtt.client import MQTTMessage` at module scope (`paho-mqtt==2.1.0` is an MQTT-only requirement). Sibling top-level `after_dependencies` imports exist for `recorder` in `scenario_offer.py:10-11` and `setup_history.py:13-14` (`recorder` is a system integration whose `SQLAlchemy` dependency is installed with HA core, so they did not fail on clean HA `2026.12.4`). `assistant_flow.py:47,111` already avoids top-level import of optional `ai_task`.

## Non-Findings & Auxiliary Sweeps

- `m1_all_pairs_solve.py` (all 28,425 pairs, 1h/60m + coordinator `_build_data_dict()`/`_forecast_arrays()`): `pairs_total=28425 pairs_done=28425 pairs_failed=0 pairs_coord_failed=0 pairs_refused=1633 pairs_combi_missed=27953 pairs_by_kind={} pairs_by_coord_err={} elapsed_s=3189.93 worker_max_thread_factor=1.6532 thread_factor=1.2962 load1=6.01 swapins=0` (provisional timing/load); exact set equality with `enumerate.py d12-cells --pairs` (`missing=0 extra=0`).
- `m1_all_pairs_solve.py --only-axis combi_tank --fix-combi` (711 pairs): `pairs_total=711 pairs_done=711 pairs_failed=2 pairs_coord_failed=0 pairs_refused=19 pairs_combi_missed=0 elapsed_s=78.70` (baseline subset: `refused=21 combi_missed=472`; the 2 `row_fail` entries are `gm.execute_row`'s `plant_without_a_combi_store` guard on `mixing_valve_mode=none`, where `buffer_is_store=False` and `expected_refusals` refuses both identically to `tank_in_tank`).
- Real Home Assistant `2025.6.0` (floor, Python 3.13, `pycares<5` pinned for upstream `aiodns`): 159/159 imports ok, `tests/ha_floor.py verify-inside tests/ha_floor_names.json` -> `VERIFY tag=2025.6.0 asked=225 wrong=0`, `tests/ha_contract.py --contracts-only` -> `ALL 81 contracts PASSED` + `ALL 4 convention checks PASSED` (`rc=0`), `config_flow`/`options_flow`/`coordinator._build_data_dict()` (178 keys, `mode=auto`).
- Real Home Assistant `2026.12.4` (Python 3.14, with `paho-mqtt==2.1.0` overlay): 159/159 imports ok, `tests/ha_contract.py --contracts-only` -> `ALL 81 contracts PASSED` + `ALL 4 convention checks PASSED` (`rc=0`), `config_flow`/`options_flow`/`coordinator._build_data_dict()` (178 keys, `mode=auto`); `ha_floor_names.json` diff=4 (3 `mqtt` absent without `paho` + `UnsupportedStorageVersionError=True`).
- Prior preserved sweeps (not re-run in continuation): `m1_surfaces_and_levels.py` (`checks_total=57 failures=0`), `m1_all_pairs.py` (`pairs_total=28425 pairs_crashes=0 pairs_non_finite=0 pairs_combi_store_missed_baseline=27953`), `m6_shrink_perturbation.py` (`shrink_cases=11 null_control_moved=0 shrink_crashes=0 unmoved_shrinks=0 dhw_off_leaked_active=1 rich_status=optimal`), `tests/generality_matrix.py` (`--self-test` 43 arms; default 73/73; `--all` 73/73; `--houses` 165 houses / 1,800 accepted / 0 refused / 285 unmet all `slab_shunt`), `tests/ha_floor.py check` (`checked=165 missing=0 unrecorded=0 undecidable=0`), card render & i18n parity (`992` `plant_cells`, `938` card keys, `2,378` backend keys x 6 langs), `C3`/`C4` AppleDouble artefacts absent.

## Unfinished

None (`D12.M1`: `28671/28671`, `D12.M6`: `11/11`). Tool-level residuals (`product_reads.py` observables for 10 axes / 41 levels and `pairs=0` from isolated single-level configs; `1h/60m` pair horizon vs `6h/30m` covering-array horizon) are recorded under `D12-s1-73` and `coverage[D12.M1].evidence`.

## Leads

1. `blueprints/automation/charge_ev_from_grid_headroom.yaml:19`, `notify_on_manual_plan.yaml:22`, `notify_wood_cheaper_window.yaml:24` vs `economy_mode_on_price_peak.yaml:23` (doc copy wording on `_2` suffix for second entry; `unknown`).
2. `custom_components/heatpump_optimizer/config_flow.py` `_select(...)`: 10 select keys not in `product_reads.OPTION_KEYS` / `objective.json` (`unknown`).
3. `custom_components/heatpump_optimizer/heat_energy.py:span_heat` (`D12-s3`): verify `close_span` behavior when `tank_rise_k is None` under known open `D12-s3-03`.
