# Audit Round 13 — D12-s3-twin (`D12.M3`, `D12.M5`) — Full Coverage Continuation

- **Seat**: `D12-s3-twin` (independent twin of `D12-s3`, model `neon-high`)
- **Dimension**: `D12` (Generalization)
- **Scope**: `[{"files":["**"],"steps":["M3","M5"]}]`
- **Baseline SHA**: `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`
- **Exposure**: none (baseline-only stripped export; no earlier findings, issues, PRs, or paired seat directory read)

## Summary

All six findings (`D12-s3-71` through `D12-s3-75` preserved verbatim from the initial pass, plus new instrument finding `D12-s3-76`) are backed by standalone harnesses hooking named production symbols, in-memory perturbations that move every metric, and verified null controls. One known-open finding (`D12-s3-03`) was confirmed to still reproduce and is recorded under `non_findings` rather than re-filed. Two cross-dimension leads are routed (`D10-s2`: `repairs.py:74` multi-entry `ISSUE_DHW` holder wipe; `D5-s1`: blueprint multi-entry entity-id wording).

| ID | Step | Severity | Class | Symbol | Baseline -> Perturbed |
| --- | --- | --- | --- | --- | --- |
| `D12-s3-71` | `D12.M3` | high | `P2` | `thermal_model.probe_install` | `failing_checks`: `9 -> 0` |
| `D12-s3-72` | `D12.M3` | medium | `N-confounded-learner` | `heat_energy.HeatEnergyMeter._fold_dhw_step` | `admitted`: `1 -> 0` (`space_kw=2.0 -> None`, `refusal=blended_duty`) |
| `D12-s3-73` | `D12.M3` | medium | `P2` | `quick_setup.derive` | `leaks`: `2 -> 0` |
| `D12-s3-74` | `D12.M3` | low | `P2` | `boost.BoostState.set` | `lost_first_boost`: `1 -> 0` (`space_boosted_s`: `0 -> 900`, `block_idle_inflated_s`: `1800 -> 0`) |
| `D12-s3-75` | `D12.M3` | low | `P2` | `device_prefill._table_sources` | `misattributed_roles`: `2 -> 0` |
| `D12-s3-76` | `D12.M3` | low | `new` | `product_reads.switch_of` | `reached_only`: `1 -> 0` (`levels_witnessed`: `0 -> 1`) |

## Findings

### D12-s3-71 (high, `P2`, `D12.M3`) — `probe_install` ignores `freq_control.stands_down_on_off`

- **File**: `custom_components/heatpump_optimizer/thermal_model.py:1531-1537`
- **Mechanism**: `freq_control.stands_down_on_off` and `freq_control.mode_in_force` stand down a stored `freq_control_mode="control"` to `"observe"` whenever `compressor_modulation="on_off"` or legacy `clamp_planned_levels=True`, and `number_restore.async_release_on_off` releases the frequency entity. However `thermal_model.probe_install` checks only `freq_entity and cfg.get(CONF_FREQ_CONTROL_MODE, ...) == "control"`, keeping `"frequency"` in `InstallCapability.writes`. Downstream, `plan_writes_power()` stays `True`, disabling `flow_setpoint_driven()` and `ceiling_probe_install()`, forcing `draw_range.solve_band()` to return `reason="plan_writes_power"`, tagging `draw_range.Span` as not flow-setpoint-driven (`coordinator.py:7039`), reporting `plan_writes_power=True` in `setup_check.py:494` / `setup_history.py:250`, and reporting `control_connected=True` in `sensor.py:487` on a frequency-only install with zero active write surfaces.
- **Harness**: `dev/audit/rounds/round13/D12/s3-twin/h71_on_off_freq_writes.py` (`rc=0`, `baseline_failing_checks=9`, `perturbed_failing_checks=0`, `null_control_ok=1`, `thread_factor=1.0000`, `load1=2.97`, `swapins=0`).
- **Null control**: `compressor_modulation="modulating"` keeps `mode_in_force == "control"` and `plan_writes_power() is True`.

### D12-s3-72 (medium, `N-confounded-learner`, `D12.M3`) — `_fold_dhw_step` misses `UNSEEN` excursion on delayed counter tick

