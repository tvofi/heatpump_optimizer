# D12-s2-twin Report (Round 13)

- Baseline SHA: `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`
- Model: `neon-high`
- Scope: `D12-s2` (`D12.M2`, `D12.M4`)
- Findings range: `D12-s2-71`..`D12-s2-78` (8 findings; `D12-s2-71`..`99` allocated)
- Exposure: none (no earlier-round findings, partner directory, issues, or PRs read)

## Method and Coverage

### D12.M2 — Installation axes
- Enumerator: `python3 -I tools/audit/enumerate.py d12-cells --cells`
- Universe: `246` (`240` levels + `6` surfaces)
- Examined: `244` (`238` runnable levels + `6` surfaces)
- Not reached (per-cell obstacle): `level ha_version_floor=2025.6.0` (no runnable Home Assistant 2025.6.0 installation in prepared offline `venv-ci` environment; `homeassistant` absent; pip installs skipped), `level ha_version_typed=2026.12.4` (no runnable Home Assistant 2026.12.4 installation in prepared offline `venv-ci` environment; typing-only venv lacks runtime dependency `aiozoneinfo`: `ModuleNotFoundError`; pip installs skipped).
- Redispatched: `C1` examined, `C2` examined, `C3` examined, `C9` examined.
- Generality ledger (`generality.tsv`): `199/199` stub-observable levels witnessed via `python3 -I tools/audit/product_reads.py generality --ledger <shard> --repo . --jobs 1` across 5 shards (`gen_s1_opts.py`: `54/54`, `gen_s2_prof.py`: `13/13`, `gen_s3_conf1.py`: `44/44`, `gen_s4_conf2.py`: `44/44`, `gen_s5_conf3.py`: `44/44`; all exit `0`, `reached-only=0`). The 39 remaining runnable levels lack stub observables in `product_reads.py` and were executed directly in `probe_levels.py`, `probe_units_equiv.py`, and `probe_flows.py`.

### D12.M4 — Usable and non-regressing
- Enumerator: `python3 -I tools/audit/enumerate.py d12-cells --pairs`
- Universe: `28671` (`240` levels + `28425` pairs + `6` surfaces)
- Examined: `28192` (`238` levels + `6` surfaces + `2887` prior-measured core cross-axis pairs + `25061` newly executed remaining non-HA pairs; `0` runnable non-HA cells remain)
- Per-cell record: `pair_results.jsonl.gz` (`28671` JSONL lines, `0` duplicates, `0` missing: `3131` `prior_measured`, `25061` `ok`, `0` `fail`, `479` `obstacle`) produced by resumable driver `pair_driver.py` (`--workers 2`, `679.5 s`, final snapshot in `PROGRESS.txt`).
- Full solves (retained from prior run, not re-run): all `106` runnable non-CONF levels (`probe_levels.py --only-non-conf --solve` batches `0:53` and `53:108`, `fails=0`) plus `43` targeted high-risk interaction pairs (`probe_pairs.py --only-solve-matrix`, `0` crashes, `0` NaN, `0` invented hardware).
- Not reached (per-cell obstacles in `pair_results.jsonl.gz`): `479` HA-version cells (`ha_version_floor=2025.6.0`: `1` level + `239` pairs including `ha_version_floor x ha_version_typed` = `240` cells, absent from prepared offline `venv-ci`; `ha_version_typed=2026.12.4`: `1` level + `238` non-floor pairs = `239` cells, typing-only venv lacks runtime dependency `aiozoneinfo` -> `ModuleNotFoundError`; pip installs skipped).
- Redispatched: `C4` examined, `C5` examined, `C6` not_reached (baseline `hacs.json` now `2025.6.0`), `C7` not_reached (baseline `tests/requirements-typing.txt` now `2026.12.4`, typing-only venv fails import on `aiozoneinfo`), `C8` not_reached (tibber/open_meteo half closed; HA-install half remains), `C10` examined.

Known open `D12-s3-03` (`custom_components/heatpump_optimizer/heat_energy.py`) was not re-reported.

## Findings

