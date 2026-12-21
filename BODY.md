Implements `R12-SEAM-entity-metadata` per approved design `cdc0068ede8bd0fb5e51b6218b7c3ba8314b1f29` (`design-verdict/R12-SEAM-entity-metadata` `3cf8c66edb4e`), `ADR-R12-011`, and `ADR-R12-029`.

Closes #4363
Closes #4364
Closes #4365
Closes #4366
Closes #4471
Closes #4472
Closes #4473
Closes #4474
Closes #4740
Closes #4768

Summary of changes:
- Drop reserved `"unknown"` from `OPTIMIZATION_MODE_STATES`, `HEAT_PUMP_ACTION_STATES`, `icons.json`, and all 7 catalogues; return `None` when coordinator data or mode is missing (`const.py`, `sensor.py`; `#4363`).
- Convert `PredictiveInsightSensor` to `SensorDeviceClass.ENUM` with `PREDICTIVE_INSIGHT_STATES = ("no_forecast", "solar_anticipation", "pre_heating", "normal")`, state icons, and distinct localized labels across all 6 shipped languages; return `None` when `coordinator.data` is absent (`sensor.py`, `icons.json`, `strings.json`, `translations/{da,de,en,fi,nb,sv}.json`; `#4472`).
- Add `hybrid_source.STATE_AVAILABILITY_UNKNOWN = "availability_unknown"` for `STATES` and `sensor_value(data)` while keeping `REASON_UNKNOWN = "unknown"` unchanged for `availability_reason()`, `_UNMODELLED`, `FREEZE_REASONS`, and `freeze_reason.state.unknown` (`#4363`, `dr-7`).
- Rename `duty_ledger` verdict `"unknown"` to `"unmeasured"` while admitting legacy persisted `"unknown"` rows via `STORED_VERDICTS` and `VERDICT_ALIASES` in `store.py` and `duty_ledger.restored_row` without quarantine; preserve `start`/`bounded` validation and keep `arbiter_record._STORE_MINOR_VERSION = 2` (`#4363`, `dr-3`).
- Set `RoomSpreadSensor._attr_device_class = _TEMPERATURE_DELTA` (`#4471`).
- Categorise `ResetComfortWeightButton` and `ResetHeatLossButton` as `EntityCategory.CONFIG` and `DebugFinalizeButton` as `EntityCategory.DIAGNOSTIC` with collector-tracked `entity_registry_enabled_default` (`button.py`; `#4473`, `#4366`). Record `EntityCategory.CONFIG` at HA floor `2025.6.0` via `tests/ha_floor.py record`.
- Add neutral `default` + `state.on` icons for `external_heat_source`, `input_problem`, `mold_floor_breach`, and `open_window_detected` (`icons.json`; `#4474`).
- Rename `sensor.hybrid_source` display name across all 7 catalogues to avoid colliding with `switch.hybrid_source` (`#4364`), and set `DeviceInfo.name = self.entry.title or "Heat Pump Optimizer"` in `coordinator.py` while keeping `entity_id`s on the fixed prefix per `ADR-R12-011` (`#4365`).
- Update `README.md`, `docs/configuration.md`, `docs/setup.md`, `dev/audit/rounds/round4/D6/claims.py` (`C6`/`C7`: `20 -> 21` disabled by default, regenerated `claims.json` and `claims.md`), 6 `tests/golden/coord_*.json` leaves, and `tests/golden/claimed_drift.txt`.
- Add `dr-1` explicit `_mk` + undeclared-state null control, `dr-4` `HybridSourceSensor`/`DutyStepSensor` enum/translation/ValueError checks, and `#4740`/`#4768` class sweeps with null controls in `tests/entities.py`.
- Leave `sensor.py:875` (`SolarIrradianceSensor.extra_state_attributes`, `dr-2`) and `entity.py:_pin_identity` (`ADR-R12-011`) untouched. Keep `sensor.py` at `-3` net LOC, `const.py` at `-6` net LOC, and `coordinator.py` at `0` net LOC.
- Drop the 11 stale `tests/mutation_ledger/killed_by/` pins whose old lines were replaced in `duty_ledger.py`, `hybrid_source.py`, and `sensor.py` (`b8ec284cadcd`); merge `origin/main` `dab453011540` cleanly (`ledgermerge` `module_excess_loc=21531`, `class_excess_loc=16391`, `max_class_loc=7433`).

