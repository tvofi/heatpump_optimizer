# Audit Round 13 — D12-s3-twin (`D12.M3`, `D12.M5`)

- **Seat**: `D12-s3-twin` (independent twin of `D12-s3`, model `neon-high`)
- **Dimension**: `D12` (Generalization)
- **Scope**: `[{"files":["**"],"steps":["M3","M5"]}]`
- **Baseline SHA**: `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`
- **Exposure**: none (baseline-only stripped export; no earlier findings, issues, PRs, or paired seat directory read)

## Summary

Five findings (`D12-s3-71` through `D12-s3-75`) were isolated and reproduced with standalone harnesses hooking named production symbols, in-memory perturbations that move every metric, and verified null controls. One known-open finding (`D12-s3-03`) was confirmed to still reproduce and is recorded under `non_findings` rather than re-filed. One cross-dimension lead (`repairs.py:74` multi-entry `ISSUE_DHW` holder wipe) is routed to `D10-s2`.

| ID | Step | Severity | Class | Symbol | Baseline -> Perturbed |
| --- | --- | --- | --- | --- | --- |
| `D12-s3-71` | `D12.M3` | high | `P2` | `thermal_model.probe_install` | `failing_checks`: `9 -> 0` |
| `D12-s3-72` | `D12.M3` | medium | `N-confounded-learner` | `heat_energy.HeatEnergyMeter._fold_dhw_step` | `admitted`: `1 -> 0` (`space_kw=2.0 -> None`, `refusal=blended_duty`) |
| `D12-s3-73` | `D12.M3` | medium | `P2` | `quick_setup.derive` | `leaks`: `2 -> 0` |
| `D12-s3-74` | `D12.M3` | low | `P2` | `boost.BoostState.set` | `lost_first_boost`: `1 -> 0` (`space_boosted_s`: `0 -> 900`, `block_idle_inflated_s`: `1800 -> 0`) |
| `D12-s3-75` | `D12.M3` | low | `P2` | `device_prefill._table_sources` | `misattributed_roles`: `2 -> 0` |

## Findings

### D12-s3-71 (high, `P2`, `D12.M3`) — `probe_install` ignores `freq_control.stands_down_on_off`

- **File**: `custom_components/heatpump_optimizer/thermal_model.py:1531-1537`
- **Mechanism**: `freq_control.stands_down_on_off` and `freq_control.mode_in_force` stand down a stored `freq_control_mode="control"` to `"observe"` whenever `compressor_modulation="on_off"` or legacy `clamp_planned_levels=True`, and `number_restore.async_release_on_off` releases the frequency entity. However `thermal_model.probe_install` checks only `freq_entity and cfg.get(CONF_FREQ_CONTROL_MODE, ...) == "control"`, keeping `"frequency"` in `InstallCapability.writes`. Downstream, `plan_writes_power()` stays `True`, disabling `flow_setpoint_driven()` and `ceiling_probe_install()`, forcing `draw_range.solve_band()` to return `reason="plan_writes_power"` (skipping learned ceiling/floor), tagging `draw_range.Span` as not flow-setpoint-driven (`coordinator.py:7039`), reporting `plan_writes_power=True` in `setup_check.py:494` / `setup_history.py:250`, and reporting `control_connected=True` in `sensor.py:487` on a frequency-only install with zero active write surfaces.
- **Harness**: `dev/audit/rounds/round13/D12/s3-twin/h71_on_off_freq_writes.py` (`rc=0`, `baseline_failing_checks=9`, `perturbed_failing_checks=0`, `null_control_ok=1`, `thread_factor=1.0000`, `load1=2.97`, `swapins=0`).
- **Null control**: `compressor_modulation="modulating"` keeps `mode_in_force == "control"` and `plan_writes_power() is True`.

### D12-s3-72 (medium, `N-confounded-learner`, `D12.M3`) — `_fold_dhw_step` misses `UNSEEN` excursion on delayed counter tick

