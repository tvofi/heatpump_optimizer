# Audit Round 13 — D17-s1-twin Report (Full Coverage)

- **Dimension**: D17 (feature behaviour against documented effect)
- **Seat**: `D17-s1-twin` (independent twin of `D17-s1`)
- **Scope**: `[{"files":["**"],"steps":["M1","M2","M3"],"axis":["option","options-step"]}]`
- **Baseline SHA**: `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`
- **Machine**: `linux-x86_64`

## Coverage

Enumerator:
`python3 tools/audit/enumerate.py d17-features --kind option` (429 lines: 223 top-level + 206 section-nested, including both mutually exclusive occurrences of `building.valve_outlet_temp_entity`) and `python3 tools/audit/enumerate.py d17-features --kind options-step` (43 lines) = **472 items**.

| Step | Universe | Examined | Not Reached | Redispatched | Notes |
| --- | ---: | ---: | ---: | --- | --- |
| `D17.M1` | 472 | 472 | 0 | `C6`: `not_reached` | All 472 items mapped to one `strings.json` sentence/key (`missing_doc_count=0`, no D5 leads). `C6` also names `s2, s3` (other D17 seats). |
| `D17.M2` | 472 | 472 | 0 | `C7`: `not_reached` | All 472 items mapped to executable pre-implementation oracles in `m1_m2_catalog.json` (`missing_oracle=0`); continuation read full `strings.json` descriptions for all 62 remaining options prior to `h9`–`h14`. `C7` also names `s2, s3`. |
| `D17.M3` | 472 | 472 | 0 | `C1`: `examined`, `C2`: `examined`, `C3`: `examined`, `C4`: `examined`, `C5`: `not_reached`, `C8`: `not_reached` | 410/472 examined in prior commit (`h1`–`h8` + `f_assistant_source_error_clobbered.py`); all 62 remaining options (49 section-nested + 13 top-level) examined in continuation (`h9`–`h14` + `f_room_source_rated_kw_no_stored_cap.py` + `f_heat_meter_sees_dhw_thermal_power.py`). |

## Redispatched Items (`C1`–`C8`)

- **`C1` / `C2` (`D17.M3`, `examined`)**: `h1_redispatched_sysid.py` (prior commit, not re-run).
- **`C3` (`D17.M3`, `examined`)**: `h2_pump_signals_learning.py` + `h8` (prior commit, not re-run).
- **`C4` (`D17.M3`, `examined`)**: All 206/206 section-nested options exercised end-to-end across `h3`–`h14` (157 in prior commit + 49 in continuation `h9`–`h14`).
- **`C5` (`D17.M3`, `not_reached`)**: `D17-s1` items (`holiday` named state, `quick_setup` wood/buffer/dhw_tank/two_zone) examined in prior commit; `config-field`/`config-step` items belong to `D17-s2`.
- **`C6`, `C7`, `C8` (`not_reached`)**: `s1` is examined here (`M1`: 472/472, `M2`: 472/472, `M3`: 472/472); `s2` and `s3` belong to other D17 seats.

## Findings

### `D17-s1-71` (low, `D17.M3`, `class_guess: "new"`) — `assistant_brief_failed` overwrites base-keyed source errors on assistant export re-render

