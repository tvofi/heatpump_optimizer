# D8-s2-twin Audit Report (Round 13, Step D8.M3)

- Baseline SHA: `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`
- Scope: `D8-s2` (`[{"files":["**"],"steps":["M3"]}]`) — all 14 files in D8.M3 (`binary_sensor.py`, `button.py`, `climate.py`, `datetime.py`, `entity.py`, `sensor.py`, `switch.py`, `strings.json`, `translations/{da,de,en,fi,nb,sv}.json`)
- Enumerator: `python3 tools/audit/enumerate.py d8-cells` — **1152** cells (192 entity facets × 6 languages: `da`, `de`, `en`, `fi`, `nb`, `sv`), **1152 examined**, **0 not reached**
- Redispatched: `C1` (`unfinished: round 12 first-cut report not archived: s2`) — **examined** completely at baseline
- Exposure: none (baseline stripped via `tools/audit/prepare_baseline.sh --strip`; no earlier round reports, registers, GitHub issues/PRs, or paired `D8/s2/` directory read)

## Method

1. Constructed all 92 entities via real `async_setup_entry` across all 6 platforms (`binary_sensor`=6, `button`=7, `climate`=1, `datetime`=1, `sensor`=68, `switch`=9) using `tests/golden.py:coordinator_scenarios()["coord_all_features"]` plus two-zone floor slabs, `room_temperature_entities`, `pump_duty_mode=control`, and `hybrid_source_enabled=True` (`h_m3_sweep.py`).
2. Verified all 1152 `d8-cells` entries (92 names, 65 states, 7 attribute names, 28 attribute states) and full 2378-leaf parity between `strings.json` and all 6 translation files (missing/extra keys, `en.json` vs `strings.json`, placeholders, NFC normalization, empty entity leaves, duplicate state labels within enums, and `ENUM` `_attr_options` parity).
3. Sorted all 92 entities by catalogue name, default-title shown name, full `<device> <entity>` name, custom-title (`"Basement Pump"`) shown name, cross-platform `entity_id`, within-platform `entity_id`, and cross-platform `object_id`, counting runs for all 20 declared families (`const.ENTITY_FAMILY_OVERRIDES` else lead token). Cross-checked `tools/audit/archscore/metrics/family_splits.py:COLLATION` against Node `v22.23.5` `Intl.Collator(lang, {numeric: true})`.
4. Audited `family_splits.py` itself against device-name changes (`device.heat_pump_optimizer.name = "Zebra"`) and `strings.json`-only edits (`h_family_splits_instrument.py`).
5. Reviewed every translated entity name, state, and attribute string across all 6 languages for semantic drift or mistranslation, checking `ModelStatusSensor`, `PlanNarrativeSensor`, and `MoldFloorBreachBinarySensor` against rendered code values (`h_ceiling_probe_terms.py`, `h_floor_idiom_terms.py`).

## Findings

| ID | Severity | Class | Summary | Metric | Perturbation |
|---|---|---|---|---|---|
| `D8-s2-71` | `low` | `N-name-sort` | Declared `heat` family splits in full-name (6/6 langs, 27–89 interlopers), custom-title shown-name (6/6 langs, 24–84 interlopers), and `object_id` (30 interlopers) sorts because `climate.heat_pump_optimizer` (`_attr_name = None`, `object_id="heat_pump_optimizer"`) lacks an override in `const.ENTITY_FAMILY_OVERRIDES`. | `total_splits=13` (null control default shown: `0`) | Override `heat_pump_optimizer -> climate`: `13 -> 0` |
| `D8-s2-72` | `low` | `N-name-sort` | Instrument defect: `tools/audit/archscore/metrics/family_splits.py:load_catalogue` ignores `_attr_name = None` device naming (`device.<key>.name`) and reads `en.json` rather than `strings.json`; renaming `device.heat_pump_optimizer.name` to `"Zebra"` hides 6/6 splits. | `missed_splits=6` (null control default: `0`) | Device-aware `load_catalogue`: `6 -> 0` |
| `D8-s2-73` | `low` | `N-vocabulary-drift` | On `sensor.learning_model_status`, `"ceiling probe"` (power-ceiling measurement) is rendered with architectural roof/attic words across 16 Nordic strings (`da` `loftsonden`, `fi` `kattokoettimella`, `nb` `taksonden`, `sv` `takprovet`; 12 using physical-probe nouns conflicting with `exceptions.*`), plus DE stutter `"Messung der Obergrenzen-Messung"` on `lapsed`. | `defective_strings=17` (null control `en`: `0`, `pump_min_power_*`: `0`) | In-memory translation replacement: `17 -> 0` |
| `D8-s2-74` | `low` | `N-vocabulary-drift` | On `sensor.plan_narrative` (`room_floor`, `idle_coasting`) and `binary_sensor.mold_floor_breach`, temperature-bound `"floor"` is translated as physical building floor in 9 non-English cells (`gulvet`/`golvet`/`lattiaa`/`Bodengrenze`/`Gulvgrense`/`Mögelgolv`), and `sv` `idle_coasting` renders `"coasting"` as `"i medgång"` (prosperity). | `defective_cells=9` (null control `comfort_floor`/`later_floor`: `0`, `en`: `0`) | In-memory translation replacement: `9 -> 0` |

