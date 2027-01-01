# Audit Round 13 — D17-s3-twin Report

- **Dimension / Seat**: `D17` / `D17-s3-twin` (independent twin of `D17-s3`)
- **Model**: `neon-high`
- **Scope**: `[{"files":["**"],"steps":["M1","M2","M3"],"axis":["service","entity","blueprint"]}]`
- **Baseline SHA**: `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`
- **Machine**: `Linux 6.18.65 x86_64`, `nproc=4`
- **Interpreter**: `python3` with `PYTHONPATH=tests/hastub` (supplemental Jinja2 & HA core check run with HA 2026.12.4 virtualenv, no packages installed)
- **Enumerator**: `python3 tools/audit/enumerate.py d17-features --kind service && python3 tools/audit/enumerate.py d17-features --kind entity && python3 tools/audit/enumerate.py d17-features --kind blueprint`
- **Universe**: `41` items (`18` services + `18` entities + `5` blueprints); `number` and `select` yield `0` entities.

## Exposure

Documentation and specification files read before inspecting production code:
- `CLAUDE.md`, `dev/governance/roles/COMMON.md`, `dev/governance/dimensions/D17.md`, `dev/audit/README.md`, `dev/audit/config/finding.schema.json`, `dev/audit/config/scopes.json`, `dev/audit/config/bugclasses.json`, `.claude/workflows/audit-find.js`
- `custom_components/heatpump_optimizer/services.yaml`
- `custom_components/heatpump_optimizer/strings.json` (all 18 services and 18 user-facing entities)
- `blueprints/automation/{charge_ev_from_grid_headroom,economy_mode_on_price_peak,notifications,notify_on_manual_plan,notify_wood_cheaper_window}.yaml`
- `docs/automations.md`, `docs/configuration.md` (lines 1394–1430, 1945–2228), `README.md` (lines 655–765), `docs/how-it-works.md` (lines 990–1015, 1420–1460)

Known and open findings supplied at dispatch (not re-reported):
- `D17-s1-04` (`thermal_model.py`, compressor modulation 'On/off' read as 'Modulating'): outside `service`/`entity`/`blueprint` direct surface; not reproduced in `s3` harnesses.
- `D17-s2-02` (`coordinator.py`, outdoor temperature sensor masked by weather forecast): outside `service`/`entity`/`blueprint` direct surface; not reproduced in `s3` harnesses.

## Findings Summary

| ID | Step | Severity | Class guess | File / Symbol | Summary |
|---|---|---|---|---|---|
| `D17-s3-71` | `D17.M3` | `high` | `P2` | `boost.py:_dhw_floor` | Unmeasured `dhw_temperature=45.0` default holds `block_dhw` and `set_boost(channel="all", block=True)` off (`heat_pump_on=True`) |
| `D17-s3-72` | `D17.M3` | `medium` | `P2` | `services.py:_refuse_house_fields_on_two_zones` | Pre-call `effective_config` check accepts mixed house + zone fields when an `auto` 1-zone install flips to 2 zones |
| `D17-s3-73` | `D17.M2` | `medium` | `N-table-value` | `services.yaml` vs `services.py` | Selector bounds drift on `buffer_cooling_rate` (`0.5–30.0`, `example: 6.0` vs `0.01–50`, clipped to `[0.079, 3.167]` on 35 L tank) and `wood_price_sek_m3` (`1–10000` vs `0–50000000`) |
| `D17-s3-74` | `D17.M3` | `medium` | `P2` | `notifier.py:_manual` | Returns `{}` instead of `None` when `manual_plan` is absent, clearing `_sent` and re-firing `manual_plan_released` for the same override |
| `D17-s3-75` | `D17.M3` | `low` | `new` | `blueprints/automation/notify_on_manual_plan.yaml` | Condition compares `expires_at` only, suppressing notification when an override is replaced with different slots at the same `expires_at` |
| `D17-s3-76` | `D17.M3` | `medium` | `P2` | `services.py:handle_simulate_plan` | Runs `entry_1.async_simulate` inside the validation loop before `entry_2` fails `_refuse_quiet`, unlike sibling `handle_apply_schedule` |