- **File**: `custom_components/heatpump_optimizer/heat_energy.py:712-724`
- **Mechanism**: On an observed `UNSEEN` mode excursion (`dwell.shares(last_at, at) is None`), line 719 clears `self._dhw_kwh = None`, but line 720 gates `self._unseen |= heat_kwh > last and self.dwell.unseen_within(last_at, at)`. When the heat counter stays flat on the excursion cycle (`10.0 -> 10.0`) and reports the step (`10.0 -> 12.0`) on the following `HEAT` cycle in the same span, `self._unseen` and `self._dhw_seen` both remain `False`. `close_span` falls back to the unobserved plan split `(1.0, 0.0)`, returning `space_kw=2.0`, `refusal=None`, `house=True`, and `ThermalLearning._async_learn_span` calls `_async_learn_house` once (`house_calls=1`). Distinct from known-open `D12-s3-03` (mode-less pump with no tank probe): here a live mode entity is configured and `ModeDwell` explicitly recorded the `UNSEEN` excursion.
- **Harness**: `dev/audit/rounds/round13/D12/s3-twin/h72_unseen_delayed_counter.py` (`rc=0`, `baseline_admitted=1`, `baseline_space_kw=2.0`, `baseline_house_calls=1`, `perturbed_admitted=0`, `perturbed_refusal=blended_duty`, `null_control_refusal=blended_duty`, `thread_factor=0.9966`, `load1=3.12`, `swapins=0`).
- **Null control**: Same-cycle counter increment (`10.0 -> 12.0` during excursion cycle) refuses with `blended_duty` and `house_calls=0`.

### D12-s3-73 (medium, `P2`, `D12.M3`, redispatched `C2`) — `quick_setup.derive` writes wood probes when `wood_buffer_tank=False`

- **File**: `custom_components/heatpump_optimizer/quick_setup.py:337-344`
- **Mechanism**: `_quick_setup_schema` (`config_flow.py:1247-1250`) renders `CONF_WOOD_TANK_TOP_ENTITY` and `CONF_WOOD_TANK_BOTTOM_ENTITY` beside the `FIELD_WOOD_BUFFER_TANK` toggle. `stored_answers()` (`quick_setup.py:177-182`) treats either probe as `FIELD_WOOD_BUFFER_TANK=True`, and `_wood_tank_keys()` (`quick_setup.py:234-235`) clears both probes when switching from `yes` to `no`. Yet `derive()` (`quick_setup.py:340-341`) unconditionally writes both probes even when `FIELD_WOOD_BUFFER_TANK=False`. Reachable on the second submit of initial `async_step_quick_setup` (`config_flow.py:3087-3090`) and in options `reanswer` (`config_flow.py:3656`) when `current` has no wood tank (`said=False`).
- **Harness**: `dev/audit/rounds/round13/D12/s3-twin/h73_quick_setup_wood_no.py` (`rc=0`, `baseline_leaks=2`, `perturbed_leaks=0`, `null_control_ok=1`, `thread_factor=1.0009`, `load1=2.97`, `swapins=0`).
- **Null control**: `FIELD_WOOD_BUFFER_TANK=True` stores both probes and reads back `True`.

### D12-s3-74 (low, `P2`, `D12.M3`) — `BoostState.set` drops settling tail on post-expiry re-press without `expire()`

- **File**: `custom_components/heatpump_optimizer/boost.py:366-368,406-410,1018`
- **Mechanism**: `boost.apply` and `BoostState.as_dict` call `expire(now)` before inspecting `self.until`/`self.blocked`, but `BoostState.set` and `boost.set_channel` (`boost.py:1018`) do not. Re-pressing a 15-minute space boost at `T0+20m` before `expire()` runs overwrites `self.space_since = now` without calling `settle(old_end, old_since)`, losing 900 s of `space_boosted` and leaving `space_settle_until=None`. In the sibling `_set_blocked` branch (`boost.py:366-368`), passing `now` instead of `min(now, old_end)` inflates `space_boosted` with 1800 s of idle post-expiry time on a 15-minute block re-pressed at `T0+45m`.
- **Harness**: `dev/audit/rounds/round13/D12/s3-twin/h74_boost_repress_after_expiry.py` (`rc=0`, `baseline_lost_first_boost=1`, `baseline_space_boosted_s=0`, `baseline_block_idle_inflated_s=1800`, `perturbed_lost_first_boost=0`, `perturbed_space_boosted_s=900`, `perturbed_block_idle_inflated_s=0`, `null_control_space_boosted_s=900`, `thread_factor=1.0008`, `load1=2.97`, `swapins=0`).

### D12-s3-75 (low, `P2`, `D12.M3`) — `device_prefill._table_sources` misattributes unmatched platform on mixed device