## Non-findings

- **Full catalogue parity (1152/1152 `d8-cells`, 2378/2378 leaves):** `missing_cells=0`, `missing_translation_keys=0`, `extra_translation_keys=0`, `en_vs_strings_diffs=0`, `placeholder_diffs=0`, `nfd_strings=0`, `empty_entity_leaves=0`, `dup_state_labels=0`.
- **Code-vs-catalogue parity (92 entities, 7 `ENUM` sensors):** `code_vs_strings_diff=0`, `enum_option_mismatches=0`, `pin_identity_calls=92`. `hybrid_source` `refusal` and `freeze_reason` attribute state sets match `hybrid_source.py` verbatim.
- **Default declared-family contiguity (20 declared families):** `declared_splits_default=0` in all 6 languages; `within_platform_eid_splits=0` across all 6 platforms. Perturbing `"Learning Observed COP"` to `"Observed COP"` moves English splits `0 -> 1`.
- **ICU collation parity:** `family_splits.COLLATION` matches Node `v22.23.5` `Intl.Collator(lang, {numeric: true})` on all 92 live entities across all 6 languages (`live_icu_order_diffs=0`). Five synthetic edge-case pairs diverge (`da`/`nb` `Aarhus` vs `Århus`, `de` `Masse` vs `Maße` and `Uber` vs `Über`, `en` `Plan 2` vs `Plan 10`), affecting 0 live entities.
- **Cross-platform `entity_id` boundaries and shared `hybrid_source` ID:** 8 multi-platform families (`away`, `dhw`, `external`, `heat`, `hybrid`, `learning`, `prediction`, `wood`) split under full `<domain>.<object_id>` sort strictly due to Home Assistant's fixed domain prefix. `sensor.hybrid_source` and `switch.hybrid_source` are the sole pair sharing `object_id` and `unique_id` suffix across domains (legal per Home Assistant's domain-scoped registry).
- **Undeclared semantic groupings (21 singletons, cross-family tokens):** `cost`/`dhw`/`lifetime`, `optimization`/`optimizer`/`optimal`/`optimize`, `boost`/`dhw_boost`, `advisor`, `temperature`, `floor`/`slab`, `space`, `power`, `energy`, and `predicted`/`prediction`/`predictive` are proposed declaration choices rather than declared-family splits (per `D8.md`). Minor style notes: `climate.heat_pump_optimizer` `preset_mode.auto` uses `'Auto'` in 5 languages and `'Automatisk'` in `sv`; `sv` omits `(now)` on `cost_current_electricity_price`; `da` writes `'Samlet ... (i alt)'` on the 4 `lifetime` sensors.
- **`services.set_mode.fields.mode.description`:** embedded newlines in `de`, `en`, `nb` (outside `entity.*`).

## Leads (outside D8.M3 cells)

1. `D8-s1` — `custom_components/heatpump_optimizer/sensor.py` (`OptimizationStatusSensor.native_value`): returns raw `"not_run"` / status strings without `SensorDeviceClass.ENUM` or translations.
2. `D8-s1` — `custom_components/heatpump_optimizer/sensor.py` (`DHWScheduleSensor.native_value`): returns hardcoded English sentences (`"<n> heating period(s)"`, `"no schedule"`).
3. `D8-s1` — `custom_components/heatpump_optimizer/sensor.py` (`WoodBurnAdvisorSensor.native_value`): returns hardcoded `"none"` or English `night_advice.text`.
4. `D4-s2` (and D6 catalogue seats `D6-s2`/`s3`/`s6`/`s8`/`s9`/`s10`/`s11`) — `custom_components/heatpump_optimizer/translations/*.json` (`exceptions.system_identification_not_armed_*`): 8 Nordic strings repeat architectural ceiling words (`loftprøven`/`kattokoe`/`takprøven`/`takprovet`), conflicting with the physical-probe nouns on `learning_model_status`; `*_no_flow` strings also render `"flow set-point"` inconsistently as flow rate (`da`/`nb`) vs power (`de`/`sv`).

## Harnesses

- `dev/audit/rounds/round13/D8/s2-twin/h_m3_sweep.py`
- `dev/audit/rounds/round13/D8/s2-twin/h_heat_family_splits.py`
- `dev/audit/rounds/round13/D8/s2-twin/h_family_splits_instrument.py`
- `dev/audit/rounds/round13/D8/s2-twin/h_ceiling_probe_terms.py`
- `dev/audit/rounds/round13/D8/s2-twin/h_floor_idiom_terms.py`

## Unfinished

None.