## Head

e844b1fd9dd53ed88d13459d0836dfd19eb892ce

Base (`origin/main`): `dab453011540` (initially branched from `89df4c1b29d87e25e92ff3b0a435cff51c461535`; code `fcedbe27d8e1`, stale-pin cleanup `b8ec284cadcd`, structure record `96f2ebc9a83e`, merge `e844b1fd9dd5`, measured `2026-12-21T23:51Z`).

## Mutation proof

Run with `tools/audit/seat/mutant_run.py --probe --diff origin/main...HEAD` (and targeted inline checks for lines killed by `tests/entities.py`):

- `PROOF custom_components/heatpump_optimizer/duty_ledger.py:234 LINE_REVERT: killed by tests/block_duty.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/duty_ledger.py:250 LINE_REVERT: killed by tests/block_duty.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/store.py:670 LINE_REVERT: killed by tests/block_duty.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/duty_ledger.py:250 GUARD_OFF: killed by tests/block_duty.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/duty_ledger.py:253 GUARD_OFF: killed by tests/block_duty.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/duty_ledger.py:256 RETURN_DEL: killed by tests/block_duty.py, which the diff changed; green on the head and on an inert edit`
- `hybrid_source.py:91 LINE_REVERT`: killed by `tests/features_surface.py` (rc=0 -> rc=1; `mutant_run.py --probe` rule A marks `VACUOUS` only because `features_surface.py` was not modified in this diff).
- `hybrid_source.py:557 GUARD_OFF`: killed by `tests/features_model.py` (rc=0 -> rc=1; `mutant_run.py --probe` rule A marks `VACUOUS` only because `features_model.py` was not modified in this diff).
- `sensor.py:1411 RETURN_DEL`: killed by `tests/typing_ruler.py` (rc=0 -> rc=1; `mutant_run.py --probe` rule A marks `VACUOUS` only because `typing_ruler.py` was not modified in this diff).
- Targeted inline revert checks (all pass on HEAD, fail when mutated): `coordinator.py:4305 LINE_REVERT` (entry title `"North"`), `sensor.py:1411 LINE_REVERT` (`None` on `data=None`), `sensor.py:798 STMT_DEL` (`_TEMPERATURE_DELTA`), `sensor.py:468 RETURN_DEL` (`"auto"`), `sensor.py:940 RETURN_DEL` (`"eco"`), `button.py:302 RETURN_DEL` (collector `False`/`True`), `hybrid_source.py:559 RETURN_DEL` (`"availability_unknown"`).

## Null control

- Failing-tests-first run before production edits failed on `RoomSpreadSensor._attr_device_class` (`None != 'temperature_delta'`), `PredictiveInsightSensor` (`'no forecast' != 'no_forecast'`), and `AttributeError: module 'heatpump_optimizer.sensor' has no attribute 'PREDICTIVE_INSIGHT_STATES'`.
- Unmodified `origin/main` (`89df4c1b29`) baseline harness readings: `state_reserved_word=27`, `avail_true_none=303`, `dup_name_global_{da,de,en,fi,nb,sv}=1`, `friendly_name_collisions=84`, `device_name_ignores_conf_name=2`, `requested_entity_id_collisions=84`, `option_gated_enabled_dead=1`, `enabled_default=64`, `ordinary_enabled_dead=5`, `temp_unit_without_temp_class=1`, `unit_mapped_no_class=9`, `closed_set_delivered_states=5`, `closed_set_undeclared_states=5`, `closed_set_untranslated_state_entries=35`, `learner_maintenance_buttons_uncategorised=3`, `uncategorised_total=65`, `stateful_dc_frozen=4`.
- Under `ADR-R12-011`, two entries with equal titles keep `friendly_name_collisions=84` and `requested_entity_id_collisions=84` (fixed object-id prefix verified by `tests/doc_claims.py`).
- Each new sweep in `tests/entities.py` (`#4740`, `#4768`) carries an in-memory planted null control that fails when violated; `hybrid_source.REASON_UNKNOWN` and `freeze_reason.state.unknown` remain `"unknown"` across all 7 catalogues (`dr-7`).
- Legacy persisted `"unknown"` duty rows migrate to `"unmeasured"` without quarantine while invalid (`"pending"`), off-grid, and clamped future `"unknown"` rows remain rejected.

