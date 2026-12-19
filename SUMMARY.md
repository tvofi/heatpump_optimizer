STATUS: FINAL
# R12 pre-intake finder: D10 slice 2 of 3

Baseline `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674` (detached worktree). Slice rule: `scopes.json` D10 `seats` = {s1,s2,s3}; 0-based index 1 = `s2` (k-1=1). `python3 tools/audit/check_scopes.py --repo . --ref HEAD --seat D10-s2` prints 150 cells: steps M1+M2, axis `gold`, every file under `custom_components/heatpump_optimizer/**`. The gold axis is measured rule by rule over the whole integration.

## Coverage

Enumerator (gold rules): `python3 harnesses/enum_gold.py harnesses/ha_tiers.json` from the baseline root (ha_tiers.json = upstream developers.home-assistant `_includes/tiers.json`, fetched 2026-12-19). It prints 21 lines; every gold checklist rule has a register row (Q1 holds for gold: 0 MISSING, 0 todo).

universe=21 examined=21 (rules). Files universe=150 cells via check_scopes; each rule check runs over every site it reaches (entities enumerated through every platform's real async_setup_entry at maximal config: 91 entities; 168 over two entries for devices).

| rule | register | result |
|---|---|---|
| devices | done | findings D10-k2-1 |
| diagnostics | done | findings D10-k2-4 |
| discovery | exempt | holds (non-finding) |
| discovery-update-info | exempt | holds (non-finding) |
| docs-data-update | done | holds (non-finding) |
| docs-examples | done | holds (non-finding) |
| docs-known-limitations | done | holds (non-finding) |
| docs-supported-devices | done | holds (non-finding) |
| docs-supported-functions | done | findings D10-k2-9 |
| docs-troubleshooting | done | holds (non-finding) |
| docs-use-cases | done | holds (non-finding) |
| dynamic-devices | exempt | holds (non-finding) |
| entity-category | done | findings D10-k2-7 |
| entity-device-class | done | findings D10-k2-5, D10-k2-6 |
| entity-disabled-by-default | done | holds (non-finding) |
| entity-translations | done | holds (non-finding) |
| exception-translations | done | holds (non-finding) |
| icon-translations | done | findings D10-k2-8 |
| reconfiguration-flow | done | holds (non-finding) |
| repair-issues | done | findings D10-k2-2, D10-k2-3 |
| stale-devices | exempt | holds (non-finding) |

## Findings: 9

- D10-k2-1 [low] devices: coordinator.py:HeatPumpOptimizerCoordinator.device_info
- D10-k2-2 [medium] repair-issues: legionella.py:LegionellaGuard._drive_switch / disinfection.DisinfectionSwitch.lost
- D10-k2-3 [low] repair-issues: coordinator.py:HeatPumpOptimizerCoordinator._async_watch_learning_drift
- D10-k2-4 [low] diagnostics: debugger.py:_dumps / DebugCollector.record
- D10-k2-5 [low] entity-device-class: sensor.py:RoomSpreadSensor
- D10-k2-6 [low] entity-device-class: sensor.py:PredictiveInsightSensor + strings.json/translations
- D10-k2-7 [low] entity-category: button.py
- D10-k2-8 [low] icon-translations: icons.json (binary_sensor section)
- D10-k2-9 [low] docs-supported-functions: README.md ## Entities tables / docs/configuration.md Second heat source

## Non-findings examined

- devices: `PYTHONPATH=tests/hastub python3 harnesses/g1_devices.py` -> 168/168 entities over 6 platforms x 2 entries carry a DeviceInfo; missing_device_info=0 missing_identifier=0 not_service=0 identifiers_per_entry=1 has_entity_name_false=0; only the name defect fails.
- dynamic-devices: `PYTHONPATH=tests/hastub python3 harnesses/g1_device_lifecycle.py [--perturb]` -> Q3 holds: dr_create_sites=0 late_add_sites=0; 6 topologies / 507 entities max_devices_per_entry=1 identifier_off_entry=0; perturbation (second per-DHW identifier) 1->2 and 0->3.
- stale-devices: `PYTHONPATH=tests/hastub python3 harnesses/g1_device_lifecycle.py` -> Q3 holds: dr_remove_sites=0; identifier derived only from entry_id in every topology; __init__.py:284 is an entity-registry cleanup, not a device.
- discovery: `PYTHONPATH=tests/hastub python3 harnesses/g1_discovery.py [--perturb]` -> Q3 holds in substance: manifest_discovery_keys=0 flow_discovery_steps=0 (perturbed 1) discovery_api_uses=0. Wording note: mqtt_component_imports=1 (coordinator.py:41, subscribe on a user-entered ECL110 topic, default ''), so the comment's literal '0 discovery-mechanism imports' reads 1 if MQTT counts; nothing is discoverable.
- discovery-update-info: `PYTHONPATH=tests/hastub python3 harnesses/g1_discovery.py` -> Q3 holds: network_address_keys=0 over 233 EntryConfig fields and 302 CONF_* constants; unique_id_update_sites=0.
- reconfiguration-flow: `PYTHONPATH=tests/hastub python3 harnesses/g1_reconfiguration_flow.py [--perturb]` -> Q2 holds: has_step=1; 4 arms; create_entry_arms=0 non_abort_arms=0 undeclared=0 over strings.json + 6 translations; wrong_entry_writes=0 second_screen_lost=0 reload_on_success=3/3; perturbation (drop reconfigure_successful) undeclared 0->3.
- repair-issues: `PYTHONPATH=tests/hastub python3 harnesses/g2_repair_issues.py` -> sites=34 sites_unresolved=0 sites_no_translation=0 (perturb: drop fi pump_write_ignored -> 1) fixable_without_fix_flow=0; only switch_lost lacks a delete among persistent issues
- diagnostics: `PYTHONPATH=tests/hastub python3 harnesses/g2_diagnostics.py --perturb` -> cells=24 crashes=0 (perturb plan raise -> 24) missing_sections=0; no device diagnostics, not required; other aspects reported only as a count to the owner channel
- entity-translations: `PYTHONPATH=tests/hastub python3 harnesses/g3_entity-translations.py [--perturb]` -> violations=0 over 91 entities x 7 catalogues; perturb 0 -> 8
- icon-translations: `PYTHONPATH=tests/hastub python3 harnesses/g3_icon-translations.py [--perturb]` -> violations=0 (every entity has a valid icons.json default, no icon/_attr_icon in any MRO, state keys are real options); perturb 0 -> 2
- entity-device-class: `PYTHONPATH=tests/hastub python3 harnesses/g3_entity-device-class.py` -> unit_mapped_no_class=9: 6 currency MEASUREMENT sensors (MONETARY needs TOTAL) and 2 kWh forecasts (ENERGY needs TOTAL*) justified; 9th is D10-k2-3
- entity-disabled-by-default: `PYTHONPATH=tests/hastub python3 harnesses/g3_entity-disabled-by-default.py [--perturb]` -> disabled_default=20 of 91; perturb 20 -> 19; no violation the rule text requires
- entity-category: `PYTHONPATH=tests/hastub python3 harnesses/g3_entity-category.py` -> 23 sensors + 3 binary sensors DIAGNOSTIC; sensor_config_category=0; controls primary; only D10-k2-5 raised
- exception-translations: `PYTHONPATH=tests/hastub python3 harnesses/g4_exception-translations.py [--perturb]` -> 45 sites / 99 (site,key) pairs: untranslated_sites=0 unresolved_sites=0 missing_key_pairs=0 placeholder_mismatch=0 declared_never_raised=0 of 79; perturb 0->1 on three counters
- docs-supported-functions (services): `PYTHONPATH=tests/hastub python3 harnesses/g4_docs-supported-functions.py` -> 18 registered services: undocumented_services=0 undocumented_service_fields=0 of 99; README counts match
- docs-data-update: `PYTHONPATH=tests/hastub python3 harnesses/g4_docs-data-update.py` -> update_interval_min=30; 10 doc statements, doc_default_mismatch=0, doc_range_mismatch=0; perturb (15 min default) 0->10
- docs-examples: `PYTHONPATH=tests/hastub python3 harnesses/g4_docs-examples.py` -> 5 blueprints, 39 references: yaml_invalid=0 unresolved_services=0 bad_select_options=0 unresolved_entities=0 unresolved_events=0 unresolved_attributes=0; perturb 0->1
- docs-supported-devices: `PYTHONPATH=tests/hastub python3 harnesses/g4_docs-lookups.py` -> README '## Supported heat pumps and controls' located; claim_mismatch=0
- docs-known-limitations: `PYTHONPATH=tests/hastub python3 harnesses/g4_docs-lookups.py` -> README '## Known limitations' located; claim_mismatch=0; perturb (FREQ_WRITE_MIN_INTERVAL_S=600) 0->1
- docs-troubleshooting: `PYTHONPATH=tests/hastub python3 harnesses/g4_docs-lookups.py` -> README '## Troubleshooting' covers all 36 issue titles; claim_mismatch=0; perturb 0->1
- docs-use-cases: `PYTHONPATH=tests/hastub python3 harnesses/g4_docs-lookups.py` -> README '## What it does' located; no executable claim in scope

## Coverage gaps and leads

- devices: configuration_url homeassistant://config/config_entries/entry/<id> route not verified (stub has no frontend).
- reconfiguration-flow: possible double reload (update listener + explicit async_reload, config_flow.py:2935-2942) not measurable with the stub's no-op add_update_listener.
- reconfiguration-flow: async_set_unique_id(raise_on_progress=True) 'already_in_progress' abort is undeclared in strings.json config.abort; stub has no flow manager to reach it.
- Lead (bronze has-entity-name owner, seat s1): entity.py _pin_identity hardcodes object_id 'heat_pump_optimizer_<key>' for every entry; second entry relies on HA's _2 suffix.
- diagnostics: HA's ExtendedJSONEncoder/diagnostics writer is emulated (stub carries neither); the Infinity claim (finding on diagnostics) rests on HA writing with json.dumps allow_nan default True.
- diagnostics: the debug-bundle replay half built from real recorder history was not driven (recorder history API is stubbed).
- repair-issues: actionability judged from delivered text for the drift site only; store_version/store_version_newer and solve_worker_fallback are borderline and not claimed.
- repair-issues: HA-core removal of a domain's issues on config-entry removal not checked; async_remove_entry deletes none itself.
- entity rules: readings come from tests/hastub; device-class/state-class legality taken from the stub's DEVICE_CLASS_STATE_CLASSES mirror. At the hacs.json floor (2025.6.0) _TEMPERATURE_DELTA reads None, so the RoomSpreadSensor fix takes effect from HA 2025.11 like its siblings.
- entity-disabled-by-default: the solve-dependent census of enabled-but-unavailable entities (tests/entities.py #1335) was not re-derived.
- docs-supported-functions: 'described' means a table first cell or bold term; an entity described only in prose under another name would count as undocumented (the 3 reported were checked by hand).
- docs-troubleshooting: README claim 'Each clears itself once the cause is gone' not verified per issue key (57 keys); the repair-issues finding shows one counterexample (dhw_disinfection_switch_lost).
- docs-data-update: Open-Meteo 20-min minimum refresh and price-fetch cadence are undocumented; no stated claim contradicted, so not a finding.
- docs-examples: nested .expires_at read in notify_on_manual_plan not driven at runtime.
- exposure: README.md and docs/{configuration,how-it-works,heat-curve,automations}.md read (D10 docs rules).

## Notes

- Harnesses are in `harnesses/`; run each from the baseline export root with `PYTHONPATH=tests/hastub python3 harnesses/<name>.py [flag]` (the g3_* harnesses import the sibling `g3_enum.py`). Every finding's two readings were re-run by the slice seat and reproduced.
- Security/privacy (DX0) findings: count in DX0 line below; none are on this ref.
- DX0 count: 0
