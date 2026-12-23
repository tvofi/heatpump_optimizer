Aligns feature gating, weather curves, heat-loss basis earning, and sensor advisor candidates with the configured plant (`R12-SEAM-plant-shape`, `ADR-R12-004`).

Closes #4588
Closes #4445
Closes #4433
Closes #4431
Closes #4671
Closes #4716
Closes #4585

Summary of changes:
- **#4588 (`D12-k3-2`)**: `InstallCapability.can_duty_cycle` returns `False` whenever `"switch" in self.writes` without a frequency entity or sensor, matching switch+setpoint (monotone in write surfaces); `compressor_modulation=modulating` still opts out.
- **#4445 (`D17-k1-E4`)**: `CONF_UPPER_FLOOR_HEAT_LOSS` and `CONF_LOWER_FLOOR_HEAT_LOSS` join `TWO_ZONE_FIELDS`, so saving either with Automatic turns two-zone on (`presets.derive` only emits them when `preset.two_zone` is True). Updated `dev/audit/config/supported_installs.json` `two_zone` axis to match `two_zone_from_config` (`docs/setup.md` generated block stays identical).
- **#4433 (`D17-k1-B1`)**: Added `thermal_model.dhw_windows_save_updates` beside `dhw_enabled_from_config` (evaluating `dhw_enabled_from_config` without the stored flag) and called it from `async_step_modbus_prefill` (`explicit=True`) and `_hot_water_finish` (changed non-default windows); simplified `_omit_unstored_defaults` to drop untouched DHW presence-pair defaults whenever `not dhw_enabled_from_config(current)`.
- **#4431 (`D17-k1-A1`)**: `ThermalModel.flow_target_for_indoor` reuses `ThermalParameters.house_heat_loss_base` on the direct branch, so one-zone direct curves read `house_heat_loss_coefficient` while two-zone curves keep the zone sum.
- **#4671 (`D2-k3-15`)**: Added `InstallCapability.heat_estimated` and `metered_heat_basis` (computed in `_install_estimates`, keeping `probe_install` CC at 12). Both `heat_loss_basis` and `coordinator._async_earn_heat_basis` use `metered_heat_basis`, so an estimated thermal-power entity does not earn `measured_heat` or void metered evidence, while a metered heat entity with an estimated power entity, a heat counter, or flow heat still does.
- **#4716 (`D3-k1-5`)**: Added `tests/features.py` checks pinning absent and empty `CONF_HOLIDAY_DHW_WINDOWS` to `None` and everyday `windows_in_force` on a holiday date.
- **#4585 (`D12-k1-1`)**: Extracted `topology._advisor_candidates` (keeping `rank_sensor_advisor` CC at 10) to keep `CONF_LOWER_FLOOR_TEMP_ENTITY` only when `params.two_zone_enabled` and `CONF_DHW_TEMP_ENTITY` only when `dhw_enabled_from_config` holds with `CONF_DHW_TEMP_ENTITY` excluded (empty string cannot self-enable). `CONF_BUFFER_TANK_TEMP_ENTITY` stays admitted because `describe_setup` sets `"buffer_tank": True` on every plant (`topology.py`), `coordinator.py` learns `buffer_cooling_rate` when non-throttling, and `tests/features_surface.py` pins both `is_store=False` and `is_store=True` advisor labels.

Design notes (`ADR-R12-004` alternatives):
- **#4433**: An `options`-key provenance predicate alone was rejected because (1) `quick_setup.stored_answers` reads `current.get(CONF_DHW_ENABLED)` so an unrelated Configure save would silently turn DHW back off; (2) saving `dhw_windows` after `apply_topology(dhw=False)` (which stores `dhw_enabled=False` in `options`) would stay stuck off; (3) callers passing `{**entry.data, **entry.options}` would disagree with the coordinator; and (4) keeping a pump-read window equal to `data`'s default would stay off. Keeping `dhw_windows_save_updates` inside `thermal_model.py` keeps one owner for `dhw_enabled` (matching `_building_wood_flag` precedent).
- **#4585**: Gating `buffer_tank_temp_entity` was rejected because `describe_setup` models `buffer_tank` on every plant and `tests/features_surface.py` pins `buffer_tank_temp_entity` in `rank_sensor_advisor` for both `is_store=False` and `is_store=True`.

