# Design: `R12-SEAM-entity-metadata`

- **Group:** `R12-SEAM-entity-metadata` (lane `CORE`, kind `defect`, size `L`, `after: []`)
- **Issues:** `#4363` (`D8-k1-4`), `#4364` (`D8-k2-1`), `#4365` (`D8-k2-2`), `#4366` (`D8-k3-2`), `#4471` (`D10-k2-5`), `#4472` (`D10-k2-6`), `#4473` (`D10-k2-7`), `#4474` (`D10-k2-8`); class roll-ups `#4740` (`R12-N-entity-metadata`), `#4768` (`R12-N12-duplicate-display-name`)
- **Base SHA (`origin/main`):** `89df4c1b29d87e25e92ff3b0a435cff51c461535` (no predecessor handoff)
- **Plan / ADR:** `origin/plan/r12` `dd41518ab807d4b350b464bc223a22786fb45738` — `dev/audit/rounds/round12/plan/PLAN.md`, `ADR-R12-011`, `ADR-R12-029`
- **Roster path corrections:** Draft `files` lists `icons.js` and `strings.js`; actual tree paths are `custom_components/heatpump_optimizer/icons.json` and `custom_components/heatpump_optimizer/strings.json`. Additional files required by the owning seams and pins are listed under **Exact Edits Planned**.

## 1. Baseline Harness Readings (`89df4c1b29`)

All 8 member findings reproduce at `89df4c1b29`:

| Issue | Harness (`REVERIFY.tsv` ref) | Baseline reading at `89df4c1b29` |
|---|---|---|
| `#4363` | `r12pre/find/D8-k1` `follow.py --rows` | `entity_cells=2256`, `readings=4512`, `state_reserved_word=27` (all `sensor.heat_pump_action@c1` `'unknown'`) |
| `#4364` | `r12pre/find/D8-k2` `m3.py` | `dup_name_global_{da,de,en,fi,nb,sv}=1` (`sensor.hybrid_source` vs `switch.hybrid_source`) |
| `#4365` | `r12pre/find/D8-k2` `two_entries.py` | `entities_per_entry=84,84`, `friendly_name_collisions=84`, `device_name_ignores_conf_name=2`, `requested_entity_id_collisions=84` |
| `#4366` | `r12pre/find/D8-k3` `roster.py` | `option_gated_enabled_dead=1` (`button.heat_pump_optimizer_learning_finalize_debug`), `ha_visible_marker=0`, `enabled_default=64`, `debug_alive_but_disabled=0` |
| `#4471` | `r12pre/find/D10-k2` `g3_entity-device-class.py` | `entities=91`, `temp_unit_without_temp_class=1` (`room_temperature_spread`), `unit_mapped_no_class=9` |
| `#4472` | `r12pre/find/D10-k2` `g3_entity-device-class.py` | `closed_set_delivered_states=5`, `closed_set_undeclared_states=5`, `closed_set_untranslated_state_entries=35` |
| `#4473` | `r12pre/find/D10-k2` `g3_entity-category.py` | `learner_maintenance_buttons_uncategorised=3`, `sensor_config_category=0`, `uncategorised_total=65` |
| `#4474` | `r12pre/find/D10-k2` `g3_icon-translations.py` | `stateful_dc_frozen=4` (`input_problem`, `external_heat_source`, `open_window_detected`, `mold_floor_breach`), `violations=0` |

## 2. Owning Seams and Routed Decision

One owner per concern (`tests/seam_map.json`, `fixer.md` step 17); no production module gains a `homeassistant` import, and `coordinator.py` retains `device_info` (`seam_map.json`: `"device_info": "core"`):