## Figures

- `$EXPORT/d8k1/harness/follow.py --rows` (`origin/r12pre/find/D8-k1` `47b6e5cc7c78`, sha1 `7befcb2ee91eea661716ee218f9d9095cafedbd1`): `entity_cells=2256 readings=4512`, `state_reserved_word 27 -> 0`, `avail_true_none 303 -> 330` (`+27`, `dr-5`), `none_where_source_avail=0`, `none_where_source_unavail=0`, `avail_false_data=0`, `not_following=53`, `moved_without_source=29`, `unmapped_state=13`, `attr_numeric_string=0`, `attr_impossible=0`, `attr_none_where_key=106`.
- `$EXPORT/d8k2/harness/m3.py` (`origin/r12pre/find/D8-k2` `7f1ca3232762`, sha1 `00a3bb24d8c67e3fdb8cbad5db660bc4c73dee20`): `dup_name_global_{da,de,en,fi,nb,sv} 1 -> 0`, `family_split_{da,de,en,fi,nb,sv}=0`, `dup_entity_id=0`, `dup_state_text=0`, `id_family_split=0`, `option_untranslated=0`, `state_orphan=0`, `untranslated=0`.
- `$EXPORT/d8k2/harness/two_entries.py` (`origin/r12pre/find/D8-k2` `7f1ca3232762`, sha1 `638a058f619e73042714846c16a227789944f4f4`): `entities_per_entry=84,84`, `friendly_name_collisions 84 -> 0`, `device_name_ignores_conf_name 2 -> 0`, `requested_entity_id_collisions=84` (`ADR-R12-011`).
- `$EXPORT/d8k3/harness/roster.py` (`origin/r12pre/find/D8-k3` `847b353897fb`, sha1 `33ddd3c81c2bb58744f18a80a92f902f40ebd59a`): `option_gated_enabled_dead 1 -> 0`, `enabled_default 64 -> 63`, `ordinary_enabled_dead 5 -> 4`, `debug_alive_but_disabled=0`, `entities_total=84`, `ha_visible_marker=0`.
- `$EXPORT/d10k2/harnesses/g3_entity-device-class.py` (`origin/r12pre/find/D10-k2` `8401f8c88dbc`, sha1 `c565df1f6120ea3ec2830bca030d3a01d3460341`): `entities=91`, `temp_unit_without_temp_class 1 -> 0`, `unit_mapped_no_class 9 -> 8`, `closed_set_delivered_states 5 -> 4`, `closed_set_undeclared_states 5 -> 0`, `closed_set_untranslated_state_entries 35 -> 0`.
- `$EXPORT/d10k2/harnesses/g3_entity-category.py` (`origin/r12pre/find/D10-k2` `8401f8c88dbc`, sha1 `c2e4f0690b5b28de1023ece657b20936588bf847`): `entities=91`, `learner_maintenance_buttons_uncategorised 3 -> 0`, `sensor_config_category=0`, `uncategorised_total 65 -> 62`.
- `$EXPORT/d10k2/harnesses/g3_icon-translations.py` (`origin/r12pre/find/D10-k2` `8401f8c88dbc`, sha1 `7b9f63381b7d5b897dceac2a44c0602932557637`): `entities=91`, `stateful_dc_frozen 4 -> 0`, `violations=0`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (21/21 ok, 0 raises; `module_excess_loc=21531`, `class_excess_loc=16391`, `max_class_loc=7433`, `const_modules_over_50=4`, `seam_cut_total=416`). `git diff --numstat`: `sensor.py` `+11/-14` (`-3` net), `const.py` `+7/-13` (`-6` net), `coordinator.py` `+1/-1` (`0` net).
- `python3 tools/audit/archscore/vector.py .`: `coord_footprint=2520`, `family_splits=0`, `shape_copies 29 -> 27`, all other metrics unchanged.
- `python3 tests/ha_floor.py record && python3 tests/ha_floor.py check`: `RECORDED tag=2025.6.0 answers=222 true=199 false=23 undecidable=0`; `RESULT checked=161 missing=0 unrecorded=0 undecidable=0`.
- `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py`: `claims_extracted=125`, `claims_checked=125`, `claims_true=123`, `claims_false=0`, `claims_stale=0`, `claims_unverifiable=2`.
- `GOLDEN_MODE=drift` (6 `coord_*` captures diffed `origin/main` vs `HEAD`): every one of `coord_all_features`, `coord_dhw`, `coord_grid_fee`, `coord_minimal`, `coord_pv_forecast_sensor`, `coord_two_zone` moves only on `sensors.heat_pump_action.native_value: 'unknown' -> None` and `sensors.predictive_insight.native_value: 'no forecast' -> 'no_forecast'`.
- Test suites: `tests/entities.py` (`ALL 3250 ENTITY CHECKS PASSED`), `tests/block_duty.py` (`ALL 283 BLOCK DUTY CHECKS PASSED`), `tests/doc_claims.py` (`ALL 476 checks PASSED`), `tests/features_surface.py` (`ALL 842 FEATURE CHECKS (surface) PASSED`), `tests/features_model.py` (`ALL 323 FEATURE CHECKS (MODEL SEAM) PASSED`), `tests/debug_collect.py` (`ALL 200 DEBUG COLLECT CHECKS PASSED`), `tests/typing_ruler.py` (`ALL 12 typing-ruler source checks PASSED`), `tests/arch_score_head.py` (`ALL 18 ARCHITECTURE SCORE HEAD CHECKS PASSED`), `tests/harness_headers.py` (`ALL 112 HARNESS HEADER CHECKS PASSED`), `node tests/md_tables.mjs` (`doc_files_checked=8`, `0` swallowed/orphaned/misrendered), `tests/env_drift.py --claims-only` (`claims hygiene: origin/main ok`).
- D12 setup matrix: ordinary install (`device_info.name == "Heat Pump Optimizer"`, `DebugFinalizeButton` disabled/`DIAGNOSTIC`, `heat_pump_action`/`optimization_mode`/`predictive_insight` `None` before data); two entries with distinct titles (`friendly_name_collisions=0`) vs equal titles (`friendly_name_collisions=84`); `CONF_DEBUG_COLLECT=True` (`DebugFinalizeButton` enabled at setup); room list (`_TEMPERATURE_DELTA`); `hybrid_source_enabled=True` (`"availability_unknown"`, unique sensor display name in 6 languages); `pump_duty_mode != "off"` (`"unmeasured"`, legacy `"unknown"` migration); `predictive_info` (all 4 ENUM states + `None`); 4 stateful binary sensors (`default` neutral + `state.on` active).

## Red checks

- `tests / mutation` at e844b1fd9dd5: red by construction on the 6 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push.

## Unpinned sites

6 added unpinned sites reported by `tools/pr/ci_predict.py --base origin/main` (to be pinned by `mutation-autofix` on PR open):
- `custom_components/heatpump_optimizer/duty_ledger.py:250 GUARD_OFF`: `PROOF` killed by `tests/block_duty.py`.
- `custom_components/heatpump_optimizer/duty_ledger.py:253 GUARD_OFF`: `PROOF` killed by `tests/block_duty.py`.
- `custom_components/heatpump_optimizer/duty_ledger.py:256 RETURN_DEL`: `PROOF` killed by `tests/block_duty.py`.
- `custom_components/heatpump_optimizer/hybrid_source.py:557 GUARD_OFF`: killed by `tests/features_model.py`.
- `custom_components/heatpump_optimizer/hybrid_source.py:559 RETURN_DEL`: killed by `tests/entities.py` and targeted inline assertion (`"availability_unknown"`).
- `custom_components/heatpump_optimizer/sensor.py:1411 RETURN_DEL`: killed by `tests/typing_ruler.py`.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