### `D17-s3-71` (`high`, `P2`, `D17.M3`) — Unmeasured DHW default holds `block_dhw` and block-all off

- **Claim**: `boost._dhw_floor` compares `ThermalState.dhw_temperature`'s unmeasured constructor default (`45.0` °C, equal to `DEFAULT_DHW_MIN_TEMP`) without checking `reading_ok["dhw_temperature"]`, holding `switch.block_dhw` off and preventing `set_boost(channel="all", block=True)` from stopping the heat pump on DHW installs without a tank sensor or with an unavailable tank sensor.
- **Mechanism**: In `custom_components/heatpump_optimizer/boost.py:1143-1152`, `_dhw_floor` reads `getattr(snap.state, "dhw_temperature", None)` and compares `<= store_temp_for_tap(floor)` whenever inside a demand window (24/7 under default `dhw_schedule_enabled=False`). Siblings `pump_arbiter.py:386-388` (`room_c`), `climate.py:203-215` (`_measured`), and `coordinator.py:7144-7156` (`_dhw_probe_temperature`) all guard unmeasured `ThermalState` defaults. `CONF_DHW_TEMP_ENTITY` is optional when `dhw_enabled=True` (`thermal_model.py:1244-1254`).
- **Evidence**:
  - `h6_finding_probes.py`: `f71_dhw_floor_base=2` (`no_sensor_still_on=True`, `unavail_still_on=True`) → perturbation gating `boost._dhw_floor` on `reading_ok["dhw_temperature"]` yields `f71_dhw_floor_perturbed=0` (`to_zero`).
  - `h3_entities_e2e.py`: `switch.block_dhw.no_sensor_not_held_off_by_default_45` reports `reading_ok=False`, `block_release='the tank is at its minimum inside a demand window'`, `heat_pump_on=True`.
  - `h5_deep_edge_cases.py`: `set_boost.block_all.no_sensor` and `set_boost.block_all.sensor_unavail` both keep `heat_pump_on=True`; `failures=2 -> perturbed_failures=0`.
- **Proposed fix scope**: Gate `boost._dhw_floor`'s tank-temperature comparison on `reading_ok["dhw_temperature"]` (or pass `None` when the tank reading is unmeasured), while preserving disinfection and due anti-legionella holds.

### `D17-s3-72` (`medium`, `P2`, `D17.M3`) — Asymmetric mixed-zone validation in `set_thermal_parameters`

- **Claim**: Sending both a single-zone house field (`house_thermal_mass`) and a two-zone field (`upper_floor_thermal_mass`) to `set_thermal_parameters` on an `auto`-mode one-zone install passes both validation guards and persists both keys while flipping the install to two zones, where `house_thermal_mass` is ignored.
- **Mechanism**: In `custom_components/heatpump_optimizer/services.py:764`, `_refuse_zone_fields_on_one_zone` evaluates `two_zone_from_config({**coord.effective_config, **asked})` (post-call state), whereas sibling `_refuse_house_fields_on_two_zones` at line 792 evaluates `two_zone_from_config(coord.effective_config)` (pre-call state). This leaves an asymmetric seam beside the `D17-s3-02` fix noted at line 780.
- **Evidence**:
  - `h6_finding_probes.py`: `f72_mixed_zones_base=1` (`was_2z=False now_2z=True wrote_both=True`) → perturbation evaluating post-call `{**c.effective_config, **params}` in `_refuse_house_fields_on_two_zones` yields `f72_mixed_zones_perturbed=0` (`to_zero`).
  - `h2_services_e2e.py`: `FAIL: set_thermal_parameters.auto_mixed_house_and_zone_refused: was_2z=False now_2z=True wrote_house=True wrote_upper=True`.
- **Proposed fix scope**: Evaluate `two_zone_from_config({**coord.effective_config, **params})` in `_refuse_house_fields_on_two_zones` (matching line 764) before any entry write.

