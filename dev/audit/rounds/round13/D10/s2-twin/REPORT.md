# Audit Round 13 — D10-s2-twin (Gold Tier)

- **Seat**: `D10-s2-twin` (independent twin of `D10-s2`, model `neon-high`)
- **Dimension**: `D10` — Home Assistant integration quality scale
- **Scope**: `[{"files":["**"],"steps":["M1","M2"],"axis":["gold"]}]` (21 Gold rules)
- **Baseline SHA**: `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`
- **Integration `hacs.json` floor**: Home Assistant `2025.6.0`
- **Exposure**: none (no earlier audit findings, PRs, issues, or `D10/s2/` read; external HA docs fetched from `contributors.home-assistant.io`, `developers.home-assistant.io`, `www.home-assistant.io`, and `community.home-assistant.io/t/heat-pump-optimizer-blueprints/1025351.json`).

## Method

1. **Checklist & rule pages (`D10.M1`)**: Fetched `https://developers.home-assistant.io/docs/core/integration-quality-scale/checklist` (301 redirect to `https://contributors.home-assistant.io/core/quality-scale/rules/index.md`) and all 21 Gold rule pages under `https://contributors.home-assistant.io/core/quality-scale/<rule>/index.md` (`21/21` fetched). Confirmed remote checklist has 54 rules matching `custom_components/heatpump_optimizer/quality_scale.yaml` (`0` missing, `0` extra).
2. **Per-rule checks (`D10.M1`)**: Executed 6 standalone harnesses under `dev/audit/rounds/round13/D10/s2-twin/` against baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894` using `PYTHONPATH=tests/hastub`.
3. **Tier table, draft register & HA release floors (`D10.M2`)**: Produced the 21-rule Gold tier table below, wrote `draft_quality_scale.yaml`, and verified minimum HA releases for newer Gold APIs against `hacs.json` (`2025.6.0`).
4. **Redispatched items**:
   - `C1` (`D10.M1`): **examined** — all 7 `docs-*` Gold rules and `entity-category`, `entity-device-class`, `entity-disabled-by-default` separately checked, and all 21 HA Gold rule pages fetched.
   - `C2` (`D10.M1`): **not_reached** (spans `s1, s2, s3`; `s2` Gold slice is examined in full here, while `s1` and `s3` belong to other seats whose reports decide them).
   - `C3` (`D10.M2`): **not_reached** (spans `s1, s2, s3`; `s2` Gold slice is examined in full here, while `s1` and `s3` belong to other seats whose reports decide them).

## Gold Tier Table (`D10.M2`)

| Rule | Tier | Baseline | Draft | Evidence command | Result |
|---|---|---|---|---|---|
| `devices` | gold | done | done | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D10/s2-twin/h_entities_gold.py` | `non_deviceinfo_entities=0`, `unique_device_id_sets=1` (all 92 entities share `DeviceInfo`, `entry_type=SERVICE`) |
| `diagnostics` | gold | done | done | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D10/s2-twin/h_reconfigure_and_diag.py` | `diag_has_config_entry_fn=1`, `diag_top_level_keys=13` |
| `discovery` | gold | exempt | exempt | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D10/s2-twin/h_reconfigure_and_diag.py` | `discovery_manifest_keys=0`, `discovery_flow_steps=0` (Q3 holds) |
| `discovery-update-info` | gold | exempt | exempt | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D10/s2-twin/h_reconfigure_and_diag.py` | `discovery_manifest_keys=0`, `discovery_flow_steps=0` (Q3 holds) |
| `docs-data-update` | gold | done | **todo** | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D10/s2-twin/h_docs_data_update.py` | `readme_data_update_heading=0`, `undocumented_cadence_constants=2` (`20 min`, `90 min`) — **D10-s2-75** |
| `docs-examples` | gold | done | done | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D10/s2-twin/h_docs_examples.py` | Rule satisfied by `docs/automations.md` + 3/5 blueprints on topic 1025351; stale claim `missing_from_exchange=2` (`notifications.yaml`, `notify_wood_cheaper_window.yaml`) — **D10-s2-76** |
| `docs-known-limitations` | gold | done | done | inspection of `README.md` `## Known limitations` | Present with 10 explicit limitation items |
| `docs-supported-devices` | gold | done | done | inspection of `README.md` `## Supported heat pumps and controls` | Present; unsupported categories noted under `## Known limitations` (no dedicated `Unsupported devices` subsection) |
| `docs-supported-functions` | gold | done | **todo** | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D10/s2-twin/h_entities_gold.py` | `sensor_header_delta=6` (62 vs 68), `missing_sensor_table_rows=5`, `no_dhw_extra_disabled_delta=2` (6 vs 8) — **D10-s2-74** |
| `docs-troubleshooting` | gold | done | done | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D10/s2-twin/h_entities_gold.py` | `## Troubleshooting` + 90/91 `strings.json` issues; note `missing_repair_notices=1` (`dhw_legionella_unreachable`) |
| `docs-use-cases` | gold | done | done | inspection of `README.md` `## At a glance` & `## What it does` | Substantively covered (no dedicated `## Use cases` heading) |
| `dynamic-devices` | gold | exempt | exempt | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D10/s2-twin/h_reconfigure_and_diag.py` | `device_create_or_remove_sites=0` (Q3 holds) |
| `entity-category` | gold | done | done | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D10/s2-twin/h_entities_gold.py` | 23 diagnostic sensors, 3 diagnostic binary sensors, 1 diagnostic button, 2 config buttons; primary entities uncategorized |
| `entity-device-class` | gold | done | done | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D10/s2-twin/h_entities_gold.py` | `ENERGY`/`MONETARY` disallowed with `MEASUREMENT`; `temp_delta_sensors=4` guarded for HA `2025.11.0` |
| `entity-disabled-by-default` | gold | done | done | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D10/s2-twin/h_entities_gold.py` | `dhw_disabled_runtime=20`, `min_disabled_runtime=28` (8 extra without DHW) |
| `entity-translations` | gold | done | done | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D10/s2-twin/h_entities_gold.py` | `missing_has_entity_name=0`, `missing_unique_id=0`, `translation_parity_errors=0` (92 entities, 6 locales) |
| `exception-translations` | gold | done | **todo** | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D10/s2-twin/h_exception_translations.py` | `msg_and_tkey_calls=42`, `runtime_pos_arg_calls=3`, `direct_raise_no_tkey=0`, `exc_tr_ph_mismatches=0` — **D10-s2-73** |
| `icon-translations` | gold | done | done | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D10/s2-twin/h_entities_gold.py` | `icon_internal_errors=0` (92 entities, 18 services, 0 `_attr_icon` pins) |
| `reconfiguration-flow` | gold | done | done | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D10/s2-twin/h_reconfigure_and_diag.py` | `d10_s2_01_reproduces=0` (writes both `data` and `options` via `entry_config.placed`) |
| `repair-issues` | gold | done | **todo** | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D10/s2-twin/h_repair_issues.py` | `bare_issue_id_sites=35`, `overwritten_visible_issues=1`, `clear_without_entry_id_wipes_peer=1`, `unload_deleted_issues=4`, `recreated_peer_issues=1` — **D10-s2-71**, **D10-s2-72** |
| `stale-devices` | gold | exempt | exempt | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D10/s2-twin/h_reconfigure_and_diag.py` | `device_create_or_remove_sites=0` (Q3 holds) |