| Concern | Owning module / artifact | Callers / consumers only |
|---|---|---|
| Shared ENUM option tuples (`OPTIMIZATION_MODE_STATES`, `HEAT_PUMP_ACTION_STATES`) | `custom_components/heatpump_optimizer/const.py` | `sensor.py`, `tests/entities.py`, `tests/doc_claims.py`, `tests/features.py` |
| Sensor device classes, options, `native_value` no-data returns | `custom_components/heatpump_optimizer/sensor.py` | Home Assistant platform, `tests/entities.py` |
| Hybrid sensor ENUM state token (`STATE_AVAILABILITY_UNKNOWN`) | `custom_components/heatpump_optimizer/hybrid_source.py` | `sensor.py:HybridSourceSensor`, `tests/features_surface.py` |
| Duty verdict token (`"unmeasured"`) & legacy row load alias | `custom_components/heatpump_optimizer/duty_ledger.py` + `store.py` schema choice | `arbiter_record.py`, `sensor.py:DutyStepSensor`, `pump_arbiter.py` |
| Button `entity_category` and dynamic `entity_registry_enabled_default` | `custom_components/heatpump_optimizer/button.py` | `debugger.collector_for`, Home Assistant platform |
| Binary-sensor two-state icons & predictive-insight state icons | `custom_components/heatpump_optimizer/icons.json` | Home Assistant frontend, `tests/entities.py` |
| Entity display names, ENUM state labels, config name description | `custom_components/heatpump_optimizer/strings.json` + `translations/{da,de,en,fi,nb,sv}.json` | Home Assistant frontend, `tests/entities.py`, `tests/doc_claims.py` |
| Entry device registry name (`DeviceInfo.name`) | `custom_components/heatpump_optimizer/coordinator.py:device_info` | `entity.py:HeatPumpOptimizerEntity.device_info` |