### `D17-s3-73` (`medium`, `N-table-value`, `D17.M2`) — `services.yaml` selector bounds diverge from schema and learner clamp

- **Claim**: `services.yaml` declares tighter number selector ranges than `services.py`'s voluptuous schemas for `set_thermal_parameters.buffer_cooling_rate` (`0.5–30.0`, `example: 6.0` vs `0.01–50`) and `simulate_plan.wood_price_sek_m3` (`1–10000` vs `0–50000000`), and the documented `example: 6.0` is silently clipped to `3.167` °C/h on the default 35 L tank.
- **Mechanism**: `custom_components/heatpump_optimizer/services.yaml:227-235` uses `min: 0.5, max: 30.0, example: 6.0`, while `services.py:545` accepts `POSITIVE_PARAM_FLOOR..50` (`0.01–50`) and `const.py:1686-1698` (`buffer_cooling_rate_bounds(35.0)`) clamps the learner to `[0.079, 3.167]`. `services.yaml:435-441` uses `min: 1, max: 10000`, while `services.py:179` accepts `0..10000 * MAX_MONEY_SCALE` (`0–50000000`).
- **Evidence**:
  - `h6_finding_probes.py`: `f73_yaml_bounds_base=4` (plus `example_6_0_clipped=3.167` via `coord._learned.reset_buffer(6.0)`) → perturbation setting `buffer_cooling_rate` schema max to `30.0` yields `f73_yaml_bounds_perturbed=3` (`down`).
  - `h1_services_schema_and_auth.py`: `mismatches=4`, `perturbed_mismatches=3`.
  - `h5_deep_edge_cases.py`: `buffer_cooling_rate=0.05` accepted by schema and clipped to `0.079`; `40.0` accepted and clipped to `3.167`.
- **Proposed fix scope**: Align `services.yaml` selector bounds and `example` for `buffer_cooling_rate` and `wood_price_sek_m3` with `services.py` schemas and tank-volume physical bounds.

### `D17-s3-74` (`medium`, `P2`, `D17.M3`) — `notifier._manual` clears dedup state when `manual_plan` is absent

- **Claim**: When a payload omits the `manual_plan` key, `notifier._manual` returns `{}` instead of `None`, clearing `manual_plan:*` from `_sent` and causing the next payload with the same override (`expires_at`) and released steps to re-fire `heatpump_optimizer_manual_plan_released`.
- **Mechanism**: `custom_components/heatpump_optimizer/notifier.py:14-15` documents: *"A payload that does not carry a detector's signal at all leaves its state alone, so a light payload neither fires nor re-arms."* Sibling `_plan` (`notifier.py:166-170`) returns `None` when absent; `_manual` (`notifier.py:177-181`) returns `{}` when `data.get("manual_plan") is None`, which `Notifier.handle` treats as signal-cleared. Also reproduced by switching `mode` `auto -> off -> auto` in `h5_deep_edge_cases.py` (`before=1 after=2`).
- **Evidence**:
  - `h6_finding_probes.py`: `f74_manual_rearm_base=1` (`events_fired=2`) → perturbation patching `notifier._DETECTORS` so `_manual` returns `None` when `data.get("manual_plan") is None` yields `f74_manual_rearm_perturbed=0` (`events_fired=1`, `to_zero`).
  - `h4_blueprints_e2e.py`: `FAIL: notifier.manual_plan_missing_key_does_not_rearm: first_count=1 after_absent_key_count=2`.
- **Proposed fix scope**: Distinguish an absent `manual_plan` key (`"manual_plan" not in data -> return None`) from an explicit cleared plan (`data["manual_plan"] is None -> return {}`).

### `D17-s3-75` (`low`, `new`, `D17.M3`) — `notify_on_manual_plan.yaml` suppresses same-expiry override replacements