- **File**: `custom_components/heatpump_optimizer/device_prefill.py:273-289`
- **Mechanism**: `resolve()` requires every signature group of a platform table to match before emitting roles, but `_table_sources()` iterates alphabetically over all tabled platforms present in `records` without verifying whose signature matched (inline note `#4381`, not in the round-13 known-open list). On a mixed device where `tuya_heat_pump` matched its full signature and one non-signature `tuya_local` entity is present, `tuya_local` overwrites `source` for 2 roles (`heat_pump_return_temp_entity`, `outdoor_temp_entity`) and `disclaimer()["matched_sources"]` reports `"tuya_heat_pump, tuya_local"`.
- **Harness**: `dev/audit/rounds/round13/D12/s3-twin/h75_mixed_platform_source.py` (`rc=0`, `baseline_misattributed_roles=2`, `baseline_matched_sources="tuya_heat_pump, tuya_local"`, `perturbed_misattributed_roles=0`, `perturbed_matched_sources="tuya_heat_pump"`, `null_matched_sources="tuya_heat_pump"`, `thread_factor=1.0001`, `load1=2.97`, `swapins=0`).

### D12-s3-76 (low, `new`, `D12.M3`, instrument) — `product_reads.py` injects bare string for list-valued `CONF_PV_FORECAST_ENTITIES`

- **File**: `tools/audit/product_reads.py:209`, `custom_components/heatpump_optimizer/entry_config.py:95-97,255`
- **Mechanism**: `config_flow.py:1945` declares `CONF_PV_FORECAST_ENTITIES` with `multiple=True`, and `entry_config._entities` silently returns `()` for any non-list/non-tuple value. When switching `CONF_PV_FORECAST_ENTITIES` from `absent` to `present`, `tools/audit/product_reads.py:209` injects bare string `UNHELD_ENTITY` (`"sensor.product_reads_unheld"`), so `EntryConfig.pv_forecast_entities` stays `()` and `CONF_PV_FORECAST_ENTITIES=absent` (plus its 184 pairs) is stuck as `reached-only`.
- **Harness**: `dev/audit/rounds/round13/D12/s3-twin/h76_product_reads_pv_list.py` (`rc=0`, `bare_string_dropped=1`, `baseline_reached_only=1`, `baseline_levels_witnessed=0`, `perturbed_reached_only=0`, `perturbed_levels_witnessed=1`, `null_control_ok=1`, `thread_factor=1.0008`, `load1=8.56`, `swapins=0`).
- **Null control**: Switching `CONF_PV_FORECAST_ENTITIES=present -> absent` on `ca_01.py` removes the list cleanly and is witnessed (`levels=1`, `reached-only=0`).

## Non-findings (checked and held)

- **Known open `D12-s3-03` still reproduces**: On a mode-less counter-metered pump with no tank probe (`m5_null_control.py`), `close_span` returns `space_kw=3.0, unplanned_charge=False, house=True`. Not re-reported.
- **Full `product_reads.py generality` covering array**: All 198/199 witnessable D12 levels (including all 5 `layout=*` levels via `topology_layout_override` and `hybrid_source.refusal`) and 16,893/17,077 entry pairs pass and are witnessed across the 29-row IPOG strength-2 covering array (`ca_00.py`..`ca_28.py` + 13 profile rows).
- **Profile × profile and entry × profile pairs**: 40/40 `price_shape × climate` pairs pass real 12h optimizer solves and `golden.assert_invariants`, and 2,418/2,418 `entry × profile` pairs pass pipeline checks (`d12_s3_profile_pairs.py`: `thread_factor=1.0011`, `load1=3.10`, `swapins=0`).
- **10 no-witness axes (41 levels, 8,890 pairs)**: All 41/41 levels and 8,890/8,890 pairs involving them pass production unit/translation/preset/layout/mode checks (`d12_s3_nowitness_matrix.py`: `thread_factor=1.0000`, `load1=2.44`, `swapins=0`). All 6 translations (`da`, `de`, `en`, `fi`, `nb`, `sv`) contain 2,378 keys with 0 missing and 0 placeholder mismatches against `strings.json`.
- **All 6 surfaces**: 5/5 blueprints parse cleanly with declared inputs, valid `notifier.EVENT_DATA` events/fields, and valid services; `heatpump-optimizer-card.js` passes `node --check` and 14/14 `card_rig.mjs` render cases (`d12_s3_surfaces.py` + `d12_s3_card_surface.mjs`: `thread_factor=1.0000`, `load1=2.31`, `swapins=0`).
- **Deep coordinator sweep**: `coord_all_features`, all 29/29 covering-array configs, and 5/5 feature-off perturbations (`no_dhw`, `no_wood`, `no_two_zone`, `no_hybrid`, `on_off_freq`) pass with zero exceptions and zero non-finite sensor values (`d12_s3_deep_coord.py`: `thread_factor=1.0000`, `load1=3.47`, `swapins=0`).
- **Complete `D12.M5` golden sweep**: All 6/6 `tests/golden.py:coordinator_scenarios` and all 50/50 `golden.SCENARIOS` pass (`d12_s3_m5_all_scenarios.py`: `m5_examined=56`, `coord_failed=0`, `golden_failed=0`, `thread_factor=1.0479`, `load1=7.00`, `swapins=0`).
- **`C1`/`C3` (`prefill_offer.py`), `C4` (`quick_setup.py`), `C5` (`repairs.py`), `learner_unmetered` (`#4588`), Kelvin/°F `modbus_prefill`, and `D12-s3-71..76` null controls**: All held (see `m5_null_control.py` and `h76_product_reads_pv_list.py`).