Gold summary: **13 `done` · 4 `exempt` · 4 `todo`**.

### Minimum Home Assistant Release vs `hacs.json` Floor (`2025.6.0`)

| Rule / API | Minimum HA Release | Source | Note |
|---|---|---|---|
| `repair-issues`: `ir.async_create_issue(..., config_entry_id=...)` / `ir.async_refresh_issues` | **`2026.11.0`** | `https://contributors.home-assistant.io/blog/2026/10/28/issue-registry-refresh/` | Currently unused (`config_entry_id_passed=0`); older installs still require `entry_id` in `issue_id`. |
| `entity-device-class`: `SensorDeviceClass.TEMPERATURE_DELTA` | **`2025.11.0`** | `https://www.home-assistant.io/blog/2025/11/05/release-202511/` (`2025.11.3` PR `#156685`) | Currently guarded by `getattr(SensorDeviceClass, "TEMPERATURE_DELTA", None)` at `sensor.py:72`; 4 sensors are classless on HA `2025.6.0`–`2025.10.x`. |

## Findings

### D10-s2-71 (`medium`, `bug`, `new`) — `repair-issues`: bare cross-entry `issue_id`s overwrite peer notices and 3 clears wipe all entries
- **Step**: `D10.M1` (`Q2` fails on `repair-issues`)
- **Claim**: 35 of 37 `set_issue`/`create_issue`/`_create_issue` call sites use bare domain-global `issue_id`s without embedding `entry_id` (and `config_entry_id` is never passed; HA `2026.11.0` required), so Entry B overwrites Entry A's active notice in Home Assistant's `IssueRegistry`; additionally 3 `repairs.py` `clear_issue` calls (`lines 74, 106, 146`) omit `entry_id` (wiping peer holders), 6 sites omit `entry_id`, and `coordinator.py:1623` calls `ir.async_delete_issue` directly bypassing `issues._HOLDERS`.
- **Harness**: `dev/audit/rounds/round13/D10/s2-twin/h_repair_issues.py` (hooks `issues:create_issue`, `issues:clear_issue`)
- **Baseline**: `bare_issue_id_sites=35`, `scoped_issue_id_sites=2`, `missing_entry_id_sites=6`, `direct_ir_delete_sites=1`, `overwritten_visible_issues=1`, `distinct_registry_ids_two_entries=1`, `clear_without_entry_id_wipes_peer=1`, `config_entry_id_passed=0`
- **Perturbation (`--perturb=scope`)**: `overwritten_visible_issues=0`, `distinct_registry_ids_two_entries=2`, `clear_without_entry_id_wipes_peer=0`, `recreated_peer_issues=0`