**Routed decision — `decision: owner` / `decision: orchestrator` (second-entry `entity_id`s, `#4365`):**
The draft roster brief reads *"and a second entry's names and entity_ids distinct from the first's"*, whereas `ADR-R12-011` (the group's approved shape) explicitly states under Alternatives: *"(b) Rename entity_ids for uniqueness. Refused: that breaks installs. Display names change and entity_ids do not."* Additionally, `entity.py:357-380` pins `heat_pump_optimizer_<lead><translation_key>` for language-independent card suffix matching and `tests/doc_claims.py:295` enforces `"the object-id prefix is the hard-coded literal, not entry.title"`. This design follows `ADR-R12-011`: `coordinator.py:4305` uses `self.entry.title or "Heat Pump Optimizer"` (`friendly_name_collisions: 84 -> 0`, `device_name_ignores_conf_name: 2 -> 0`), while `entity.py:_pin_identity` stays unchanged (`requested_entity_id_collisions` stays `84`; Home Assistant appends `_2` on registration; `unique_id` is already `f"{entry.entry_id}_{key}"`). If the owner wants distinct suggested `entity_id`s on a second entry, that requires amending `ADR-R12-011` and `tests/doc_claims.py:295` before modifying `entity.py`.

## 3. Minimal Clean Design & Exact Edits Planned

### A. No reserved `'unknown'` ENUM option + `PredictiveInsightSensor` as ENUM (`#4363`, `#4472`)
1. **`const.py:1829-1844`**: Drop `"unknown"` from `OPTIMIZATION_MODE_STATES` (`= OPERATION_MODES`) and `HEAT_PUMP_ACTION_STATES` (9 states). Trim the `"unknown"` fallback notes in both docstrings (net `<= 0` LOC).
2. **`sensor.py:466-470` (`OptimizationModeSensor`)**: Return `(_as_str(self.coordinator.data.get("mode")) or None) if self.coordinator.data else None`. Undeclared non-empty strings still pass through so HA ENUM validation raises `ValueError`.
3. **`sensor.py:937-949` (`HeatPumpActionSensor`)**: Return `(_as_str(_mapping(self.coordinator.data.get("current_action", {})).get("mode")) or None) if self.coordinator.data else None`. Trim obsolete comment at `:937-938`.
4. **`sensor.py:1382-1414` (`PredictiveInsightSensor`)**: Define module-local `PREDICTIVE_INSIGHT_STATES = ("no_forecast", "solar_anticipation", "pre_heating", "normal")` (matching `MODEL_STATUS_STATES` at `:2060`; zero new `.const` imports). Set `_attr_device_class = SensorDeviceClass.ENUM` and `_attr_options = list(PREDICTIVE_INSIGHT_STATES)`. Change `"no forecast"` (`:1403`) to `"no_forecast"`, and `"unknown"` (`:1414`) to `None`.
5. **`hybrid_source.py:71-93,554-556`**: Keep `REASON_UNKNOWN = "unknown"` for `availability_reason()`, `_UNMODELLED`, and `FREEZE_REASONS` (preserves `tests/features_model.py:3101` and attribute contracts). Add `STATE_AVAILABILITY_UNKNOWN = "availability_unknown"`, replace `REASON_UNKNOWN` with `STATE_AVAILABILITY_UNKNOWN` in `STATES`, and in `sensor_value(data)` return `STATE_AVAILABILITY_UNKNOWN` when `block.get("status") == REASON_UNKNOWN` (else `str(status)` if truthy, else `None`). Preserves the semantic distinction between "season switch unreadable" and `available=False` (no coordinator data).
6. **`duty_ledger.py:47-48,231,246` & `store.py:52,670`**: Rename verdict `"unknown"` (meaning *no power meter and no tank rise*, distinct from an empty log where `DutyStepSensor.available` is `False`) to `"unmeasured"` in `VERDICTS` and `step_verdict` (`:231`). Define `VERDICT_ALIASES = {"unknown": "unmeasured"}` and `STORED_VERDICTS = (*VERDICTS, *VERDICT_ALIASES)`. Use `STORED_VERDICTS` in `store.py:670` (`Domain("choice", choices=STORED_VERDICTS)`) so `QuarantiningStore` admits pre-upgrade persisted rows instead of quarantining them; in `duty_ledger.restored_row` (`:246`), accept `STORED_VERDICTS` and return `{**raw, "verdict": VERDICT_ALIASES.get(v, v)}` so `DutyStepSensor.native_value`, `extra_state_attributes["counts"]`, and `diagnostics_view` agree on one name. Leave `arbiter_record._STORE_MINOR_VERSION = 2` (or bump to `3` with a note — existing rows load cleanly either way).
7. **`icons.json`**: Remove `state.unknown` from `sensor.heat_pump_action` (`:144`) and `sensor.optimization_mode` (`:191`). Add `state` icons to `sensor.predictive_optimization_insight` (`:246`, all distinct from `default: "mdi:crystal-ball"` and from each other): `no_forecast: "mdi:weather-cloudy-alert"`, `normal: "mdi:check-circle-outline"`, `pre_heating: "mdi:heat-wave"`, `solar_anticipation: "mdi:white-balance-sunny"`.
8. **`strings.json` + `translations/{da,de,en,fi,nb,sv}.json`**: Remove `state.unknown` from `sensor.heat_pump_action` and `sensor.optimization_mode`. Rename `sensor.hybrid_source.state.unknown` -> `availability_unknown` (keeping existing localized labels). Rename `sensor.duty_step.state.unknown` -> `unmeasured` (en `"Unmeasured"`, da `"Umålt"`, de `"Nicht gemessen"`, fi `"Mittaamaton"`, nb `"Umålt"`, sv `"Omätt"`). Add `sensor.predictive_optimization_insight.state` with distinct localized labels for all 4 options across all 6 languages (`tests/entities.py:31043` requires non-English != English).

### B. `RoomSpreadSensor` device class (`#4471`)
- **`sensor.py:797-805`**: Add `_attr_device_class = _TEMPERATURE_DELTA` (alias at `sensor.py:80`, resolves to `SensorDeviceClass.TEMPERATURE_DELTA` on HA `>= 2025.11.0` and `None` at the `2025.6.0` floor, matching siblings at `:1451,1472,1993`). Update docstring at `:797-799` (net `<= 0` LOC).

### C. Button entity categories & `DebugFinalizeButton` registry default (`#4473`, `#4366`)
- **`button.py`**: Import `EntityCategory` from `homeassistant.helpers.entity`.
  - `ResetComfortWeightButton` (`:206`): `_attr_entity_category = EntityCategory.CONFIG`.
  - `ResetHeatLossButton` (`:225`): `_attr_entity_category = EntityCategory.CONFIG`.
  - `DebugFinalizeButton` (`:281`): `_attr_entity_category = EntityCategory.DIAGNOSTIC`, plus dynamic property matching `ConfiguredInputMixin` (`entity.py:483-485`) and `_MixingValveGate` (`sensor.py:2389-2391`):
    ```python
    @property
    def entity_registry_enabled_default(self) -> bool:
        return debugger.collector_for(self.coordinator) is not None
    ```
    `__init__.py:362-374` runs `async_setup_debugger` before `async_forward_entry_setups`, so ordinary installs (`CONF_DEBUG_COLLECT=False`) register disabled (`option_gated_enabled_dead=0`, `enabled_default=63`) while debug-enabled installs register enabled (`debug_alive_but_disabled=0`). Keeps `### Buttons (7 total)` and `tests/features.py:77362` intact.
- **`README.md`**: Update `:620` (`Twenty entities (nineteen sensors and the wood binary sensor)` -> `Twenty-one entities (nineteen sensors, the wood binary sensor and the finalize-debug button)`), add `Learning Finalize Debug Collection` to the `Disabled by default:` list (`:743-750`, required by `tests/doc_claims.py:2341-2353`), and document categories and the post-setup entity-registry enable note on `:775-785`.

### D. Two-state icons for stateful binary sensors (`#4474`)
- **`icons.json:20-31`**: Follow the repository's existing `switch.external_heat_ignore_block` pattern (`default` = inactive/neutral glyph so `unknown`/`unavailable` never shows a false alarm, `state.on` = active glyph; satisfies `tests/entities.py:16317` exact key coverage and `g3_icon-translations.py`'s `node.get("state")` check):
  - `external_heat_source` (`HEAT`): `"default": "mdi:fire-off"`, `"state": {"on": "mdi:fire"}`
  - `input_problem` (`PROBLEM`): `"default": "mdi:check-circle-outline"`, `"state": {"on": "mdi:alert-decagram-outline"}`
  - `mold_floor_breach` (`PROBLEM`): `"default": "mdi:water-check"`, `"state": {"on": "mdi:water-alert"}`
  - `open_window_detected` (`WINDOW`): `"default": "mdi:window-closed-variant"`, `"state": {"on": "mdi:window-open-variant"}`