- **Claim**: `blueprints/automation/notify_on_manual_plan.yaml` compares only `manual_override.expires_at`, so replacing an override with different `space_slots` or `dhw_slots` while keeping the same `expires_at` suppresses the notification despite the description stating *"a replacing override notifies again, a solve that changes the released slots does not"*.
- **Mechanism**: Lines 48–51 of `blueprints/automation/notify_on_manual_plan.yaml` compare only `expires_at`. `manual_plan.py:315-321` emits `space_slots` and `dhw_slots` separately from `released_space` and `released_dhw`.
- **Evidence**:
  - `h6_finding_probes.py`: `f75_bp_same_expiry_base=1` (`notified=False`) → perturbation comparing `expires_at`, `space_slots`, and `dhw_slots` (still ignoring `released_space`) yields `f75_bp_same_expiry_perturbed=0` (`notified=True`, `to_zero`).
  - Verified with real Jinja2 (`HA 2026.12.4` venv): `jinja2_base_replacement=False`, `jinja2_pert_replacement=True`, `jinja2_pert_released_only=False`.
  - `h4_blueprints_e2e.py`: `FAIL: manual_plan.same_expiry_different_slots_suppressed`.
- **Proposed fix scope**: Compare `(expires_at, space_slots, dhw_slots)` in `notify_on_manual_plan.yaml` lines 48–51 (or include `created_at` in `manual_override`) while still ignoring `released_space`/`released_dhw` changes.

### `D17-s3-76` (`medium`, `P2`, `D17.M3`) — `simulate_plan` runs `entry_1` before validating `entry_2`

- **Claim**: In a multi-entry install, `services.handle_simulate_plan` validates quiet-window overlaps inside the same loop that calls `await coord.async_simulate(...)`, executing `entry_1`'s simulation (and consuming its rate-limit slot) before `entry_2` raises `ServiceValidationError`.
- **Mechanism**: `custom_components/heatpump_optimizer/services.py:919-925` runs `_refuse_quiet(overrides, coord.effective_config)` and immediately awaits `coord.async_simulate(overrides, steady=True)` per coordinator. Sibling `handle_apply_schedule` (`services.py:1253-1255`) explicitly validates `_refuse_quiet` across every target before acting on any entry.
- **Evidence**:
  - `h6_finding_probes.py`: `f76_simulate_prevalidate_base=1` (`refused=True calls=['entry_1']`) → perturbation prevalidating `_refuse_quiet` for all coordinators before calling any `async_simulate` yields `f76_simulate_prevalidate_perturbed=0` (`refused=True calls=[]`, `to_zero`).
  - `h2_services_e2e.py`: `FAIL: simulate_plan.multi_entry_prevalidate_overlap: entry_1 async_simulate ran 1 time(s) before entry_2 overlap check refused the call`.
- **Proposed fix scope**: Validate `_refuse_quiet` across every loaded coordinator in `handle_simulate_plan` before calling `coord.async_simulate` on any coordinator (and keep per-target canonicalized overrides separate instead of mutating the loop variable across entries).

## Non-Findings (Verified Clean)