### D10-s2-72 (`low`, `bug`, `new`) — `repair-issues`: unload deletes active plan-breach, non-persistent, and persistent worker-fallback repair issues
- **Step**: `D10.M1` (`Q2` fails on `repair-issues`)
- **Claim**: Unloading/reloading an entry deletes active repair issues at `__init__.py:450` (`issues.note_plan_breaches(hass, entry, None)`), `coordinator.py:2832` (`issues.release`), and `coordinator.py:2831` (`_clear_worker_fallback`, deleting persistent `solve_worker_fallback`), and re-creates shared peer notices — violating HA's `repair-issues` rule not to delete issues on unload (discarding ignored choices on every options save/reload).
- **Harness**: `dev/audit/rounds/round13/D10/s2-twin/h_repair_issues.py` (hooks `issues:release`, `issues:note_plan_breaches`, `coordinator:_clear_worker_fallback`)
- **Baseline**: `unload_deleted_issues=4`, `recreated_peer_issues=1`
- **Perturbation (`--perturb=keep-on-unload`)**: `unload_deleted_issues=0`, `recreated_peer_issues=0`

### D10-s2-73 (`low`, `bug`, `new`) — `exception-translations`: 42 sites pass a positional English message alongside `translation_key`
- **Step**: `D10.M1` (`Q2` fails on `exception-translations`)
- **Claim**: All 42 `HomeAssistantError`/`ServiceValidationError`/`UpdateFailed`/`ConfigEntryAuthFailed` call sites carrying `translation_domain`/`translation_key` across `button.py` (3), `coordinator.py` (4), `debugger.py` (1), and `services.py` (34) also pass a positional English message string, violating HA's `exception-translations` rule (`home-assistant-exception-message-with-translation`).
- **Harness**: `dev/audit/rounds/round13/D10/s2-twin/h_exception_translations.py` (hooks `coordinator:_raise_update_failed`, plus AST census)
- **Baseline**: `msg_and_tkey_calls=42`, `msg_and_tkey_files=4`, `runtime_pos_arg_calls=3`
- **Perturbation (`--perturb=drop-msg`)**: `msg_and_tkey_calls=41`, `runtime_pos_arg_calls=2`

