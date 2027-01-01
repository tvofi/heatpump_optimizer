# Round 13 Audit Report — D4-s2-twin (`D4.M2`)

- **Seat:** `D4-s2-twin` (scope `D4-s2`, model `neon-high`)
- **Dimension:** `D4` — UI/UX (`D4.M2`: config flow, options flow, repair flows, blueprints, translations, services metadata, card config editors)
- **Baseline SHA:** `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`
- **Machine:** 4 vCPU x86_64 Linux container (box B6, light seat)
- **Exposure:** none (no prior round reports, issues, PRs, or paired finder output read)

## Method and Denominator

- Scope resolution (`check_scopes.py --scopes dev/audit/config/scopes.json --ref 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894 --seat D4-s2`): 33 files under `D4.M2`.
- Dimension-wide card-render enumerator: `node tests/card_drift.mjs --list` (50 states) × 6 languages (`da,de,en,fi,nb,sv`) = 300 state-language pairs (M1/M3 scope).
- `D4.M2` enumerator (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D4/s2-twin/enumerate_m2.py`): **130** items (`25 config_step`, `48 options_step`, `4 repair_flow`, `26 blueprint_input`, `7 translation` catalogues, `18 service` definitions, `2 card_editor` classes). All **130 / 130** were examined (`not_reached: []`).

### Redispatched items from round 12

| ID | State | Resolution |
|---|---|---|
| `C1` | `examined` | `www/heatpump-optimizer-card.js` contains `HeatpumpOptimizerCardEditor` and `HeatpumpOptimizerProcessCardEditor` (`ha-form` config editors). Schema, defaults, `CONFIG_CHECKS`, and all 24 `editor.*` keys across all 6 languages were checked (0 missing translations; `CONFIG_CHECKS.hours` rejects `NaN` and out-of-range values). Visual rendering/layout stays with M1/M3. |
| `C2` | `not_reached` | No Home Assistant frontend or upstream `homeassistant.helpers.selector` package is installed locally. `tests/hastub`'s `NumberSelector` was compared against `voluptuous.Range` (`voluptuous 0.16.0`) and reported in `D4-s2-77`. |
| `C3` | `not_reached` | Round 12 first-cut report archive is outside this seat's isolated baseline view; a fresh full pass over all 130 M2 items was executed instead. |

## Findings Summary

| ID | Severity | Class | Stop rule | Metric | Baseline → Perturbed | Harness |
|---|---|---|---|---|---|---|
| `D4-s2-71` | medium | `I5` | bug | stale/wrong page names in `options.error` (6 langs) | `12 → 6` (`en`: `2 → 1`) | `h_stale_page_refs.py` |
| `D4-s2-72` | medium | `N-untranslated-splice` | bug | hardcoded English assistant UI chrome slots (5 non-en langs) | `30 → 25` | `h_assistant_untranslated.py` |
| `D4-s2-73` | medium | `new` | bug | `assistant_brief_failed` rendering `refused_fields="-"` | `1 → 0` | `h_assistant_brief_error.py` |
| `D4-s2-74` | low | `I5` | hygiene | blueprints claiming fixed ids without `_2` qualification | `3 → 2` | `h_blueprint_entry_id_claims.py` |
| `D4-s2-75` | low | `N-copy-style` | hygiene | `services.yaml` select fields lacking `translation_key` | `8 → 7` (of 9) | `h_services_select_translations.py` |
| `D4-s2-76` | medium | `new` | hygiene | mislabelled fields in `options.step.entities` sections | `12 → 9` | `h_entities_section_grouping.py` |
| `D4-s2-77` | low | `P1` | bug | `tests/hastub` `NumberSelector` accepting `NaN` (`175/175`) | `175 → 0` (`5 → 0` flows) | `h_nan_numeric_stub.py` |

## Findings Detail

### `D4-s2-71` — Stale/wrong options page names in `options.error` (all 6 languages)
- `freq_control_needs_modulating` directs users to `"House and heating system"` (no page has that title); `compressor_modulation` lives on `thermal_model` (`"Thermal model (expert)"`).
- `flow_meter_needs_probes` directs users to `"the heat pump page"`; `heat_pump_supply_temp_entity` and `heat_pump_return_temp_entity` live on `entities_pump` (`"Heat pump telemetry"`).
- Both errors were triggered live on `HeatPumpOptimizerOptionsFlow.async_step_entities_metering`, and all 6 language files carry the stale phrases (12 occurrences total; perturbing `freq_control_needs_modulating` to the actual `thermal_model` title drops the count from `12` to `6` and `en` from `2` to `1`).

### `D4-s2-72` — Hardcoded English UI chrome in AI setup assistant
- Across `da`, `de`, `fi`, `nb`, and `sv`, `options.step.assistant.description` translates the middle paragraph while `assistant_flow.py` injects 6 hardcoded English UI chrome strings (`export_banner`, `brief_err_summary`, `review_banner`, `review_header` `"Proposed changes:"`, `staged_banner`, and `empty_summary`), plus `"\nRefused:"` in `_format_review_summary`.
- Excludes `assistant.render_tuning_prompt`, which is documented as a fixed-English LLM prompt.
- Patching `_format_review_summary` to localize `"Proposed changes:"` drops `english_ui_slots_non_en` from `30` to `25`.

### `D4-s2-73` — `assistant_brief_failed` renders `"Stored value to check: -"` on non-field failures
- When `build_entry_brief` raises a non-`StoredValueError` `ValueError` (such as exceeding the 8192 B brief cap), `assistant_flow.brief_failure` returns `{"refused_fields": "-"}`.
- Formatted with `options.error.assistant_brief_failed`, the user sees: `"Could not build the tuning brief for this configuration. Stored value to check: -. Correct it and try again."` (violating `D4-criteria.md` F3).
- Patching `brief_failure` to return a descriptive reason drops `placeholder_dash_errors` from `1` to `0`.

### `D4-s2-74` — Three blueprints omit second-entry `_2` entity-id qualification
- `charge_ev_from_grid_headroom.yaml:headroom_sensor`, `notify_on_manual_plan.yaml:plan_sensor`, and `notify_wood_cheaper_window.yaml:wood_sensor` state entity ids are fixed regardless of the entry name without noting that a second config entry gets `_2` suffixes, unlike `economy_mode_on_price_peak.yaml:price_sensor` (`entity.py` emits the same `object_id` from `translation_key`, so HA appends `_2` on a second entry).
- Qualifying one description in memory drops the count from `3` to `2`.

### `D4-s2-75` — Eight `services.yaml` select fields omit `translation_key`
- Only `factory_reset.scope` declares `translation_key: factory_reset_scope`. The other 8 select fields (`set_boost.channel`, `set_mode.mode`, `apply_topology.tank_coupling`, `apply_topology.pump_inlet`, `apply_topology.dhw_exchanger`, `restore_learned_snapshot.source`, `reset_heat_loss_learners.learners`, `debug_collect.action`) expose raw internal enum tokens across all 6 languages.
- Wiring `set_mode.mode` to a `translation_key` in memory drops the count from `8` to `7`.

### `D4-s2-76` — Mislabelled sections on `options.step.entities` (`D4-criteria.md` I1)
- Section `credentials` (`"Account and weather"`) contains 3 electricity-price fields (`price_entity`, `price_vat`, `price_surcharge`) and zero account or weather fields.
- Section `indoor` (`"Room temperatures"`) contains `outdoor_temp_entity` and 8 space set-point control/limit fields alongside only `indoor_temp_entity`.
- Three pages also render 13–19 ungrouped flat fields (`entities_pump`: 19, `heat_curve`: 14, `thermal_model`: 13).
- Moving the 3 price rows out of `credentials` drops `mislabelled_entities_fields` from `12` to `9`.

### `D4-s2-77` — `tests/hastub` `NumberSelector` accepts `NaN` and downstream validators omit `isfinite`
- `tests/hastub/homeassistant/helpers/selector.py:NumberSelector.__call__` uses `value < minimum` / `value > maximum`, accepting `"nan"` on all **175 / 175** numeric fields, whereas `voluptuous.Range` (`voluptuous 0.16.0`) raises `RangeInvalid` on `float("nan")`.
- Driven through the stub, 5 / 5 tested flows (`temperature`, `building_extras`, `dhw`, `thermal_model`, `zone_group`) accept and store `NaN` because their validators lack `math.isfinite` (unlike `scenario_offer._finite_field`).
- Upstream HA core `helpers/selector.py` is not installed in this environment, so this finding records the stub/instrument divergence plus the downstream defence-in-depth gap.
- Wrapping `NumberSelector.__call__` to reject non-finite values drops `nan_accepted_fields` from `175` to `0` and `nan_persisted_flows` from `5` to `0`.

## Non-Findings and Known-Open Re-Checks

Executed via `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D4/s2-twin/h_m2_known_and_coverage.py`:
- **Known open `D4-s2-04` still reproduces:** `d4_s2_04_reproduces=1` (`two_zone_mode=None`, `two_zone_from_config=True` after submitting `form["data_schema"]({})` on `async_step_zones`).
- **Known open `D4-s2-02` no longer reproduces:** `d4_s2_02_reproduces=0` (`de.json` `exceptions.run_optimization_no_prices` reads `{entry_ids}`).
- **Known open `D4-s2-03` no longer reproduces:** `d4_s2_03_reproduces=0` (`translation_literal_escapes=0` across `strings.json` and all 6 translations).
- **Known open `D4-s2-06` no longer reproduces:** `d4_s2_06_reproduces=0` (`thermal_model_zones.description` contains `{preset_warning}` and the flow supplies it).
- Translation key parity: `translation_key_diffs=0`.
- `F4` (`data_description` present for all config/options fields): `f4_missing_desc=0`.
- `I2` shortest setup path: 5 pages (`user` → `price_tibber`/`price_sensor` → `user_sensors` → `finish_setup` → `setup_overview` → `create_entry`); `i2_user_step_required_free_values=0` (`price_tibber` asks for a Tibber API token; `price_sensor` uses an `EntitySelector`).
- `I3` blueprint metadata: `i3_blueprint_inputs=26`, `i3_missing_meta=0` (all inputs have non-empty `name` and `description`).
- `C1` card editor i18n: `card_editor_langs=6`, `card_editor_keys=24`, `card_editor_missing_i18n=0`.
- `services.yaml` numeric bounds match `config_flow.option_range` on overlapping keys; `icons.json` covers all 18 services.

## Harnesses

All runnable from repo root with `PYTHONPATH=tests/hastub python3 <path>`:
- `dev/audit/rounds/round13/D4/s2-twin/enumerate_m2.py`
- `dev/audit/rounds/round13/D4/s2-twin/h_stale_page_refs.py`
- `dev/audit/rounds/round13/D4/s2-twin/h_assistant_untranslated.py`
- `dev/audit/rounds/round13/D4/s2-twin/h_assistant_brief_error.py`
- `dev/audit/rounds/round13/D4/s2-twin/h_blueprint_entry_id_claims.py`
- `dev/audit/rounds/round13/D4/s2-twin/h_services_select_translations.py`
- `dev/audit/rounds/round13/D4/s2-twin/h_entities_section_grouping.py`
- `dev/audit/rounds/round13/D4/s2-twin/h_nan_numeric_stub.py`
- `dev/audit/rounds/round13/D4/s2-twin/h_m2_known_and_coverage.py`

## Unfinished

- No Home Assistant frontend or HA core package is installed locally, so UI rendering and upstream `homeassistant.helpers.selector.NumberSelector` NaN handling could not be executed directly (`C2`).
- Round 12 first-cut report archive is outside this seat's view (`C3`); a fresh full pass over all 130 M2 items was executed instead.