### E. Unique `hybrid_source` display names & entry-title device name (`#4364`, `#4365`)
- **`strings.json:3005` + `translations/{da,de,en,fi,nb,sv}.json:3005`** (`entity.sensor.hybrid_source.name`; switch keeps the bare name, preserving family-lead contiguity in all 6 languages and `family_splits=0`):
  - `strings.json` / `en.json`: `"Second Heat Source Status"`
  - `da.json` / `nb.json`: `"Ekstra varmekilde: status"`
  - `de.json`: `"Zweite Wärmequelle: Status"`
  - `fi.json`: `"Toinen lämmönlähde: tila"`
  - `sv.json`: `"Extra värmekälla: status"`
- **`README.md:619`**: `"Second Heat Source sensor"` -> `"Second Heat Source Status sensor"`.
- **`coordinator.py:4305`**: `name="Heat Pump Optimizer",` -> `name=self.entry.title or "Heat Pump Optimizer",` (0 net LOC, 0 `coord_footprint` delta).
- **`docs/configuration.md:52`, `docs/setup.md:142`, `strings.json:16`, `translations/{da,de,en,fi,nb,sv}.json` (`config.step.user.data_description.name`)**: Replace *"Entity names use the fixed device name, Heat Pump Optimizer."* with wording stating that entity display names use the integration entry's title (default `Heat Pump Optimizer`; use distinct titles for multiple entries, and Home Assistant appends `_2` to a second entry's entity IDs).