- **File / Symbol**: `custom_components/heatpump_optimizer/assistant_flow.py` — `OptionsAssistantMixin._render_assistant_export` (line 559)
- **Claim**: When `build_entry_brief` raises `ValueError`, `errors = {**(errors or {}), "base": "assistant_brief_failed"}` unconditionally overwrites caller-supplied `"base"` errors (`assistant_one_source`, `assistant_no_source`).
- **Harness**: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s1-twin/f_assistant_source_error_clobbered.py`
- **Measured**: `one_source_valid_config=1 -> one_source_invalid_config=0`, `no_source_valid_config=1 -> no_source_invalid_config=0`, `bad_format_field_error_preserved=1`, `valid_paste_succeeds_despite_bad_brief=1` (`thread_factor=1.000`, `load1=0.69`, `swapins=0`).
- **Seam rule**: `rg -n 'errors\s*=\s*\{\*\*' custom_components/heatpump_optimizer/`.

### `D17-s1-72` (medium, `D17.M3`, `class_guess: "N-dead-input"`) — `room_source_a/b_rated_kw` never bounds stored room-source forecast peaks

- **File / Symbol**: `custom_components/heatpump_optimizer/room_source.py` — `slot_forecast` (line 667)
- **Claim**: `step_cap = max(st.release_kw, spec.rated_kw)` prevents `building.room_source_a_rated_kw` and `building.room_source_b_rated_kw` from ever bounding stored peaks, because every stored step averages `stored_kwh * (exp(-t0/tau) - exp(-t1/tau)) / dt_hours <= stored_kwh / tau == st.release_kw`. Directly contradicts `strings.json` ("Rated thermal output (kW) used when only an on/off flag is configured, or to bound stored peaks.").
- **Harness**: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s1-twin/f_room_source_rated_kw_no_stored_cap.py`
- **Measured** (`thread_factor=1.000`, `load1=5.27`, `swapins=0`):
  - Stored stove (`surface=70 C`, `room=20 C`, `coeff=0.20`, `tau=1.0`, `release_kw=10.0 kW`): `slot_a_stored_peak_rated0_kw=7.869 kW`, `slot_a_stored_peak_rated2_kw=7.869 kW` (`slot_a_excess_over_rated2_kw=5.869 kW`); slot `b` identical (`7.869 -> 7.869 kW`).
  - Instant flag-only control: `1.000 kW -> 4.000 kW`.
  - Perturbation (`slot_forecast` capping stored kinds at `spec.rated_kw` when `> 0`): `slot_a_perturbed_capped_peak_rated2_kw=2.000 kW` (excess `0.000 kW`).
- **Seam rule**: `rg -n 'step_cap\s*=\s*max\(' custom_components/heatpump_optimizer/` (unique match: `room_source.py:667`).

### `D17-s1-73` (high, `D17.M3`, `class_guess: "new"`) — `heat_meter_sees_dhw=False` still records measured COP on DHW runs with `thermal_power_entity`