- `climate.HeatPumpOptimizerClimate.async_set_preset_mode` (`climate.py:296`): `h3_entities_e2e.py` flags `climate.invalid_preset_refused` when calling the method directly under `hastub` because `mode_map.get(preset_mode, MODE_AUTO)` defaults to `MODE_AUTO`, **but** live Home Assistant 2026.12.4's `@final ClimateEntity.async_handle_set_preset_mode_service` validates via `_valid_mode_or_raise("preset", preset_mode, self.preset_modes)` and raises `ServiceValidationError(translation_key="not_valid_preset_mode")` before `async_set_preset_mode` is called, and no repository caller invokes `async_set_preset_mode` directly.
- `notifier._comfort` empty `space_reason`: `h4_blueprints_e2e.py` notes `fired=0` on a synthetic truncated payload, but `published_plan.py:102-105` pads `column(result.space_reasons)` to `n` in every real solved payload.
- `setup_slots.ASSIGNABLE_KEYS`: exact count `48`, matching `docs/configuration.md:2093`.
- `parse_windows("weekdays 06:00-08:00")` returns `[(6.0, 8.0)]`; `parse_weekly_windows` preserves weekday selector (`[[(6.0, 8.0)] * 5, [], []]`).
- `assign_entity` duplicate identity refusal raises `AbortFlow("already_configured")` when `unique_id` is populated from `entry_identity(...)`.
- `factory_reset` preserves `CONF_MAIN_FUSE_A` (`"main_fuse_amperes"`) and `mode`; `restore_learned_snapshot` restores both `settings` and `learners` scopes (`house_heat_loss_scale=1.4`).
- `datetime.away_return` naive value stored as UTC; `climate.async_turn_on` from `economy` sets `auto` (unlike `switch.optimizer_active`, which preserves `economy` as documented at `README.md:695-696`); `climate.async_set_hvac_mode(HEAT)` sets `comfort`.
- `notifications.yaml` Jinja2 null checks: `age_minutes | round(0)` and `total_sek | round(0)` raise `TypeError` on `None` (HA's custom `round` filter accepts `default`).

## Leads (Outside `D17-s3` Scope — No Harness)

1. **`D16-s1`** — `custom_components/heatpump_optimizer/pump_arbiter.py` (`_sweep_tank_cold` L1355, L1537, `_dhw_gate_c` L1702): reads `inp.state.dhw_temperature` directly without a `reading_ok` check (unlike `inp.room_c()` at line 386), exposing the `ThermalState` constructor default `45.0` °C to arbiter checks when no DHW tank sensor is configured or it is unavailable.
2. **`D6-s1`** — `docs/configuration.md:2055`: states `buffer_cooling_rate` accepts `0.01–50` without noting silent clamping to `buffer_cooling_rate_bounds(volume_litres)` (default 35 L tank clamps to `[0.079, 3.167]`).

## Carried Items (`C1`–`C8`)

All carried items are answered in `REPORT.json` under `coverage[].redispatched[]` with explicit one-line `reason` fields:
- `C1` (`D17.M3`): `not_reached` — Out of `D17-s3` scope: `option learning.system_identification_enabled` is on the `option` axis owned by `D17-s1` (`dev/audit/config/scopes.json`), not `service`/`entity`/`blueprint`.
- `C2` (`D17.M3`): `not_reached` — Out of `D17-s3` scope: `option learning.system_identification_enabled` is on the `option` axis owned by `D17-s1` (`dev/audit/config/scopes.json`); the related entity `button.learning_run_system_identification` was examined in `h3`/`h5` (armed at `01:00 UTC` / `6 °C`, along with `button.learning_measure_power_response`).
- `C3` (`D17.M3`): `not_reached` — Out of `D17-s3` scope: `entities_pump.heat_pump_backup_heater_entity`, `heat_pump_capacity_limited_entity`, and `heat_pump_dhw_booster_entity` are on the `option` axis owned by `D17-s1` (and `device_prefill.heat_pump_capacity_limited_entity` is on `config-field` owned by `D17-s2`), not `service`/`entity`/`blueprint`.
- `C4` (`D17.M3`): `not_reached` — Out of `D17-s3` scope: the 148 section-nested option fields are on the `option` axis owned by `D17-s1` (`dev/audit/config/scopes.json`), not `service`/`entity`/`blueprint`.
- `C5` (`D17.M3`): `not_reached` — Out of `D17-s3` scope: `user.*`, `reauth_confirm`, `device_prefill.*`, `user_sensors.*`, `quick_setup.*`, and `config-step` rows belong to `config-field`/`config-step` owned by `D17-s2` (and `option quick_setup.*` owned by `D17-s1`); `D17-s3` ran restart arms on applicable `service`/`entity` rows in `h2` and `h3`.
- `C6` (`D17.M1`): `not_reached` — Out of `D17-s3` sole scope: unarchived round 12 first-cut reports span `s1` (`D17-s1`), `s2` (`D17-s2`), and `s3`, and the round 12 archive is absent from this baseline; `D17-s3` examined `41/41` of its round 13 `service`/`entity`/`blueprint` universe.
- `C7` (`D17.M2`): `not_reached` — Out of `D17-s3` sole scope: unarchived round 12 first-cut reports span `s1` (`D17-s1`), `s2` (`D17-s2`), and `s3`, and the round 12 archive is absent from this baseline; `D17-s3` examined `41/41` of its round 13 `service`/`entity`/`blueprint` universe.
- `C8` (`D17.M3`): `not_reached` — Out of `D17-s3` sole scope: unarchived round 12 first-cut reports span `s1` (`D17-s1`), `s2` (`D17-s2`), and `s3`, and the round 12 archive is absent from this baseline; `D17-s3` examined `41/41` of its round 13 `service`/`entity`/`blueprint` universe.

Note on `D17.md` line 32 (weekend/holiday sections in `comfort` step of `strings.json`): owned by `D17-s1`/`D17-s2`; `s3` verified holiday recovery target interaction (`18.0` vs `21.0`) on `away` in `h5_deep_edge_cases.py`.

## Full Per-Item Coverage Matrix (41 / 41 across `D17.M1`, `D17.M2`, `D17.M3`)

### Services (18 / 18) — `h1_services_schema_and_auth.py` (`M1`/`M2`), `h2_services_e2e.py` (`M3`), `h5_deep_edge_cases.py` (`M3`), `h6_finding_probes.py` (`M2`/`M3`)

| Item | M1 (Doc oracle) | M2 (Schema/auth/doc parity) | M3 (E2E/restart/edge result) |
|---|---|---|---|
| `service apply_manual_plan` | `services.yaml`, `strings.json`, `docs/configuration.md` | Admin-only, `supports_response`, schema/doc match (`h1`) | Pins/clamps past 20 h window, invalid slot preserves prior override, tankless empty `dhw_slots` (`h2`) |
| `service apply_schedule` | `services.yaml`, `strings.json`, `docs/configuration.md` | Admin-only, schema/doc match (`h1`) | Prevalidates all targets for deadband/quiet overlaps before write (`h2`) |
| `service apply_topology` | `services.yaml`, `strings.json`, `docs/configuration.md` | Admin-only, schema/doc match (`h1`) | Layout/position validation, invalid position key rejected (`h2`) |
| `service assign_entity` | `services.yaml`, `strings.json`, `docs/configuration.md` | Admin-only, 48 `ASSIGNABLE_KEYS` match (`h1`) | Assign/clear, shared room source refused, duplicate identity refused when `unique_id` populated (`h2`) |
| `service clear_manual_plan` | `services.yaml`, `strings.json`, `docs/configuration.md` | Admin-only, schema/doc match (`h1`) | Clears override across restart; `h2` perturbation disables clear (`failures=2->3`) |
| `service debug_collect` | `services.yaml`, `strings.json`, `docs/configuration.md` | Admin-only, schema/doc match (`h1`) | Zero-entry/missing `entry_id` refused (`h1`); collector call & response verified (`h2`) |
| `service diagnose_interval` | `services.yaml`, `strings.json`, `docs/configuration.md` | Admin-only, schema/doc match (`h1`) | Response & missing-data refusal verified (`h2`) |
| `service export_tuning_brief` | `services.yaml`, `strings.json`, `docs/configuration.md` | Admin-only, schema/doc match (`h1`) | Export format/response verified (`h2`) |
| `service factory_reset` | `services.yaml`, `strings.json`, `docs/configuration.md` | Admin-only, `config_entry_not_found` on zero entries (`h1`) | `settings`/`learners`/`both` tested; keeps `main_fuse_amperes` & `mode`, unload refusal handled (`h2`, `h5`) |
| `service reset_heat_loss_learners` | `services.yaml`, `strings.json`, `docs/configuration.md` | Admin-only, schema/doc match (`h1`) | Selective & full reset verified (`h2`) |
| `service restore_learned_snapshot` | `services.yaml`, `strings.json`, `docs/configuration.md` | Admin-only, schema/doc match (`h1`) | Restores both `settings` and `learners` scopes (`house_heat_loss_scale=1.4`) (`h2`, `h5`) |
| `service run_optimization` | `services.yaml`, `strings.json`, `docs/configuration.md` | Non-admin allowed, schema/doc match (`h1`) | Dispatches optimization refresh (`h2`) |
| `service set_away` | `services.yaml`, `strings.json`, `docs/configuration.md` | Non-admin allowed, schema/doc match (`h1`) | Restart persistence, past return clears active, presence override off (`h2`), holiday target `18.0` vs `21.0` (`h5`) |
| `service set_boost` | `services.yaml`, `strings.json`, `docs/configuration.md` | Non-admin allowed; YAML/schema range note (`h1`) | Single/all block shape validation (`h2`); **BUG `D17-s3-71`** (`h5`, `h6`) |
| `service set_mode` | `services.yaml`, `strings.json`, `docs/configuration.md` | Non-admin allowed, `vol.In(OPERATION_MODES)` (`h1`) | Mode transitions & restart (`h2`); `auto->off->auto` re-arms `manual_plan_released` (`h5`) |
| `service set_thermal_parameters` | `services.yaml`, `strings.json`, `docs/configuration.md` | **BUG `D17-s3-73`** (`buffer_cooling_rate` selector drift, `h1`, `h6`) | All 27 1-zone + 4 2-zone fields (`h5`); **BUG `D17-s3-72`** (`h2`, `h6`) |
| `service simulate_plan` | `services.yaml`, `strings.json`, `docs/configuration.md` | **BUG `D17-s3-73`** (`wood_price_sek_m3` selector drift, `h1`, `h6`) | Single-entry & refusal (`h2`); **BUG `D17-s3-76`** (`h2`, `h6`) |
| `service suggest_settings` | `services.yaml`, `strings.json`, `docs/configuration.md` | Admin-only, schema/doc match (`h1`) | Proposal JSON format & staging verified (`h2`) |

### Entities (18 / 18) — `h3_entities_e2e.py`, `h5_deep_edge_cases.py`, `h6_finding_probes.py`

| Item | M1 (Doc oracle) | M2 (Oracle check) | M3 (E2E/restart/edge result) |
|---|---|---|---|
| `button.diagnose_last_interval` | `README.md`, `strings.json` | Entity metadata & press action | Press path verified (`h3`) |
| `button.learning_finalize_debug` | `README.md`, `strings.json` | Entity metadata & press action | Press path verified (`h3`) |
| `button.learning_measure_power_response` | `README.md`, `strings.json`, `docs/how-it-works.md` | Entity metadata & arming gate | Press verified (`h3`); armed at `01:00 UTC` / `6 °C` (`h5`) |
| `button.learning_reset_comfort_weight` | `README.md`, `strings.json` | Entity metadata & press action | Resets comfort weight (`h3`) |
| `button.learning_reset_heat_loss` | `README.md`, `strings.json`, `docs/configuration.md` | Entity metadata & press action | Resets both heat loss learners (`h3`) |
| `button.learning_run_system_identification` | `README.md`, `strings.json` | Entity metadata & arming gate | Press verified (`h3`); armed at `01:00 UTC` / `6 °C` (`h5`) |
| `button.optimize_now` | `README.md`, `strings.json` | Entity metadata & press action | Triggers optimization (`h3`) |
| `climate.heat_pump_optimizer` | `README.md`, `strings.json` | Modes/presets/measured attrs | Modes/presets/attrs verified (`h3`); invalid preset guarded by HA core `@final` `_valid_mode_or_raise` (non-finding) |
| `datetime.away_return` | `README.md`, `strings.json` | Sets away return timestamp | Naive stored as UTC, restart checked (`h3`) |
| `switch.away` | `README.md`, `strings.json` | Toggles away setback | On/off/restart verified (`h3`) |
| `switch.block_dhw` | `README.md`, `strings.json` | 2 h DHW block w/ safety floors | **BUG `D17-s3-71`** on no-sensor / unavail (`h3`, `h6`); with-sensor, outside-window & legionella hold pass (`h5`) |
| `switch.block_space` | `README.md`, `strings.json` | 2 h space block w/ safety floors | On/off/hold verified (`h3`) |
| `switch.boost_space` | `README.md`, `strings.json` | 2 h space boost | On/off/expiry attrs verified (`h3`) |
| `switch.dhw_boost` | `README.md`, `strings.json` | 2 h DHW boost, unavail w/o tank | On/off/tankless disabled verified (`h3`) |
| `switch.external_heat_ignore_block` | `README.md`, `strings.json`, `docs/how-it-works.md` | Persistent override while active | Survives restart (`h3`) |
| `switch.hybrid_manual` | `README.md`, `strings.json`, `docs/configuration.md` | Suspends auto hybrid planning | On/off/status verified (`h3`) |
| `switch.hybrid_source` | `README.md`, `strings.json`, `docs/configuration.md` | Marks hybrid source enabled | On/off/status verified (`h3`) |
| `switch.optimizer_active` | `README.md`, `strings.json` | Turns on only from `off` | Preserves `economy` on turn-on (`h3`) |

### Blueprints (5 / 5) — `h4_blueprints_e2e.py`, `h6_finding_probes.py`

| Item | M1 (Doc oracle) | M2 (Trigger/field/template oracle) | M3 (E2E/template result) |
|---|---|---|---|
| `blueprints/automation/charge_ev_from_grid_headroom.yaml` | YAML + `docs/automations.md` | Entity id, thresholds, actions | Verified (`h4`) |
| `blueprints/automation/economy_mode_on_price_peak.yaml` | YAML + `docs/automations.md` | Entity id, `set_mode` payloads | Verified (`h4`) |
| `blueprints/automation/notifications.yaml` | YAML + `notifier.EVENT_DATA` | Exact event types & data keys | Restart suppresses standing, new month fires; **BUG `D17-s3-74`** (`h4`, `h6`); quiet-hour wrap verified in Jinja2 |
| `blueprints/automation/notify_on_manual_plan.yaml` | YAML + `docs/automations.md` | Trigger attr & condition template | **BUG `D17-s3-75`** (`h4`, `h6`, Jinja2) |
| `blueprints/automation/notify_wood_cheaper_window.yaml` | YAML + `docs/automations.md` | Wood view fields & replan condition | Window transitions verified (`h4`, Jinja2) |

## Committed Harnesses & Execution Results

| Harness | Command | Key Results |
|---|---|---|
| `h1_services_schema_and_auth.py` | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s3-twin/h1_services_schema_and_auth.py` | `services_examined=18`, `mismatches=4`, `perturbed_mismatches=3`, `notes=2`, `thread_factor=1.000`, `load1=1.77`, `swapins=0` |
| `h2_services_e2e.py` | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s3-twin/h2_services_e2e.py` | `services_examined=18`, `checks_passed=96`, `failures=2`, `perturbed_failures=3`, `thread_factor=1.000`, `load1=2.23`, `swapins=0` |
| `h3_entities_e2e.py` | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s3-twin/h3_entities_e2e.py` | `entities_examined=18`, `checks_passed=54`, `failures=2`, `perturbed_failures=4`, `thread_factor=1.000`, `load1=1.87`, `swapins=0` |
| `h4_blueprints_e2e.py` | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s3-twin/h4_blueprints_e2e.py` | `blueprints_examined=5`, `checks_passed=25`, `failures=2`, `perturbed_failures=5`, `thread_factor=1.000`, `load1=1.18`, `swapins=0` |
| `h5_deep_edge_cases.py` | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s3-twin/h5_deep_edge_cases.py` | `checks_passed=13`, `failures=2`, `perturbed_failures=0`, `thread_factor=1.000`, `load1=1.18`, `swapins=0` |
| `h6_finding_probes.py` | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s3-twin/h6_finding_probes.py` | `f71: 2->0`, `f72: 1->0`, `f73: 4->3`, `f74: 1->0`, `f75: 1->0`, `f76: 1->0`, `thread_factor=1.000`, `load1=2.39`, `swapins=0` |