### F. Existing tests & goldens updated to match new contract
- `tests/entities.py`: `:583` (`RoomSpreadSensor._attr_device_class == sensor._TEMPERATURE_DELTA`), `:15258` (`"no_forecast"`), `:30609` (add `predictive_optimization_insight` to `_ENUM_SENSORS`), `:30630` (pass `_states[0]` instead of `"unknown"`), `:30705` (drop `"unknown"`), `:30760` (`== set()`), `:31065-31068` (drop `PredictiveInsightSensor`, keep `OptimizationStatusSensor` bare), plus new class-sweep checks (Section 7).
- `tests/doc_claims.py`: `:780-814` (`check_heat_pump_action_states`: `"unknown" not in states and len(states) >= 9`, drop `s != "unknown"` filter), `:5196-5202` (match `name=self.entry.title or "Heat Pump Optimizer"` and updated entry-title phrasing in `setup.md`, `configuration.md`, `en.json`).
- `tests/block_duty.py:1644,1707` and `tests/features.py:68799`: `"unknown"` -> `"unmeasured"` (plus legacy row migration check).
- `tests/golden/coord_{all_features,dhw,grid_fee,minimal,pv_forecast_sensor,two_zone}.json` + `tests/golden/claimed_drift.txt`: `heat_pump_action.native_value` `"unknown"` -> `null`; `predictive_insight.native_value` `"no forecast"` -> `"no_forecast"`. `card_claimed_drift.txt` untouched.

## 4. Alternatives Rejected

1. **Drop the 4 binary-sensor entries from `icons.json` (`#4474`):** Fails `tests/entities.py:16317` (`the binary_sensor icon registry covers every translation key exactly`) and breaks `#946`'s repo-wide explicit-icon convention.
2. **Static `_attr_entity_registry_enabled_default = False` on `DebugFinalizeButton` (`#4366`):** Leaves `debug_alive_but_disabled=1` in `d8k3/harness/roster.py` even when `CONF_DEBUG_COLLECT=True` at setup.
3. **Conditionally omit `DebugFinalizeButton` in `button.async_setup_entry` (`#4366`):** Changes `### Buttons (7 total)` to 6 on ordinary installs, breaks `tests/features.py:77362` (`buttons["dbg_off"][0]`), and drops the class from `tests/entities.py`'s default roster and `_PUBLISHED_ATTRS`.
4. **Return `None` from `HybridSourceSensor.native_value` on `REASON_UNKNOWN` (`#4363`):** Loses the translated `"Availability unknown"` distinction when the coordinator IS live and the season switch is unreadable.
5. **Rename `hybrid_source.REASON_UNKNOWN` globally (`#4363`):** Unnecessarily alters `availability_reason()`, `freeze_reason` attributes, 7 catalogues' `state_attributes`, and `tests/features_model.py:3101`.
6. **Map `duty_ledger`'s `"unknown"` only inside `DutyStepSensor` (`#4363`):** Keeps two names for one verdict across `duty_ledger.VERDICTS`, `diagnostics_view`, and `DutyStepSensor`.
7. **Slugify `entry.title` in `entity.py:_pin_identity` (`#4365`):** Violates `ADR-R12-011` Alternative (b), `tests/doc_claims.py:295`, and single-entry installs with custom titles.

## 5. Sibling Census & D12 Setup Matrix

Commands executed at `89df4c1b29` across all 6 platforms and 7 catalogues:
- **Reserved states in catalogues:** `sensor.{duty_step,heat_pump_action,optimization_mode,hybrid_source}` (all 7 files). `model_status` (`MODEL_STATUS_STATES`) and `plan_narrative` (`narrative.TEMPLATES["en"]`) carry none.
- **Reserved keys in `icons.json`:** `sensor.{heat_pump_action,optimization_mode}` (`unknown` only).
- **Duplicate display names across platforms:** `sensor.hybrid_source` vs `switch.hybrid_source` only (all 7 files).
- **Temperature-unit sensors without `TEMPERATURE`/`TEMPERATURE_DELTA`:** `RoomSpreadSensor` only.
- **Buttons with `entity_category=None`:** `ForceOptimizationButton` (primary control), `SystemIdentificationButton` / `PowerResponseSweepButton` (explicit `None`), `DiagnoseIntervalButton` (explicit `None`), and the 3 uncategorised targets (`ResetComfortWeightButton`, `ResetHeatLossButton`, `DebugFinalizeButton`).
- **Stateful binary sensors with `default` and no `state` in `icons.json`:** `input_problem`, `external_heat_source`, `open_window_detected`, `mold_floor_breach` (`away_mode` and `wood_cheaper` carry no device class).