- **File / Symbol**: `custom_components/heatpump_optimizer/flow_meter.py` — `read_heat_output_kw` (lines 171-174)
- **Claim**: The `CONF_THERMAL_POWER_ENTITY` branch returns the meter value without checking `run == RUN_UNSEEN`, unlike the flow-meter branch (`thermal_output_kw`). During a DHW-only run (`running_signal.running_now=True`, `duty='dhw'`) with `entities_metering.heat_meter_sees_dhw=False`, `observe_water` passes `run='unseen'`, yet the coordinator still publishes `heat_output_kw=9.0 kW` and records `measured_cop=3.0`, `cop_samples=3`, `refusal=None` — directly contradicting `strings.json` ("Turn on only if the heat reading also measures the heat sent to the hot-water tank: the heat energy meter, else the thermal power meter, else the water flow sensor, placed ahead of the diverter valve. Off, hot-water runs record no measured COP."). Note: when `running_signal.running_now` is `None` (unsettled), `metered_run(None, 'dhw', False)` also returns `None` rather than `RUN_UNSEEN`.
- **Harness**: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s1-twin/f_heat_meter_sees_dhw_thermal_power.py`
- **Measured** (`thread_factor=1.000`, `load1=5.27`, `swapins=0`):
  - `tp_off`: `cop=3.0`, `cop_samples=3`, `refusal=None`, `last_heat_kw=9.0`, `last_run='unseen'`.
  - `tp_on`: `cop=3.0`, `cop_samples=3`, `refusal=None`, `last_heat_kw=9.0`, `last_run='metered'`.
  - `fm_off` (control): `cop=None`, `cop_samples=0`, `refusal='no_heat_reading'`, `last_heat_kw=None`, `last_run='unseen'`.
  - `fm_on` (control): `cop=3.35`, `cop_samples=3`, `refusal=None`, `last_heat_kw=10.042`, `last_run='metered'`.
  - Perturbation (`read_heat_output_kw` returns `None` when `run == RUN_UNSEEN`): `tp_off_perturbed` drops to `cop_samples=0`, `cop=None`, `refusal='no_heat_reading'`.
- **Seam rule**: `rg -n 'CONF_THERMAL_POWER_ENTITY' custom_components/heatpump_optimizer/flow_meter.py` (unique match: `flow_meter.py:171-174`).

## Known-Open Records & Verified Non-Findings

- **`D17-s1-04` (known open, reproduced — not re-reported)**: `h6_deep_probes.py` produced `tp_modulating=null`, `sub_min_count=1`, `sample=[1.0]`.
- **`D17-s2-02` (known open, not reproduced in synthetic fixture — not re-reported, not claimed fixed)**: `h6_deep_probes.py` produced `with_ent_fc0=-8.0`, `no_ent_fc0=-2.0`.
- **Prior non-findings (`h1`–`h8`)**: preserved in `REPORT.json` unchanged.
- **Continuation `h9_room_source_and_fans.py` (22/24 passed; 2 failed -> `D17-s1-72`)**: Verified `room_source_a/b_{kind,zone,flag_entity,power_entity,surface_entity,surface_coeff,firing_kwh,burn_hours,decay_hours,factor}` (including `restart_ratio=0.368` matching `exp(-1)` over 2h decay) and `upper_fan_entity`/`lower_fan_entity` (`on=()`, `up_off=('upper',)`, `lo_off=('lower',)`, `unavail=()`, `old_off_2h=('upper','lower')`, `1z_lo_off=('house',)`; `emitter_learning._read_zone_vectors` gates learning on `still_fans` while `coordinator.py:4015` clears `still_fans=()` for planning).
- **Continuation `h10_wood_and_external_heat.py` (5/5 passed)**: `external_heat_detection_enabled`, `external_heat_min_rise`, `external_heat_decay_minutes`, `wood_furnace_efficiency`, `wood_lighting_lead_minutes`.
- **Continuation `h11_metering_pump_solar_tariff.py` (8/9 passed; 1 failed -> `D17-s1-73`)**: `compressor_freq_min_hz`, `compressor_freq_max_hz`, `heat_pump_power_source`, `house_return_temp_entity` (verified options-flow submit drops it without `house_flow_meter_entity`), `solar_location`, `heater_on_power_meter`, `contract_fixed_price`, `pv_export_price` (`sum_p` under surplus `112.667 -> 100.393`).
- **Continuation `h12_grid_guards_and_dhw.py` (7/7 passed)**: `fuse_guard_enabled`, `peak_guard_enabled`, `peak_guard_margin_kw`, `vvc_pump_entity`, `vvc_lead_minutes`, `dhw_free_disinfection_enabled` (`SAMPLE_EVERY=1m` within `HOLD_GAP_MINUTES=5.0`), `dhw_quantile_targets_enabled`.
- **Continuation `h13_learning_flags.py` (12/12 passed)**: `comfort_learning_enabled`, `debug_collect_enabled` (incl. delete-on-off), `price_prior_enabled`, `staleness_watchdog_enabled`, `staleness_max_age_scale`, `capacity_curve_enabled` (>=60% floor), `curve_learning_enabled` (cools `-0.2` and snaps back to `0.0` on miss), `immersion_feedback_enabled`, `open_window_relax_enabled` (`18->17`, `15.5->15.0`), `outage_recovery_enabled`, `precip_type_enabled`, `snow_roof_factor_enabled` (`200->100`).
- **Continuation `h14_tuning_options.py` (5/5 passed)**: `compressor_cycling_cost` (starts `8->1`), `confidence_margins_enabled` (`off=None`, `big_err=0.8`, `small_err=None`), `optimization_interval` (`15m` vs `60m`), `price_risk_lambda` (`139.4345 -> 114.7248`), `price_tiles_enabled` (`book_on=1 -> book_off=0`).

## Out-of-Seat Items (Not `D17-s1`)

1. `D17.M3` (`C5`): `user.*`, `reauth_confirm`, `device_prefill.*`, `user_sensors`, and `config-step` items belong to `D17-s2`.
2. `D17.M1`/`M2`/`M3` (`C6`/`C7`/`C8`): `s2` and `s3` belong to other D17 seats.

## Harnesses

- Prior commit: `m1_m2_catalog.py` (+ `m1_m2_catalog.json`), `h1_redispatched_sysid.py`, `h2_pump_signals_learning.py`, `h3_options_flow_all_steps.py`, `h4_comfort_dhw_states.py`, `h5_plan_options_sweep.py`, `h6_deep_probes.py`, `h7_remaining_options.py`, `h8_arbiter_and_remaining.py`, `f_assistant_source_error_clobbered.py`
- Continuation: `h9_room_source_and_fans.py`, `h10_wood_and_external_heat.py`, `h11_metering_pump_solar_tariff.py`, `h12_grid_guards_and_dhw.py`, `h13_learning_flags.py`, `h14_tuning_options.py`, `f_room_source_rated_kw_no_stored_cap.py`, `f_heat_meter_sees_dhw_thermal_power.py`