## Leads (outside D12-s3)

- **`D10-s2`** — `custom_components/heatpump_optimizer/repairs.py:74` (`DhwSetpointRepairFlow.async_step_confirm`): calls `clear_issue(self.hass, ISSUE_DHW)` with `entry_id=None` while `setpoint_check.py:211` registers `ISSUE_DHW` with `entry_id=entry_id` and omits `entry_id` from `data` (`setpoint_check.py:204`). Fixing one entry clears every other entry's holder in `issues.py:104-105` (`holders_before=['entry_a', 'entry_b']`, `holders_after=[]`).
- **`D5-s1`** — `blueprints/automation/charge_ev_from_grid_headroom.yaml` (plus `notify_on_manual_plan.yaml` and `notify_wood_cheaper_window.yaml`): descriptions state entity ids are fixed *"regardless of the entry name"*, whereas `economy_mode_on_price_peak.yaml` clarifies *"on a first entry (a second entry's ids end in `_2`, unless renamed)"*.

## Coverage & Closing Accounting

- **`D12.M3`** — enumerator: `python3 -I tools/audit/enumerate.py d12-cells --pairs` (`universe=28671`):
  - **Witnessed by unmodified `product_reads.py generality`**: `17,091` (`198` levels + `16,893` pairs, `reached-only=1`, exit `0`, 0 stderr bytes). `enumerate.py d12-cells --pairs --ledger` joined all `16,893` witnessed pairs (`11,778` remaining = `198` witnessed levels + `11,580` below).
  - **Remaining `11,580` items** (every cell executed in standalone harnesses with 0 failures; exact `product_reads.py`/VM obstacle named):
    - `1` level + `184` pairs = `185`: `CONF_PV_FORECAST_ENTITIES=absent` (`product_reads.py:209` bare-string defect `D12-s3-76`; verified via `ca_common.py`, `d12_s3_deep_coord.py`, and `h76_product_reads_pv_list.py`; all 184 pairs covered in passing `ca_rows.json` rows `[0,3,4,6,9,11,12,14,15,17,20,22..28]`).
    - `40` `climate × price_shape` + `2,418` `entry × profile` = `2,458`: `product_reads.py` `cfg["kind"]` is singular (`'entry'`, `'prices'`, or `'weather'`), so cross-kind pairs cannot share an ordinal; all `2,458` passed in `d12_s3_profile_pairs.py`.
    - `41` levels + `8,890` pairs = `8,931`: 10 axes print `no witness: no observable in the stub` (`ha_version_floor=2025.6.0` and `ha_version_typed=2026.12.4` additionally lack separate HA runtime venvs in this VM; static pins matched); all `8,931` passed in `d12_s3_nowitness_matrix.py`.
    - `6` surfaces: `product_reads.py` ledger accepts only `level ` rows; all 5 blueprints + `heatpump-optimizer-card.js` passed in `d12_s3_surfaces.py` and `d12_s3_card_surface.mjs`.
  - **Exact sum**: `17,091 + 185 + 2,458 + 8,931 + 6 = 28,671`.
- **`D12.M5`** — enumerator: all `6` `golden.coordinator_scenarios()` + all `50` `golden.SCENARIOS` (`universe=56`, `examined=56`, `not_reached=[]`, `d12_s3_m5_all_scenarios.py`).
- **Redispatched items**: `C1`, `C2` (`D12-s3-73`), `C3`, `C4`, `C5`, `C6`, `C7`: all `examined`.

## Harnesses & Artifacts

- Preserved from initial pass: `h71_on_off_freq_writes.py`, `h72_unseen_delayed_counter.py`, `h73_quick_setup_wood_no.py`, `h74_boost_repress_after_expiry.py`, `h75_mixed_platform_source.py`, `m5_null_control.py`, `d12_s3_ledger.py`, `generality.tsv`.
- Added in full-coverage continuation: `gen_ca.py`, `ca_common.py`, `ca_rows.json`, `ca_00.py`..`ca_28.py`, `generality_ca.tsv`, `generality_full.tsv`, `h76_product_reads_pv_list.py`, `d12_s3_nowitness_matrix.py`, `d12_s3_profile_pairs.py`, `d12_s3_surfaces.py`, `d12_s3_card_surface.mjs`, `d12_s3_deep_coord.py`, `d12_s3_m5_all_scenarios.py`.