- **File**: `custom_components/heatpump_optimizer/heat_energy.py:712-724`
- **Mechanism**: On an observed `UNSEEN` mode excursion (`dwell.shares(last_at, at) is None`), line 719 clears `self._dhw_kwh = None`, but line 720 gates `self._unseen |= heat_kwh > last and self.dwell.unseen_within(last_at, at)`. When the heat counter stays flat on the excursion cycle (`10.0 -> 10.0`) and reports the step (`10.0 -> 12.0`) on the following `HEAT` cycle in the same span, `self._unseen` and `self._dhw_seen` both remain `False`. `close_span` falls back to the unobserved plan split `(1.0, 0.0)`, returning `space_kw=2.0`, `refusal=None`, `house=True`, and `ThermalLearning._async_learn_span` calls `_async_learn_house` once (`house_calls=1`). Distinct from known-open `D12-s3-03` (mode-less pump with no tank probe): here a live mode entity is configured and `ModeDwell` explicitly recorded the `UNSEEN` excursion.
- **Harness**: `dev/audit/rounds/round13/D12/s3-twin/h72_unseen_delayed_counter.py` (`rc=0`, `baseline_admitted=1`, `baseline_space_kw=2.0`, `baseline_house_calls=1`, `perturbed_admitted=0`, `perturbed_refusal=blended_duty`, `null_control_refusal=blended_duty`, `thread_factor=0.9966`, `load1=3.12`, `swapins=0`).
- **Null control**: Same-cycle counter increment (`10.0 -> 12.0` during excursion cycle) refuses with `blended_duty` and `house_calls=0`.

### D12-s3-73 (medium, `P2`, `D12.M3`, redispatched `C2`) — `quick_setup.derive` writes wood probes when `wood_buffer_tank=False`

- **File**: `custom_components/heatpump_optimizer/quick_setup.py:337-344`
- **Mechanism**: `_quick_setup_schema` (`config_flow.py:1247-1250`) renders `CONF_WOOD_TANK_TOP_ENTITY` and `CONF_WOOD_TANK_BOTTOM_ENTITY` beside the `FIELD_WOOD_BUFFER_TANK` toggle. `stored_answers()` (`quick_setup.py:177-182`) treats either probe as `FIELD_WOOD_BUFFER_TANK=True`, and `_wood_tank_keys()` (`quick_setup.py:234-235`) clears both probes when switching from `yes` to `no`. Yet `derive()` (`quick_setup.py:340-341`) unconditionally writes both probes even when `FIELD_WOOD_BUFFER_TANK=False`. This is reachable both on the second submit of initial `async_step_quick_setup` (`config_flow.py:3087-3090`, after `proposed_answers` prompts once) and in options `reanswer` (`config_flow.py:3656`) when `current` has no wood tank (`said=False`). Reopening Configure then displays `wood_buffer_tank=True`.
- **Harness**: `dev/audit/rounds/round13/D12/s3-twin/h73_quick_setup_wood_no.py` (`rc=0`, `baseline_leaks=2`, `perturbed_leaks=0`, `null_control_ok=1`, `thread_factor=1.0009`, `load1=2.97`, `swapins=0`).
- **Null control**: `FIELD_WOOD_BUFFER_TANK=True` stores both probes and reads back `True`.

### D12-s3-74 (low, `P2`, `D12.M3`) — `BoostState.set` drops settling tail on post-expiry re-press without `expire()`