1. **D12-s2-71** (`D12.M2`, `medium`, `bug`, `N-dead-input`) — `coordinator.py`
   `_audit_price_units` raises `price_unit_price`, `price_unit_export`, and `price_unit_grid_fee` Repairs warnings for inactive slots when `price_source=tibber`, `pv_enabled=False`, and `grid_fee_mode=none` (and `config_flow.py:2855-2857` keeps `price_entity` across Reconfigure), while `_pv_config`/`_pv_export_price` reads live `pv_export_price_entity` (`9.9`) when `pv_enabled=False`.
   - Harness: `h71_inactive_price_slots.py` (`audit_calls=1`, `inactive_issues=3 -> 0`, `pv_export_when_off=9.9 -> 0.1`, active control `3`, `thread_factor=1.001`, `load1=9.99`).

2. **D12-s2-72** (`D12.M2`, `medium`, `bug`, `N-dead-input`) — `inputs.py`, `coordinator.py`
   Optional entity slots for disabled features/absent hardware (`dhw_inlet_entity`, `dhw_temp_entity`, `buffer_room_temp_entity`, `wood_tank_top_entity`, `wood_tank_bottom_entity`, `lower_floor_temp_entity`, `compressor_freq_entity`) still record `missing_entity` in `input_problems`, contradicting `inputs.py:1546` and `strings.json:277`. Four comparable control slots (`mixing_valve_write_entity`, `pv_production_entity`, `hybrid_source_cost_entity`, `grid_fee_entity`) stay silent.
   - Harness: `h72_disabled_entity_reads.py` (`record_secondary_calls=1`, `disabled_slot_problems=7 -> 0`, `silent_control_slots=4`, `thread_factor=1.000`, `load1=9.99`).

3. **D12-s2-73** (`D12.M2`, `medium`, `bug`, `new`) — `inputs.py`
   `inputs.record_secondary` (`inputs.py:1557`) checks `config.compressor_freq_sensor or config.compressor_freq_entity` under key `CONF_COMPRESSOR_FREQ_ENTITY`. When both are set, a healthy `compressor_freq_sensor` hides a missing writable `compressor_freq_entity`, and a missing `compressor_freq_sensor` is blamed on `compressor_freq_entity`.
   - Harness: `h73_freq_sensor_shadow.py` (`record_secondary_calls=1`, `missed_ctrl_problem=1`, `pert_ctrl_problem=1`, `mislabeled_sensor_problem=1`, `thread_factor=1.000`, `load1=9.99`).

4. **D12-s2-74** (`D12.M4`, `medium`, `bug`, `N-partial-payload-parse`) — `price_model.py`
   `prices_from_tibber_payload` inspects only `homes[0]` (returning `0` rows when `homes[0]` has `currentSubscription=None` and `homes[1]` has `192` valid rows) and raises uncaught `AttributeError` on null intermediate JSON containers (`{"data": null}`, `{"data": {"viewer": null}}`, `{"data": {"viewer": {"homes": [null]}}}`). Single-home `currentSubscription=None -> []` (pinned in `tests/features.py:59883`) is preserved and not challenged.
   - Harness: `h74_tibber_multihome_null.py` (`tibber_parser_calls=6`, `multihome_rows_home0_empty=0`, `multihome_rows_reordered=192`, `single_home_control_rows=192`, `null_container_attr_errors=3`, `thread_factor=0.997`, `load1=9.86`).

5. **D12-s2-75** (`D12.M4`, `medium`, `bug`, `P1`) — `coordinator.py`
   `_solar_location` returns non-finite (`NaN`) and out-of-range (`999.0`) values from `solar_location`—making `OpenMeteoSolar.matches` return `False` every cycle and sending `6` HTTP GETs across `3` 1-minute cycles inside the 20-minute throttle window instead of `2`—and raises uncaught `ValueError` on non-numeric `hass.config.latitude`.
   - Harness: `h75_open_meteo_coords.py` (`solar_location_calls=3`, `nan_gets_in_3_cycles=6`, `valid_gets_in_3_cycles=2`, `out_of_range_sent_lat=999.00 deg`, `malformed_hass_lat_value_error=1`, `thread_factor=1.000`, `load1=9.95`).