## Head

`d02b4b22083da83c6adda1ed562fe92393f36022`: `origin/main` `7aaeca63f4` merged into `190e4f21ed4a4f37ea4b823fe99d879a08f3dfbe` with the merge drivers; no conflict was resolved by hand.

Before that merge: `190e4f21ed4a4f37ea4b823fe99d879a08f3dfbe` (base `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`, `v11.0.0`; feature commit `1e15e4d4bfe251cfcae0cbf744f8698db5ff8b36`, plus stale `tests/mutation_ledger/` pin cleanup in `190e4f21ed4a4f37ea4b823fe99d879a08f3dfbe`).

## Mutation proof

`mutant_run.py --probe --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7...HEAD`:

- `PROOF custom_components/heatpump_optimizer/thermal_model.py:1444 LINE_REVERT: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/config_flow.py:4037 LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit`

Hand/in-memory reverts of the remaining sites (each verified red against its new check, green on head):

- `#4716` `thermal_model.py:_holiday_dhw_windows` (`GUARD_OFF`): `dhw_holiday_windows=[] -> in_force=[]` (was `None -> everyday`).
- `#4445` `thermal_model.py:TWO_ZONE_FIELDS` (drop heat-loss keys): `two_zone_from_config` returns `False` for both `upper_floor_heat_loss` and `lower_floor_heat_loss` (was `True`).
- `#4431` `thermal_model.py:ThermalModel.flow_target_for_indoor` (drop `house_heat_loss_base`): `hi - lo = 0.0 K` (was `> 10 K`).
- `#4671` `thermal_model.py:heat_loss_basis` (use `cap.measured_heat`): `pump_estimate` earns `measured_heat` (was `metered`).
- `#4671` `coordinator.py:_async_earn_heat_basis` (use `cap.measured_heat`): `earns_basis` returns `True` for `pump_estimate` (was `False`).
- `#4585` `topology.py:_advisor_candidates` (unfiltered raw list): `lower_floor_temp_entity` and `dhw_temp_entity` return on one-zone no-DHW plant.

## Null control

- `tests/features_inputs.py`, `tests/config_flow_steps.py`, `tests/features_surface.py`, `tests/features_dhw.py`, `tests/features_model.py`, `tests/assistant.py`, `tests/guard_pins.py`, `tests/class_ratchet.py`: all passed.
- Golden diff against cached `origin/main` baseline (`57` fixtures): `50` fixtures byte-identical (`config_flow` and 49 scenarios including `winter_single_no_dhw`, `winter_two_zone_dhw`, `winter_two_zone_no_dhw`, `shoulder_two_zone`, `wood_two_tank`, `wood_two_tank_smart_write`, `valve_upper_direct_slab`). Only the `6` `coord_*` fixtures (`sensor_advisor.candidates` phantom rows dropped, 2 leaves each) and `direct_flow_carnot` (turns two-zone on under `#4445` to match its docstring "two 0.2 kW/K zones") moved; all `7` are claimed in `tests/golden/claimed_drift.txt` (`# may-drift: direct_flow_carnot` suspended for this release).
- `direct_flow_carnot` curve tuple in `tests/features.py` (`_tz_unchanged`) stays bit-for-bit `(30.142857142857146, 35.85714285714286, 41.57142857142857)`.
- `D12-k1` card null control: `two_zone_nosensor:zone2=±2.83 °C` preserved; `card_throws=0`.
- `D17-k1 A` null control: `valve_branch_delta=34.14 K` unchanged at both ends.
- `D12-k3` null control: `null_all_features_cold=0`, `null_all_features_mild=0` at both ends.

## Figures