| Setup axis (`enumerate.py d12-cells`) | Present / variant | Absent / null control |
|---|---|---|
| Ordinary install (`CONF_DEBUG_COLLECT=False`, default `CONF_NAME`) | `device_info.name == "Heat Pump Optimizer"`; `DebugFinalizeButton` disabled/DIAGNOSTIC; `heat_pump_action`/`optimization_mode`/`predictive_insight` return `None` before data | Identical entity IDs; float goldens byte-identical |
| Two config entries | Distinct titles -> `friendly_name_collisions=0`; identical titles -> `friendly_name_collisions=84` (null control); HA appends `_2` to second entry's IDs | Single entry default title unchanged |
| `CONF_DEBUG_COLLECT=True` | `DebugFinalizeButton` enabled by default at initial setup, `DIAGNOSTIC` | Post-setup toggle requires enabling in registry (documented) |
| Room thermometer list | `RoomSpreadSensor._attr_device_class == _TEMPERATURE_DELTA` (`TEMPERATURE_DELTA` on HA `>= 2025.11.0`, `None` at `2025.6.0` floor) | Sensor absent when list empty |
| `hybrid_source_enabled=True` | Modelled/refused/unreadable season switch -> `"availability_unknown"` (never `"unknown"`); distinct sensor name in all 6 languages | Sensor/switches absent; `availability_reason()` unchanged |
| `pump_duty_mode != "off"` | Unmetered flat-tank step -> `"unmeasured"`; legacy stored `"unknown"` row loads as `"unmeasured"` without quarantine | Sensor absent when `"off"` |
| Forecast / `predictive_info` | Empty -> `"no_forecast"`; `solar_red < 0.8` -> `"solar_anticipation"`; `urgency > 0.5` -> `"pre_heating"`; else `"normal"`; `data=None` -> `None` | All 4 states translated and icon-mapped |
| Binary sensors (buffer/wood/external heat, window, input problem, mold breach) | `state.on` shows active glyph; `off`/unknown/unavailable shows neutral `default` glyph | `away_mode` and `wood_cheaper` untouched |
| DHW absent vs present | `tests/doc_claims.py:2310` census sees `DebugFinalizeButton` documented as disabled on bare install | Existing 6 DHW-gated disabled sensors unchanged |

## 6. Evidence, Mutation Proofs & Null Controls

- **Finder harnesses (re-run before & after; expect 0 on fixed tree except documented `ADR-R12-011` `requested_entity_id_collisions=84`):**
  - `d8k1/harness/follow.py --rows`: `state_reserved_word 27 -> 0` (null: cycle 2 stays 0).
  - `d8k2/harness/m3.py`: `dup_name_global_{da,de,en,fi,nb,sv} 1 -> 0` (null: cells without hybrid source remain 0).
  - `d8k2/harness/two_entries.py`: `friendly_name_collisions 84 -> 0`, `device_name_ignores_conf_name 2 -> 0`, `requested_entity_id_collisions=84` (null: two entries with equal titles yield `84`).
  - `d8k3/harness/roster.py`: `option_gated_enabled_dead 1 -> 0`, `enabled_default 64 -> 63`, `debug_alive_but_disabled=0` (null: `ordinary_enabled_dead` drops `5 -> 4`, remaining 4 evidence-gated entities unchanged).
  - `d10k2/harnesses/g3_entity-device-class.py`: `temp_unit_without_temp_class 1 -> 0`, `unit_mapped_no_class 9 -> 8`, `closed_set_undeclared_states 5 -> 0`, `closed_set_untranslated_state_entries 35 -> 0`, `closed_set_delivered_states 5 -> 4`.
  - `d10k2/harnesses/g3_entity-category.py`: `learner_maintenance_buttons_uncategorised 3 -> 0`, `uncategorised_total 65 -> 62`, `sensor_config_category=0`.
  - `d10k2/harnesses/g3_icon-translations.py`: `stateful_dc_frozen 4 -> 0`, `violations=0`.