### D10-s2-74 (`low`, `hygiene`, `I5`) — `docs-supported-functions`: README sensor count, table rows, and no-DHW disabled count disagree with code
- **Step**: `D10.M1` (`Q2` fails on `docs-supported-functions`)
- **Claim**: `README.md:516` reads `### Sensors (62 total)` while `sensor.py`/`strings.json`/`icons.json` define 68 sensors; 5 conditional sensors (`duty_step`, `room_average_temperature`, `room_separability`, `room_temperature_spread`, `slab_temperature_upper_estimated`) lack rows in the Entities tables; and `README.md:642-646` says *"six more are disabled by default too"* without DHW while runtime `async_setup_entry` disables 8 extra entities (`28` vs `20`, omitting `switch.dhw_boost` and `switch.block_dhw`).
- **Harness**: `dev/audit/rounds/round13/D10/s2-twin/h_entities_gold.py` (drives `async_setup_entry` on all 6 platforms)
- **Baseline**: `sensor_header_delta=6` (68 vs 62), `missing_sensor_table_rows=5`, `min_disabled_runtime=28`, `dhw_disabled_runtime=20`, `no_dhw_extra_disabled_delta=2`
- **Perturbation**: `--perturb=fix-readme` gives `sensor_header_delta=0`, `missing_sensor_table_rows=0`, `no_dhw_extra_disabled_delta=0`; `--perturb=enable-dhw-switches` (runtime class-property swap) gives `min_disabled_runtime=26`, `no_dhw_extra_disabled_delta=0`.

### D10-s2-75 (`low`, `hygiene`, `I5`) — `docs-data-update`: no `Data updates` section and Open-Meteo 20 min / 90 min limits undocumented
- **Step**: `D10.M1` (`Q2` fails on `docs-data-update`)
- **Claim**: `README.md` has no `## Data updates` section explaining polling cadences/limits, and neither `README.md` nor `docs/*.md` documents Open-Meteo's `OPEN_METEO_MIN_REFRESH_MINUTES` (`20 min`) refresh throttle or `OPEN_METEO_OBSERVED_MAX_AGE_MINUTES` (`90 min`) observation max age.
- **Harness**: `dev/audit/rounds/round13/D10/s2-twin/h_docs_data_update.py` (hooks `open_meteo.OpenMeteoSolar._should_refresh`)
- **Baseline**: `should_refresh_at_19m=0`, `should_refresh_at_21m=1`, `readme_data_update_heading=0`, `undocumented_cadence_constants=2`
- **Perturbation (`--perturb=document-cadence`)**: `readme_data_update_heading=1`, `undocumented_cadence_constants=0`

### D10-s2-76 (`low`, `hygiene`, `I5`) — `docs-examples`: `quality_scale.yaml` claims every blueprint is on Blueprints Exchange; 2 of 5 are absent
- **Step**: `D10.M1` (`Q2` fails on `docs-examples` register claim)
- **Claim**: `quality_scale.yaml:139-142` claims topic `1025351` *"links every one of those blueprints by its raw import URL"*, but fetching the topic JSON on `2026-12-31` (topic updated `2026-11-27T09:54:15.383Z`, 3 posts) finds 3 of 5 shipped blueprints (`charge_ev_from_grid_headroom.yaml`, `economy_mode_on_price_peak.yaml`, `notify_on_manual_plan.yaml`) and omits `notifications.yaml` and `notify_wood_cheaper_window.yaml`. (Rule itself stays `done` via YAML examples and 3 linked blueprints.)
- **Harness**: `dev/audit/rounds/round13/D10/s2-twin/h_docs_examples.py` (requires outbound HTTPS; prints no usernames)
- **Baseline**: `shipped_blueprints=5`, `linked_on_exchange=3`, `missing_from_exchange=2`
- **Perturbation (`--perturb=add-missing-links`)**: `linked_on_exchange=5`, `missing_from_exchange=0`