- **File**: `custom_components/heatpump_optimizer/boost.py:366-368,406-410,1018`
- **Mechanism**: `boost.apply` and `BoostState.as_dict` call `expire(now)` before inspecting `self.until`/`self.blocked`, but `BoostState.set` and `boost.set_channel` (`boost.py:1018`) do not. When a 15-minute space boost at `T0` expires and is re-pressed at `T0+20m` before `expire()` runs (possible between coordinator ticks, or via service/switch calls), `self.until[CHANNEL_SPACE]` is still populated, `_clear_spent(now)` (`boost.py:258-264`) no-ops, and `self.space_since = now` overwrites the start without calling `settle(old_end, old_since)`, discarding the first boost's 900 s duration and settling tail (`space_settle_until=None`). In the sibling `_set_blocked` branch (`boost.py:366-368`), passing `now` instead of `min(now, old_end)` inflates `space_boosted` with idle post-expiry time (`1800 s` extra on a 15-minute block re-pressed at `T0+45m`).
- **Harness**: `dev/audit/rounds/round13/D12/s3-twin/h74_boost_repress_after_expiry.py` (`rc=0`, `baseline_lost_first_boost=1`, `baseline_space_boosted_s=0`, `baseline_block_idle_inflated_s=1800`, `perturbed_lost_first_boost=0`, `perturbed_space_boosted_s=900`, `perturbed_block_idle_inflated_s=0`, `null_control_space_boosted_s=900`, `thread_factor=1.0008`, `load1=2.97`, `swapins=0`).

### D12-s3-75 (low, `P2`, `D12.M3`) — `device_prefill._table_sources` misattributes unmatched platform on mixed device

- **File**: `custom_components/heatpump_optimizer/device_prefill.py:273-289`
- **Mechanism**: `resolve()` requires every signature group of a platform table to match before emitting roles, but `_table_sources()` iterates over all tabled platforms present in `records` in alphabetical order without verifying whose signature matched (noted inline as `#4381`, not in the round-13 known-open list). On a mixed device where `tuya_heat_pump` matched its full signature and one non-signature `tuya_local` entity is also present, `tuya_local` overwrites `source` for 2 roles (`heat_pump_return_temp_entity`, `outdoor_temp_entity`) and `disclaimer()["matched_sources"]` reports `"tuya_heat_pump, tuya_local"` instead of `"tuya_heat_pump"`.
- **Harness**: `dev/audit/rounds/round13/D12/s3-twin/h75_mixed_platform_source.py` (`rc=0`, `baseline_misattributed_roles=2`, `baseline_matched_sources="tuya_heat_pump, tuya_local"`, `perturbed_misattributed_roles=0`, `perturbed_matched_sources="tuya_heat_pump"`, `null_matched_sources="tuya_heat_pump"`, `thread_factor=1.0001`, `load1=2.97`, `swapins=0`).

## Non-findings (checked and held)

- **Known open `D12-s3-03` still reproduces**: On a mode-less counter-metered pump with no tank probe (`m5_null_control.py`), `close_span` returns `space_kw=3.0, unplanned_charge=False, house=True`. Not re-reported.
- **M5 coordinator and golden null controls**: All 6 `tests/golden.py:coordinator_scenarios()` (including `coord_all_features`) and all 4 richest golden `SCENARIOS` (`everything_on`, `wood_coil`, `wood_two_tank_smart_write`, `direct_flow_carnot`) pass invariants (`m5_null_control.py`: `coord_scenarios_passed=6`, `golden_scenarios_passed=4`).
- **`C1`/`C3` (`prefill_offer.py`)**: Empty devices return `0`, single fallback role returns `1` under `QUALIFYING_MINIMUM=1` and `0` under `minimum=2`, and tabled `tuya_heat_pump` returns `1` (`m5_null_control.py`: `c3_ok=1`).
- **`C4` (`quick_setup.py` null roundtrip)**: Untouched `reanswer` returns `None`, and editing DHW preserves refined `buffer_tank_volume=750.0` (`m5_null_control.py`: `c4_ok=1`).
- **`C5` (`repairs.py`)**: `async_create_fix_flow` routing, `CombiStoreRepairFlow` invalid/uniform paths, and `ScenarioExternalOfferRepairFlow` bad-factor guard pass (`m5_null_control.py`: `c5_routing_combi_ok=1`). `DhwSetpointRepairFlow` confirmation text explicitly names `°C` (`strings.json:2962-2963`), so displaying °C `target` is not a unit-omission bug.
- **`thermal_model.learner_unmetered` switch-alone behavior**: Intentional per `#4588` (`thermal_model.py:1719`).
- **Kelvin/°F `modbus_prefill` suggestions**: `config_flow._prefill_fits` rejects values outside widget bounds (`dhw_setpoint` 40–65 °C, `dhw_legionella_temperature` 55–70 °C, `dhw_min_temperature` 35–55 °C), preventing out-of-range suggestions from entering the form.
- **`D12-s3-71`..`75` null controls**: Modulating frequency control, same-cycle `UNSEEN` tick, `wood_buffer_tank=True`, calling `expire()` before boost re-press, and single-platform `tuya_heat_pump` all hold.