- `D12-k1` (`advisor.py`): `phantom_rows=10` -> `phantom_rows=0`
- `D12-k1` (`states.py` + `card_cells.mjs`): `bp_fail=0`, `card_fail=0` (baseline 9), `advisor_phantom_rows=0` (baseline 18), `advisor_phantom_rows_with_reading=0`, `card_throws=0`
- `D12-k3` (`k3_A_switch_submin.py`): `switch_only_cold` `2` (`0.155 kWh`) -> `0` (`0.000 kWh`); `switch_only_mild` `4` (`0.835 kWh`) -> `0` (`0.000 kWh`); `climate_switch_only_cold` `2` (`0.155 kWh`) -> `0` (`0.000 kWh`); `climate_switch_only_mild` `4` (`0.835 kWh`) -> `0` (`0.000 kWh`)
- `D17-k1 E` (`zone_auto.py`): `not_turned_on=2` (of 5) -> `not_turned_on=0` (of 5)
- `D17-k1 B` (`b1_prefill_dhw_windows.py`): `dhw_planned=0` -> `1`; `hot_water_page_dhw_planned=0` -> `1`; `windows_saved=1` both
- `D17-k1 A` (`flow_curve_one_zone.py`): `curve_delta=0.00 K` (`curve_hl060=25.63 C`, `plan_keys_hl060=0`) -> `curve_delta=13.88 K` (`curve_hl060=39.51 C`, `plan_keys_hl060=7`)
- `D2-k3` (`power_estimate.py`): `pump_estimate` and `pump_estimate_auto_named`: `earned_basis=measured_heat`, `metered_evidence_voided=True`, `scale_samples_after_earn=0` -> `earned_basis=metered`, `metered_evidence_voided=False`, `scale_samples_after_earn=500`; `metered` and `power_estimate` unchanged (`measured_heat`, `True`, `0`)
- `D3-k1` (`thermal_model_168_GUARD_OFF.py`): `orig` `holiday_windows_field=None`, `in_force_holiday=[(6.0, 8.5), (17.0, 22.0)]`, `dhw_kwh=5.3254`, `dhw_min_0600_0830=45.860 degC`; `mutant` `[]`, `[]`, `2.1000`, `30.512 degC`; `null` identical to `orig`
- `python3 tests/structure.py`: `class_excess_loc 16437 -> 16436 (-1)`, `module_excess_loc 21584 -> 21582 (-2)`, `functions_cc_over_15 25 <= 25` (`probe_install` CC `16 -> 12`, `rank_sensor_advisor` CC `17 -> 10`); recorded with `python3 tests/structure.py --record`
- `python3 tools/audit/archscore/score.py --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7`: `Architecture score: dS +0.0000 NULL`
- Scoped tests passed: `tests/features_inputs.py` (167/167), `tests/config_flow_steps.py` (1048/1048), `tests/features_surface.py` (842/842), `tests/features_dhw.py` (29/29), `tests/features_model.py` (323/323), `tests/assistant.py` (174/174), `tests/guard_pins.py` (606/606), `tests/class_ratchet.py` (14 classes, 0 failed), `tests/env_drift.py --claims-only` (ok), `tools/audit/enumerate.py d12-installs --markdown` (`docs/setup.md` identical)
- `GATE_SCOPE=auto` selected 38 scripts (6 skipped) via `tests/closure.py select`.

## Unpinned sites

- `custom_components/heatpump_optimizer/config_flow.py:4009 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:1256 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:1256 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:1228 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:1228 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:1231 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:1233 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:1388 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:1388 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:1444 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:1458 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:1488 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:1491 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:1491 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:1503 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:1635 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:1640 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:1690 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:1692 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:1702 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:1702 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/topology.py:1623 RETURN_DEL`: pinned by mutation-autofix

## Red checks

- `tests / mutation` at 190e4f21ed4a: red by construction on the 22 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push. (8 stale `tests/mutation_ledger/` pins cleared in `190e4f21ed4a4f37ea4b823fe99d879a08f3dfbe`; `ci_predict.py` now reports 0 predicted reds.)
- Note on local timeouts: full `tests/entities.py`, `tests/features.py`, `tests/doc_claims.py`, and `tests/env_drift.py --all` hit the 600s command timeout on the shared VM (`load1=7-10`). Before timeout, `tests/entities.py` flagged `dhw_enabled` P2 disposition (`thermal_model.py::dhw_windows_save_updates` added, stale `config_flow.py::_omit_unstored_defaults` removed — fixed in commit), and `tests/doc_claims.py` flagged `dev/audit/config/supported_installs.json` `two_zone` axis (fixed in commit; `d12-installs --markdown` matches `docs/setup.md` identically). The 57 goldens were diffed directly against the cached baseline JSON (`50` byte-identical, `7` claimed). All remaining checks run on CI.

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