6. **D12-s2-76** (`D12.M2`, `low`, `bug`, `new` — instrument defect) — `dev/audit/config/objective.json`
   `objective.json` omits 3 optional entity-selector axes offered in `config_flow.py` (`CONF_COMPRESSOR_FREQ_SENSOR`, `CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES`, `CONF_ROOM_TEMPERATURE_ENTITIES`), leaving `enumerate.py d12-cells` short by `6` levels (`240` vs `246`) and omitting their pairs.
   - Harness: `h76_population_enum_gap.py` (`population_axes_calls=1`, `missing_entity_axes=3`, `baseline_levels=240`, `perturbed_levels=246`, `thread_factor=1.000`, `load1=9.95`).

7. **D12-s2-77** (`D12.M4`, `low`, `bug`, `N-table-value`) — `blueprints/automation/economy_mode_on_price_peak.yaml`
   `price_high` and `price_back_down` cap at `max: 10`, blocking `13` of `20` currencies in `currency._UNITS_PER_SEK` (`ARS`, `CLP`, `COP`, `HUF`, `IDR`, `ISK`, `JPY`, `KRW`, `KZT`, `NGN`, `PKR`, `RSD`, `VND`) at a `1.0 SEK/kWh`-equivalent threshold.
   - Harness: `h77_blueprint_currency_cap.py` (`money_scale_calls=45`, `currencies_checked=20`, `blocked_currencies=13`, `perturbed_blocked=0`, `control_sek_eur_blocked=0`, `thread_factor=0.999`, `load1=9.57`).

8. **D12-s2-78** (`D12.M4`, `medium`, `bug`, `N-dead-input`) — `setpoint_check.py`
   `setpoint_check._dhw` (lines 193-198) omits `bool(params.dhw_enabled)`—unlike sibling checks `_dhw_start` (line 137) and `_dhw_maximum` (line 229)—raising a fixable `dhw_setpoint_below_disinfection` Repairs issue (wired to `DhwSetpointRepairFlow` -> `write_setpoint` in `repairs.py:72-73`) even when `dhw_enabled=False`. Surfaced across `230` of `236` `CONF_DHW_SETPOINT_ENTITY=present` pairs in the full `25061`-pair sweep.
   - Harness: `h78_dhw_setpoint_when_off.py` (`dhw_calls=1`, `dhw_off_issues=1`, `dhw_off_fixable=1`, `gated_dhw_off_issues=0`, `sibling_off_issues=0`, `dhw_on_control_issues=1`, `sibling_on_control_issues=2`, `thread_factor=1.000`, `load1=9.08`).

## Non-Findings (Executed and Held)

