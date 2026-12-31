# Audit Round 13 — D17-s1-twin Report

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
| `D17.M2` | 472 | 472 | 0 | `C7`: `not_reached` | All 472 items mapped to executable pre-implementation oracles in `m1_m2_catalog.json` (`missing_oracle=0`). `C7` also names `s2, s3`. |
| `D17.M3` | 472 | 410 | 62 | `C1`: `examined`, `C2`: `examined`, `C3`: `examined`, `C4`: `not_reached`, `C5`: `not_reached`, `C8`: `not_reached` | Full end-to-end checks run across `h1`–`h8` + `f_assistant_source_error_clobbered.py`. 62 options (49 section-nested, 13 top-level) were checked only at schema/`EntryConfig`/module-helper level and remain in `not_reached`. |

## Redispatched Items (`C1`–`C8`)

- **`C1` / `C2` (`D17.M3`, `examined`)**: `h1_redispatched_sysid.py` armed `learning.system_identification_enabled` inside the 23:00–05:00 window with cheap initial prices, exercising `SystemIdentificationButton` and `PowerResponseSweepButton`. Result: `off_button_refused=1`, `off_sweep_refused=1`, `nobtn_stays_idle=1`, `on_fit_step_published=1` (`heat_pump_action='system_identification'`, override `2.51953125` kW then `0.0` kW relax), `off_fit_step_published=0`, `on_probe_step_published=1` (`4.0` kW), `on_sweep_step_published=1` (`1.0, 2.5` kW), `mid_disable_stops_active=1`, `restart_preserves_step=0` (restores to `armed` intentionally per `sysid.py`).
- **`C3` (`D17.M3`, `examined`)**: `h2_pump_signals_learning.py` ran 6 metered 30-min cycles at `outdoor_c=8.0`, `power_kw=4.0`, `thermal_kw=8.0`. Control/OFF learned (`cop_d=5`, `scale_d=-0.0625`, `cap=5`, `house_d=5`). `backup_heater` ON (with and without thermal meter), `dhw_booster` ON, and `capacity_limited` ON all froze COP/capacity learning (`cop_d=0`, `scale_d=0.0000`, `cap=0`, `cop_ref=draw_distorted`) while still booking `10.00 kWh`. Rising-edge `dhw_booster` recorded `imm_d=2`. `defrosting`, `pump_fault`, and `pump_offline` froze all learners (`house_d=0`, `cop_d=0`, `cap=0`). `h8` verified resistive backup draw above commanded (`5.5 > 4.0` kW) and simultaneous `backup_heater` + `dhw_booster` ON both return `(0.0, 'draw_distorted')`.
- **`C4` (`D17.M3`, `not_reached`)**: 157 of 206 section-nested options were exercised end-to-end across `h3`–`h8`; the remaining 49 section-nested options (listed in `REPORT.json` `coverage[2].not_reached`) were verified only at schema/`EntryConfig`/helper level.
- **`C5` (`D17.M3`, `not_reached`)**: `D17-s1`'s parts were examined: `holiday` named state (`h4`: `holiday_moves_plan=1`, `holiday_overrides_weekend=1`, `away_overrides_holiday=1`, `holiday_moves_dhw=1`, `byday_overrides_holiday_dhw=1`, `byday_false_ignores_weekday_override=1`, `all_7_weekday_overrides_move_plan=1`, `weekend_persisted_via_flow=1`, `holiday_persisted_via_flow=1`) and `quick_setup` wood/buffer/dhw_tank/two_zone (`h3`). Flow-only `config-field`/`config-step` items (`user.*`, `reauth_confirm`, `device_prefill.*`, `user_sensors`, `config-step`) belong to `D17-s2`.
- **`C6`, `C7`, `C8` (`not_reached`)**: `s1` is examined fresh here (`M1`: 472/472, `M2`: 472/472, `M3`: 410/472); `s2` and `s3` belong to other D17 seats.

## Findings

### `D17-s1-71` (low, `D17.M3`, `class_guess: "new"`) — `assistant_brief_failed` overwrites base-keyed source errors on assistant export re-render