- **Mutation proof targets (`mutant_run.py --probe`, predicate / line reverts):**
  - `sensor.py`: `OptimizationModeSensor.native_value` and `HeatPumpActionSensor.native_value` (reverting to `"unknown"` fallback fails reserved-state test); `PredictiveInsightSensor.native_value` (`"no_forecast"` -> `"no forecast"` raises `ValueError` in ENUM check; `None` -> `"unknown"` fails reserved-state test); `RoomSpreadSensor._attr_device_class` (drop -> fails `_TEMPERATURE_DELTA` check).
  - `hybrid_source.py`: `sensor_value` mapping (revert -> fails ENUM validation / reserved-state check).
  - `duty_ledger.py`: `step_verdict` line 231 and `restored_row` alias map (revert -> fails `"unmeasured"` and legacy-row migration tests).
  - `button.py`: `DebugFinalizeButton.entity_registry_enabled_default` (`return False` / `return True` -> fails two-sided test); `_attr_entity_category` (remove -> fails button category check).
  - `coordinator.py:4305`: revert `name=self.entry.title or "Heat Pump Optimizer"` -> fails distinct-entry `device_info["name"]` check.
  - `icons.json` / `strings.json` / `translations/*.json`: strip one `state.on` or restore duplicate name -> fails class sweeps.
- **Note on `tests/mutation_ledger/`:** `HeatPumpActionSensor.native_value`, `OptimizationModeSensor.native_value`, `PredictiveInsightSensor.native_value`, and `DebugFinalizeButton` have pinned `killed_by` entries; re-check survivors with `prepr.sh` before handoff (`ci-autofix.md`).

## 7. Class Roll-Up Closure Criteria (`#4740`, `#4768`, `ADR-R12-029`)

Neither `N-entity-metadata` nor `N12-duplicate-display-name` has an entry in `dev/audit/config/class_ratchet.json` or an enumerator under `tools/audit/classes/` at `89df4c1b29` (`N12-duplicate-display-name` is also not yet in `dev/audit/config/bugclasses.json`). Under `ADR-R12-029`'s third condition (*"a class with no enumerator closes on the member fixes and a sweep cited in the body"*), add executable sweeps with null controls to `tests/entities.py` and cite their output in PR `## Figures`:

- **`#4740` (`R12-N-entity-metadata`, members `#4363, #4366, #4471, #4472, #4473, #4474`):**
  1. No `entity.*.*.state` key in `strings.json`, `translations/*.json`, or `icons.json` is `"unknown"` or `"unavailable"` (null: planted `"unknown"` fails).
  2. Every sensor with unit in `{"°C", "°F", "K"}` declares `TEMPERATURE` or `_TEMPERATURE_DELTA` when `SensorDeviceClass.TEMPERATURE_DELTA` exists (null: stripping `RoomSpreadSensor._attr_device_class` fails).
  3. Every `binary_sensor` whose device class is in `g3_icon-translations.py`'s `STATEFUL` set declares a `state` map in `icons.json` (null: dropping `state` fails).
  4. Every button matching `^learning_(reset|finalize)_` declares a non-`None` `entity_category` (null: setting `None` fails).
  5. `PredictiveInsightSensor` is registered in `_ENUM_SENSORS` (inherits slug, translation, icon, and runtime `ValueError` checks at `tests/entities.py:30659-31169`).
  6. `DebugFinalizeButton.entity_registry_enabled_default` is `False` without collector and `True` with collector.
  *(Note: `R11-N-entity-metadata.md`'s effective `(device_class, state_class)` / `(device_class, unit)` table check is already scoped in `origin/design/r12-seam-test-gates` `#4583`/`#4584` under `tests/replay.py`; do not duplicate it here.)*
- **`#4768` (`R12-N12-duplicate-display-name`, members `#4364, #4365`):**
  1. Across all platforms (`sensor`, `binary_sensor`, `button`, `switch`, `climate`, `datetime`) and all 7 catalogues, no two `(platform, translation_key)` entries share the same `name` (null: colliding `sensor.hybrid_source` fails).
  2. Two `FakeEntry` instances with distinct `title`s yield distinct `device_info["name"]`; equal `title`s yield equal `device_info["name"]` (null control).
  3. `m3.py` reads `dup_name_global_*=0` in all 6 languages; `two_entries.py` reads `friendly_name_collisions=0`, `device_name_ignores_conf_name=0`.

## 8. Regression Risks, Hot Files & Structure / Archscore Impact

- **Risks:** (a) Existing HA installs upgrading with persisted `pump_duty` `"unknown"` rows — mitigated by `STORED_VERDICTS` + `restored_row` mapping. (b) Existing automations matching literal `"no forecast"` or `"unknown"` strings — documented; `card.js` `ACTION_HEATING_MODES` (`:6354`) ignores `"unknown"` already, and `card.js` matches `heat_pump_action` by entity-id suffix, not display name. (c) Turning `CONF_DEBUG_COLLECT` on *after* initial setup leaves the entity-registry entry disabled — documented in `README.md`. (d) `tests/golden/coord_*.json` conflicts with concurrent PRs — rebase/merge cleanly and re-check `claimed_drift.txt`. (e) `translations/*.json` non-English strings must pass `tests/entities.py:31043` (not equal to English) and `N-name-sort` contiguity (`tests/entities.py:15683`).
- **Overlapping open PRs / sibling designs (checked at `89df4c1b29`):** PRs `#4807`–`#4810`, `#4812` touch `coordinator.py` and `tests/entities.py` (`#4807` also touches `icons.json`, `strings.json`); `#4799` touches `README.md`. `origin/design/R12-NZONE-PHYSICS` (`R12-NZONE-CYCLE-SURFACE`, sequenced `after` this group) adds sensors on the same static device without touching `device_info.name`, ENUM options, `button.py`, or `icons.json`. `origin/design/r12-eval-regret-installs`, `origin/design/r12-seam-solver-objective`, and `origin/design/r12-seam-test-gates` do not claim any owning seam here.
- **Structure ratchet (`tests/structure.py` vs `tests/structure_budgets.json`, `89df4c1b29`):** **Zero headroom** on `module_excess_loc` (`21584`, `MODULE_LOC_LIMIT = 2000`), `class_excess_loc` (`16437`), `max_class_loc` (`7443`), `const_modules_over_50` (`4`), and `seam_cut_total` (`416`). Only `const.py` (`2083` LOC), `sensor.py` (`3093` LOC), and `coordinator.py` (`11118` LOC) exceed `MODULE_LOC_LIMIT` (`button.py` `316`, `hybrid_source.py` `562`, `duty_ledger.py` `249`, `store.py` `1149`, `arbiter_record.py` `232`, `entity.py` `549` are under `2000`). **Zero budget raises required:** `const.py` drops `"unknown"` (`<= 0` LOC), `coordinator.py:4305` is a 1:1 line replacement (`0` LOC, `0` `coord_footprint`), `sensor.py` offsets `+1` (`RoomSpreadSensor`) and `+3` (`PredictiveInsightSensor`) by simplifying `OptimizationModeSensor.native_value` / `HeatPumpActionSensor.native_value` and trimming obsolete comments (`<= 0` net LOC). Zero new `.const` imports in any module.
- **Architecture score (`tools/audit/archscore/vector.py .` at `89df4c1b29`):** Baseline `coord_footprint=2520`, `family_splits=0`, `untyped_payload_keys=0`, `duplication_copies=9`, `shared_inplace_writes=1`, `import_cycle_modules=0`, `dead_members=0`, `public_unused=0`, `coordinator_private_reach=0`, `layer_violations=2`. Expected delta: **`dS = 0.0000` (admissible / `NULL`)** — no gate metric moves and `family_splits` stays `0` across all 6 shipped languages (`ADR-R12-011`).