## Non-findings

- **Known-open `D10-s2-01` did not reproduce at baseline `9b111749`**: `h_reconfigure_and_diag.py` ran `HeatPumpOptimizerOptionsFlow.async_step_entities` then `HeatPumpOptimizerConfigFlow.async_step_reconfigure` changing `sensor.in1` to `sensor.in2` and got `d10_s2_01_reproduces=0` (`data.indoor=None`, `options.indoor=sensor.in2`, because `config_flow.py:3018` writes both sides via `entry_config.placed(effective)`).
- **`Q1` register check**: `q1_failures=0`; remote HA checklist has 54 rules matching `quality_scale.yaml` (`0` missing, `0` extra).
- **`devices`, `entity-category`, `entity-device-class`, `entity-disabled-by-default`, `entity-translations`, `icon-translations`**: all passed (`non_deviceinfo_entities=0`, `unique_device_id_sets=1`, `missing_has_entity_name=0`, `missing_unique_id=0`, `translation_parity_errors=0`, `icon_internal_errors=0`). Note `PVSurplusSensor`, `DHWHeavyDaySensor`, and 6 horizon-money sensors use `state_class=measurement` (incompatible with `ENERGY`/`MONETARY`).
- **`discovery`, `discovery-update-info`, `dynamic-devices`, `stale-devices` (`Q3`)**: exemptions remain true (`discovery_manifest_keys=0`, `discovery_flow_steps=0`, `device_create_or_remove_sites=0`).
- **`diagnostics` structure**: `diag_has_config_entry_fn=1`, `diag_top_level_keys=13`.
- **`exception-translations` & `repair-issues` translation parity**: `direct_raise_no_tkey=0`, `strings_exceptions_count=89`, `exc_tr_ph_mismatches=0`, `issues_json_count=91`, `issues_tr_ph_mismatches=0`.
- **`docs-troubleshooting` note**: 90 of 91 `strings.json` issues appear in `README.md` `### Repair notices`; `dhw_legionella_unreachable` (reachable via `running_cycle.py:109`) is absent (`missing_repair_notices=1`).

## Leads (outside `D10-s2` cells)

- **`D10-s3`** (`custom_components/heatpump_optimizer/manifest.json`, `requirements`): Known-open `D10-s3-01` cites `threadpoolctl`, which is absent from `manifest.json` `requirements` (`numpy>=1.24.0`, `scipy>=1.10.0` only); `D10-s3` should re-verify `strict-typing`.

## Harnesses

- `dev/audit/rounds/round13/D10/s2-twin/h_repair_issues.py`
- `dev/audit/rounds/round13/D10/s2-twin/h_exception_translations.py`
- `dev/audit/rounds/round13/D10/s2-twin/h_entities_gold.py`
- `dev/audit/rounds/round13/D10/s2-twin/h_docs_data_update.py`
- `dev/audit/rounds/round13/D10/s2-twin/h_docs_examples.py`
- `dev/audit/rounds/round13/D10/s2-twin/h_reconfigure_and_diag.py`
- `dev/audit/rounds/round13/D10/s2-twin/draft_quality_scale.yaml`

## Unfinished

None for `D10-s2`'s Gold cells. `C2` and `C3` remain `not_reached` only for the `s1` and `s3` slices owned by other seats.