- `probe_levels.py`: `372` runs (all `238` runnable levels + `unavailable`/`missing` entity states for all `66` `CONF_*` axes) through coordinator init, input read, feed fetch, forecast arrays, data dict, and all `6` `PLATFORM_LIST` platforms: `fails=0`, `thread_factor=1.000`.
- `probe_levels.py --only-non-conf --solve` (`0:53` and `53:108`): all `106` runnable non-CONF levels completed with `fails=0` (`103` `optimal`, `3` expected `not_run` for `boost`/`comfort`/`off`; `house_size=min/default/max` verified physically: `0.0 / 1.15 / 5.0 kW` mean power, cost `0.0 / 17.44 / 93.0`).
- `probe_feeds.py`: `25` `tibber`/`open_meteo` end-to-end cases with an `aiohttp` session double: `hard_fails=0`, both feeds solve `status=optimal` with `84` entities and `0` read errors.
- `probe_stale_slots.py` (`async_setup_entry`): `18/18` distinct installations set up cleanly (`setup_fails=0`).
- `probe_units_equiv.py`: `108/108` unit equivalence checks across all power, flow, temperature (including delta-K), and energy units passed (`mismatches=0`); zero raw `float(state.state)` reads exist in the package.
- `probe_flows.py`: `775/775` options-flow page renders across `25` setups (`SEK`/`JPY`/`VND`, ranges, layouts, combi tanks, feeds, `NaN` location) passed (`flow_fails=0`).
- `probe_card.mjs`: `21/21` Node card renders (empty, minimal no-DHW/no-solar, `dhw_off`, `dhw_only`, `two_zone+solar`, unavailable, setup states, `qaTopologies`, all 5 layouts, all 6 languages) passed (`card_fails=0`).
- `probe_pairs.py`: `2887/2887` core cross-axis pairs completed with `0` crashes, `0` NaN, `0` invented hardware (`75` `two_zone_mode=on` pairs emitted expected `lower_floor_modelled` notice); `43/43` targeted high-risk pairs completed full solves cleanly (`valve_write_target=flow` on single-zone refused by name).
- `pair_driver.py` (`pair_results.jsonl.gz`, `PROGRESS.txt`): all `25061` remaining non-HA pairs (`unit/lang x (core+unit/lang)=2489`, `CONF x (core+unit/lang)=13992`, `CONF x CONF=8580`) completed with `0` hard failures (crashes, NaN, invented hardware, unit mismatches, empty `describe_setup`), `1` expected refusal (`CONF_PRICE_ENTITY=absent & price_source=entity` -> `UpdateFailed`), `159` expected `lower_floor_modelled` issue cells (`1` overlapping `dhw_setpoint_below_disinfection`), `236` `dhw_setpoint_below_disinfection` cells (`230` with `dhw_enabled=False` -> `D12-s2-78`), `236` `dhw_inlet_entity:implausible` cells (synthetic `48.0 C` fixture while `dhw_enabled=False`, corroborating `D12-s2-72`), and `236` `heat_pump_mode_entity:unknown_value` cells (select double lacked `options` attribute; safe ambiguity handling in `pump_mode.validator_for`). All `28671` universe items have one record each (`0` duplicates, `0` missing).
- Sharded `product_reads.py generality --jobs 1`: `199/199` stub-observable levels witnessed (`reached-only=0`, all 5 shards exit `0`).
- Blueprint cross-check: entity ids, attributes, services, and event names in all 5 blueprints match `sensor.py`, `binary_sensor.py`, and `notifier.py`; all 6 translation JSON files parse with identical top-level keys.
- `room_temperature_entities` converts `68.0 °F` to `average=20.0 °C` and drops unavailable entries cleanly.

## Leads (Outside Scope)

- `D9-s1` (`optimizer.py`, `HeatPumpOptimizerCoordinator._async_update_data`): provisional wall timings show `mixing_valve_mode=manual/smart_read/smart_write` solves take `41–58 s` at `load1=3.84` (up to `93–203 s` at `load1=9.1`) vs `2.11 s` with `mixing_valve_mode=none`—even for `valve_write_target=flow` on single-zone where the write is refused (`164.97 s`).
- `D1-s2` (`open_meteo.py:544`, `overlay_humidity_snow`): preserves `NaN` in `humidity[i]` instead of clamping or skipping.
- `D1-s2` (`config_flow.py:444`, `validate_tibber_token`): `'errors' not in data` lacks an `isinstance(data, dict)` guard.
- `D1-s2` (`scenario_offer.py:457,474`, `_collect_stat_targets`): reads `cfg.price_entity` and `cfg.grid_fee_entity` for recorder stats without checking `price_source` or `grid_fee.reads_entity(cfg)`.

## Unfinished

- `D12.M2`: `ha_version_floor=2025.6.0` (absent) and `ha_version_typed=2026.12.4` (typing-only venv lacks runtime dependency `aiozoneinfo`: `ModuleNotFoundError`) cannot run in the prepared offline environment (pip installs skipped).
- `D12.M4`: same two HA-version installs across `479` cells (`2` levels + `477` pairs: `240` `ha_version_floor`, `239` `ha_version_typed`-only), each recorded individually in `pair_results.jsonl.gz`. Zero runnable non-HA pairs remain.