## Leads (outside D12-s3)

- **`D10-s2`** — `custom_components/heatpump_optimizer/repairs.py:74` (`DhwSetpointRepairFlow.async_step_confirm`): calls `clear_issue(self.hass, ISSUE_DHW)` with `entry_id=None` while `setpoint_check.py:211` registers `ISSUE_DHW` with `entry_id=entry_id` and omits `entry_id` from `data` (`setpoint_check.py:204`). Fixing one entry clears every other entry's holder in `issues.py:104-105` (reproduced in `m5_null_control.py`: `holders_before=['entry_a', 'entry_b']`, `holders_after=[]`).

## Coverage & Generality Ledger

- **Enumerators**: `python3 -I tools/audit/enumerate.py d12-cells --pairs` (`universe=28671`: 240 single levels, 28,425 two-axis pairs, 6 surfaces) and `check_scopes.py --population` (`LEVELS: 240`, `PAIRS: 28425`, `NO-READ AXES: 0`).
- **Generality validation**: `PYTHONPATH=tests/hastub python3 -I tools/audit/product_reads.py generality --ledger dev/audit/rounds/round13/D12/s3-twin/generality.tsv --repo . --jobs 1 --pairs-out /tmp/d12_s3_pairs_witnessed.tsv` exited `0` with `RESULT read=generality universe=28671 examined=84 levels=84 pairs=0 reached-only=5`.
- The 5 `reached-only` rows are all five `layout=*` levels because `ThermalParameters.from_config` derives `topology_layout` from valve/tank keys rather than echoing `CONF_TOPOLOGY_LAYOUT`; they are listed under `not_reached` rather than counted as `examined`.
- **Redispatched items**: `C1` (`D12.M3`, `prefill_offer.py`): examined; `C2` (`D12.M3`, `quick_setup.py`): examined (`D12-s3-73`); `C3` (`D12.M5`, `prefill_offer.py`): examined; `C4` (`D12.M5`, `quick_setup.py`): examined; `C5` (`D12.M5`, `repairs.py`): examined; `C6` (`D12.M3`, prior unarchived s3 delta): examined; `C7` (`D12.M5`, prior unarchived s3 delta): examined.
- **Unfinished**: `D12.M3` leaves 156 single levels (including 5 `layout=*` reached-only), 28,425 two-axis pairs, and 6 surfaces (5 blueprints + card) unreached; `D12.M5` ran null control on the 6 coordinator scenarios and 4 richest golden scenarios rather than the 28,671-cell matrix.

## Harnesses & Scripts

- `dev/audit/rounds/round13/D12/s3-twin/h71_on_off_freq_writes.py` (`rc=0`)
- `dev/audit/rounds/round13/D12/s3-twin/h72_unseen_delayed_counter.py` (`rc=0`)
- `dev/audit/rounds/round13/D12/s3-twin/h73_quick_setup_wood_no.py` (`rc=0`)
- `dev/audit/rounds/round13/D12/s3-twin/h74_boost_repress_after_expiry.py` (`rc=0`)
- `dev/audit/rounds/round13/D12/s3-twin/h75_mixed_platform_source.py` (`rc=0`)
- `dev/audit/rounds/round13/D12/s3-twin/m5_null_control.py` (`rc=0`)
- `dev/audit/rounds/round13/D12/s3-twin/d12_s3_ledger.py` (`rc=0`)
- `dev/audit/rounds/round13/D12/s3-twin/generality.tsv` (89 rows; 84 witnessed, 5 reached-only)