- **File / Symbol**: `custom_components/heatpump_optimizer/assistant_flow.py` — `OptionsAssistantMixin._render_assistant_export` (line 559)
- **Claim**: When `build_entry_brief` raises `ValueError`, `errors = {**(errors or {}), "base": "assistant_brief_failed"}` unconditionally overwrites caller-supplied `"base"` errors (`assistant_one_source` when both `assistant_answer` and `ai_task_entity` are filled, or `assistant_no_source` when neither is filled). Field-keyed `assistant_answer: assistant_bad_format` survives alongside `base: assistant_brief_failed`, and pasting valid JSON succeeds without building a brief.
- **Harness**: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s1-twin/f_assistant_source_error_clobbered.py`
- **Perturbation & Measured Values** (`thread_factor=1.000`, `load1=0.69`, `swapins=0`):
  - `compressor_modulation="auto"` (valid brief): `one_source_valid_config=1`, `no_source_valid_config=1` (`seen_out=[{'base': 'assistant_one_source'}, {'base': 'assistant_no_source'}, {'assistant_answer': 'assistant_bad_format'}]`)
  - `compressor_modulation="BOGUS_ENUM"` (`StoredValueError`): `one_source_invalid_config=0`, `no_source_invalid_config=0`, `bad_format_field_error_preserved=1`, `valid_paste_succeeds_despite_bad_brief=1` (`seen_out=[{'base': 'assistant_brief_failed'}, {'base': 'assistant_brief_failed'}, {'assistant_answer': 'assistant_bad_format', 'base': 'assistant_brief_failed'}]`)
- **Seam rule**: `rg -n 'errors\s*=\s*\{\*\*' custom_components/heatpump_optimizer/` (unique match: `assistant_flow.py:559`).

## Known-Open Records & Verified Non-Findings

- **`D17-s1-04` (known open, reproduced — not re-reported)**: `h6_deep_probes.py` produced `d17_s1_04={"tp_modulating": null, "sub_min_count": 1, "sample": [1.0]}` for `compressor_modulation="on_off"`, `min_power=1.5`, `max_power=5.0`.
- **`D17-s2-02` (known open, not reproduced in synthetic fixture — not re-reported, not claimed fixed)**: `h6_deep_probes.py` produced `d17_s2_02={"with_ent_fc0": -8.0, "no_ent_fc0": -2.0, "sensor_temp": -8.0, "fc_temp": -2.0}` with `coord._weather_forecast` pre-populated.
- **Options-flow completeness (`h3`, `h8`)**: 43/43 `options-step` pages render with 0 errors; `after_save` succeeds on all 26 saving pages (23 minimal in `h3` + `entities`, `hot_water_tank`, `scenario_savings` full payloads in `h8`); `quick_setup` no-op leaves config unchanged; read-only overview is immutable; `modbus_prefill` returns 16 step-2 fields (incl. `after_save`) on a full GCHV register fixture; `building.combi_store` / `dhw_combi_tank_type="external_station"` applies `(0.75, 0.0)`; all active `room_source_a/b_*` and `upper/lower_fan_entity` keys appear under their documented gates; `setup_check_apply`, `zone_remove`, and `factory_reset` (`settings`, `learners`, `both`) succeed.
- **Arbiter, mold, assistant, tariff, and learning probes (`h5`–`h8`)**: `h5` moved 153/272 non-flow options; `h6` moved 13/51 deep probes; `h7` moved 14/29 remaining probes (`combi_*`, `wear_autotune_enabled`, `dso_product`, `heat_curve` MQTT/number/band-clamp/rate-limit); `h8` passed 82/83 checks (only failure: `D17-s1-71`), confirming `pump_arbiter` writes (`ind=[24]` vs `flw=[35.5]`, `l0=[32]` vs `l1=[44]`, `cap_opt=[33]`, `cap_ent=[34]`), limits `(28.0, 42.0)`, power feedback (`False`/`True`), `dhw_hyst` (`26.0`/`22.0`), `frost_hold` (`gate_on=None`/`gate_off=False`/`gate_below_-10=False`), `fault_hold` (`on_calls=0`/`off_calls=3`), `mold` (`off=(None,False)`, `on=(12.78,True)`, `frsi_lo=(19.25,True)`, `mg_3=(12.78,False)`), `assistant` valid paste (`0.25`) and forbidden-key refusal (`0/3` accepted), `duty_legs`, `fault_log`, `peak_tariff`, `cop_law`, `wood_fuel`, and `legionella_notices`.

## Unfinished Work

1. `D17.M3`: 62 options (49 section-nested, 13 top-level) listed verbatim in `REPORT.json` `coverage[2].not_reached` remain at schema/`EntryConfig`/module-helper verification and still need full multi-cycle coordinator toggle-on/off + restart verification.
2. `D17.M3` (`C5`): `user.*`, `reauth_confirm`, `device_prefill.*`, `user_sensors`, and `config-step` items belong to `D17-s2`.
3. `D17.M1`/`M2`/`M3` (`C6`/`C7`/`C8`): `s2` and `s3` belong to other D17 seats.

## Harnesses

- `dev/audit/rounds/round13/D17/s1-twin/m1_m2_catalog.py` (+ `m1_m2_catalog.json`)
- `dev/audit/rounds/round13/D17/s1-twin/h1_redispatched_sysid.py`
- `dev/audit/rounds/round13/D17/s1-twin/h2_pump_signals_learning.py`
- `dev/audit/rounds/round13/D17/s1-twin/h3_options_flow_all_steps.py`
- `dev/audit/rounds/round13/D17/s1-twin/h4_comfort_dhw_states.py`
- `dev/audit/rounds/round13/D17/s1-twin/h5_plan_options_sweep.py`
- `dev/audit/rounds/round13/D17/s1-twin/h6_deep_probes.py`
- `dev/audit/rounds/round13/D17/s1-twin/h7_remaining_options.py`
- `dev/audit/rounds/round13/D17/s1-twin/h8_arbiter_and_remaining.py`
- `dev/audit/rounds/round13/D17/s1-twin/f_assistant_source_error_clobbered.py`
