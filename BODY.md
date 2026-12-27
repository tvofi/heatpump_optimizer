Align `custom_components/heatpump_optimizer/strings.json` and all six shipped translations (`da`, `de`, `en`, `fi`, `nb`, `sv`) with actual production behaviour at `origin/main` (`5058e9d1086f`), and add failing-first regression checks covering every shipped language in `tests/entities.py`.

Closes #4425
Closes #4450

Scope of `p1`: `strings.json`, `translations/{da,de,en,fi,nb,sv}.json` (all six shipped languages preserved, zero subset literals), and `tests/entities.py`. No edits under `docs/`, `README.md`, `heatpump-optimizer-card.js`, `VERSION`, `manifest.json`, or `RELEASE_NOTES.md`.

What changed in `p1`:
- `#4425` (`D4-k2-B2`): carried `1.0` and `~3.0` reference values into `room_source_a_factor` across `da`, `de`, `fi`, `nb`, `sv`.
- `#4450` (`D17-k2-5`): replaced the false equal-pricing claim in `config.step.temperature.data_description.max_temperature` and `options.step.comfort.sections.band.data_description.max_temperature` across all 7 files with the measured asymmetric behaviour (up to 0.18 K at default comfort weight).
- `#4547` (`D14-k1-3`), `D14-s1-04`: replaced straight single-quoted example spans in `dhw_windows` (config + options), `dhw_windows_day_selector` (expanded to `weekdays 06:00-08:30` to avoid colliding with the UI label `Weekdays` under `D6-s6-01`), and `away_presence_entity` with `„…“` in `de.json` and `\"…\"` in the other six files.
- `#4914` carry: updated `options.step.entities_pump.data_description.pump_duty_mode` across all 7 files so idle steps note the hot-water mode write when space heating alone is blocked and a hot-water tank is enabled (`pump_arbiter._row_mode`).
- `#4531` (`D6-k3-1`, `D6-k2-36`, `D6-k2-9`, `D4-s2-06`): propagated fixes across all 7 files for `tibber_token` (quarter-hourly first, hourly fallback per `price_model.TIBBER_PRICE_QUERY_QUARTER`), `wood_buffer_tank` (valve + two or more zones + probe per `thermal_model.ThermalParameters.topology_layout`), `wood_furnace` (no throttling valve required per `coordinator._external_heat_forecast`), `comfort_weight` (max 20 per `config_flow.py`), `solar_aperture_learning_enabled` (`0.3` to `2.0` per `const.SOLAR_APERTURE_MIN`/`MAX`), `outage_recovery_enabled` (first kW only when no monthly peak recorded yet per `coordinator.py`), `internal_gains_learning_enabled` (`0` to `3` times with no pull back per `fabric_learning.fold_internal_gains`), `space_setpoint_low_limit_entity` (also used by Frost hold per `pump_arbiter._hold_floor_c`), and `services.simulate_plan.fields.wood_price_sek_m3.description` (price feed's currency, not hardcoded SEK).
- `D4-s2-03`: changed `options.error.partload_derate_above_limit` example from `0.17` (`0,17`) to `0.16` (`0,16`) so it stays strictly below `1/6`.
- `#4532` (`D6-k3-2`, `D6-k3-3`, `D6-k1-23`, `D6-k2-33`, `D6-k2-37`): fixed `de.json` UI labels (`Steuerung der Pumpenfunktion`, `„Räume: Temperaturspanne“`, `Modellneustart-Ratgeber`), `da.json` `issues.lower_floor_modelled.description` card trace label (`"Underetage (modelleret)"` matching `heatpump-optimizer-card.js`), `fi.json` `exceptions.windows_selector_without_range.message` (`weekdays 06:00-08:30` parsing with `dhw_schedule.parse_windows`), `nb.json` `services.apply_schedule.fields.comfort_temp_day.description` (`oppvarmingsdagen`), and `sv.json` `services.simulate_plan.fields.comfort_weight.name` (`Komfortvikt`).
- `D6-s8-01`: fixed garbled CJK characters in `sv.json` `config.step.dhw.data_description.dhw_enabled` (`inte真的värmer` -> `inte verkligen värmer`).
- `D6-s2-82`, `D6-s2-83`, `D6-s2-85`: corrected `issues.lower_floor_modelled.description` page reference (`Sensors and entities` in each language), expanded `options.step.factory_reset.description` kept-settings list against `entry_config.py`, and reworded `comfort_band_contradiction_night_above_day` and `comfort_band_contradiction_day_window_empty` to remove the false permanent-violation claim.
- `D6-s6-83`: restored omitted sentences on `services.apply_topology.fields.{tank_coupling,pump_inlet}.description` (`da`, `de`, `fi`, `nb`, `sv`), `services.set_thermal_parameters.fields.{house_thermal_mass,house_heat_loss_coefficient}.description` (`de`, `sv`), and `options.step.{thermal_model,assistant}.data_description.house_thermal_mass` (`de`, `sv`), and fixed unrendered label references in `sv.json` (`shower_flow_lpm`, `room_lift_enabled`, `diagnose_interval`) and `fi.json` (`assistant_answer`).

Already cured on `origin/main` (`5058e9d1086f`), verified and left unchanged:
- `D6-s11-08`, `D6-k2-35` (`device_prefill` texts cite no `0xxxH` registers; checked by `_AW_DEVICE_ROLES` in `tests/entities.py`).
- `D6-s6-04` (`heat_pump_supply_temp_entity` already states that assigning it changes planned hot-water efficiency and cost).
- `D6-s6-08` (`pump_mode_cooling_kept_cool` and `pump_fault_hold` already state cycle/minimum-pause retry conditions; `pump_duty_mode`'s 5-minute retry matches `pump_arbiter.RETRY_MINUTES = 5.0`).
- `D6-s6-12` (`dhw_disinfection_switch_entity` no longer claims a sensor attribute).
- `D6-k3-8` (`services.py` and `exceptions.assistant_bad_format.message` no longer tell callers to leave the field empty to go back).
- `issues.comfort_band_contradiction.description` is retained because `tests/features_surface.py` and `coordinator.py` reference it as the fallback key.

## Head

`8fa82d2dd265eb85d57773d6d9532476bcc994f2` (base `5058e9d1086f91df5e33afec140ce3120f1197e2`)

## Mutation proof

Reverting any fix on an in-memory copy of `strings.json` and `translations/*.json` and running the new `R12-TEXT-product-strings (p1)` block extracted from `tests/entities.py` (clean head: `CLEAN: []`):
- `sv_cjk` (`inte verkligen värmer` -> `inte真的värmer`): `1 FAIL: ['sv: no stray non-Latin garbled script (D6-s8-01)']`
- `fi_arkisin` (`weekdays 06:00-08:30` -> `arkisin 06:00-08:30`): `1 FAIL: ['fi: windows_selector_without_range example parses with dhw_schedule (D6-k1-23)']`
- `de_label` (`Steuerung der Pumpenfunktion` -> `Steuerung der Pumpenaufgabe`): `1 FAIL: ['de: referenced UI items use rendered de.json labels (D6-k3-2, D6-s6-10, D6-s6-83)']`
- `da_card_label` (`"Underetage (modelleret)"` -> `"Nederste etage (modelleret)"`): `1 FAIL: ['da: lower_floor_modelled quotes the Danish card trace label (D6-k3-3)']`
- `sv_wood_sek` (restore `SEK`): `1 FAIL: ['sv: simulate_plan wood_price_sek_m3 names the price feed currency, not SEK (D6-k2-9, D4-s2-06)']`
- `en_017` (`0.16` -> `0.17`): `2 FAIL: ['strings: partload_derate_above_limit quotes <= 1/6 (0.16, not 0.17) (D4-s2-03)', 'en: partload_derate_above_limit quotes <= 1/6 (0.16, not 0.17) (D4-s2-03)']`
- `nb_dogn` (`oppvarmingsdagen` -> `oppvarmingsdøgnet`): `1 FAIL: ['nb: apply_schedule comfort_temp_day says oppvarmingsdagen, not døgnet (D6-k2-33)']`
- `en_single_quote` (`"weekdays 06:00-08:30"` -> `'weekdays'`): `2 FAIL: ['strings: no straight single-quoted example spans (#4547, D14-s1-04)', 'en: no straight single-quoted example spans (#4547, D14-s1-04)']`
- `de_pump_duty_idle` (drop idle-step hot-water parenthetical): `1 FAIL: ['de: pump_duty_mode states idle-step hot-water mode under space block (#4914)']`
- `sv_constraint_drop` (drop trailing omit sentence on `tank_coupling`): `1 FAIL: ['sv: constrained field descriptions keep every sentence of strings.json (D6-s6-83)']`

## Null control

Before applying the translation patch, the `R12-TEXT-product-strings (p1)` block executed against unmodified `origin/main` (`5058e9d1086f`): `BEFORE FIX: 17 OK, 66 FAIL`. On the patched tree, the entire `tests/entities.py` translations and style section (including `all_keys`, `en_value_drift`, `_escaped_leaves`, `_HISTORY_MARKERS`, `_pt_placeholder_drift`, `_pt_english_left`, `_pt_title_case`, `_PT_STYLE_BAD`, `_PT_BARE_C`, and the new R12 checks) passed: `AFTER FIX (FULL TRANSLATION SECTION): 174 OK, 0 FAIL`.

The planted possessive/non-Latin null control inside `tests/entities.py` verifies `_r12_single_quote_hits({"a": "The pump's 'weekdays' example."}) == ["a: weekdays"]`, `_r12_single_quote_hits({"a": "The pump's own setting."}) == []`, `_r12_foreign_hits({"a": "inte真的värmer"}) == ["a: 真的"]`, and `_r12_foreign_hits({"a": "inte verkligen värmer"}) == []`.

## Figures

- `tests/entities.py` translation/style slice (lines `def all_keys(` through quote-style/degree null control): `174 OK, 0 FAIL` (before patch, R12 block only: `17 OK, 66 FAIL`).
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (exit 0).
- `python3 -I tools/audit/seat/ref_privacy.py --check --ref 8fa82d2dd265eb85d57773d6d9532476bcc994f2`: `38 file(s) with a push site, 14 guarded, 362 line(s) added since 5058e9d1086f judged, 0 refused` (exit 0).
- `PYTHONPATH=tests/hastub python3 tests/assistant.py`: `ALL 187 assistant checks PASSED` (exit 0).
- `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py`: `ALL 1292 checks PASSED` (exit 0).
- `PYTHONPATH=tests/hastub python3 tests/arch_score_head.py`: `ALL 18 ARCHITECTURE SCORE HEAD CHECKS PASSED` (exit 0).
- `python3 tests/closure.py select --diff 5058e9d1086f --workdir <tmp>`: `MODE: SCOPED -- 22 script(s) run, 22 scoped out`.
- `python3 -u tests/doc_claims.py`: `479 ok, 0 FAIL` through line 6095 (supported-installs block, including all `strings.json` and `translations/*.json` checks); timed out at 600s on the final `process_worker.py` arm on a heavily loaded shared VM (load ~6-7).

External finder harnesses archived from `r12pre/find/*` (not in `HEAD`, reported as prose measurements):
- `r12pre/find/D6-k3` `run_file.sh`: `en.json` `16 -> 4` (remaining 4 are literal substring matches on `"quarter-hourly electricity prices"`, `"2.0 times"`, `"from the first kW when the month has no recorded peak yet"`, and the pinned fallback `issues.comfort_band_contradiction`); `de.json label_refs` `5 -> 0` (`null_ok=2/2`); `da.json card_label` `1 -> 0`.
- `r12pre/find/D14-k1` quote/degree/titlecase detector: `seams=34 instances=8 -> instances=1` (all 7 JSON files `single=0`; only out-of-scope `heatpump-optimizer-card.js::STRINGS.de` remains).
- `r12pre/find/D4-k2` help-anchor check: `help_anchor_loss=0 cells` of `2650` (`530` fields, `null_control_en_loss=0`).
- `r12pre/find/D6-k2` Swedish/Norwegian checks: `comfort_weight` label `MISMATCH=0 OK_FIELDS=19 []`; `oppvarmingsdagen` `MISMATCH=0 NULL=0`.

## Red checks

None observed in any executed check. Full `tests/entities.py` and the tail of `tests/doc_claims.py` (past line 6095) exceeded the 600s command timeout on the loaded shared VM (full `tests/entities.py` translation/style slice passed `174 OK, 0 FAIL`, and `tests/doc_claims.py` logged `479 ok, 0 FAIL` through `supported-installs`). CI runs the full scoped suite (`22` scripts).

## Forward-carry

- `custom_components/heatpump_optimizer/topology.py` (`#4544` / `D6-k3-4`, `D6-s11-13`): wood caption gating, `wood-tank top probe` -> probe (top or bottom), `no_valve` standing loss qualification, and combi hot-water heading across six languages; moves goldens (`tests/golden/coord_pv_forecast_sensor.json`) and tests (`tests/features.py`, `tests/card.mjs`). Carry: dismissed: the carry check reads the round 11 roster until main holds round 12's, so it refuses `R12-TEXT-product-strings` and `#4544`; reported to the orchestrator for `R12-TEXT-product-strings` p2
- `custom_components/heatpump_optimizer/entry_config.py`, `sensor.py`, `climate.py` (`#4545` / `D6-k3-5`, `D6-k3-6`, `D6-k3-7`): two factory-reset reasons, lifetime accumulator `period` month clause (moves goldens), and `climate.py` INFO log ordering after `await`. Carry: dismissed: the carry check reads the round 11 roster until main holds round 12's, so it refuses `R12-TEXT-product-strings` and `#4545`; reported to the orchestrator for `R12-TEXT-product-strings` p2
- `custom_components/heatpump_optimizer/thermal_model.py` (`D6-s11-11`): unreadable `dhw_windows` warning says `always-available hot water` while schedule-on falls back to learned/default windows (`dhw_planner._effective_dhw_windows`). Carry: dismissed: the carry check reads the round 11 roster until main holds round 12's, so it refuses `R12-TEXT-product-strings`; reported to the orchestrator for `R12-TEXT-product-strings` p2
- `custom_components/heatpump_optimizer/store_schema.py` and `store.py` (`D6-s11-12`): `total_sek` already uses `unread=_RESTATED`; verify remaining `whole=` reason texts (`quarter_factors`, `quarter_days`, `duty_counts`, window buckets) and `%d` path count. Carry: dismissed: the carry check reads the round 11 roster until main holds round 12's, so it refuses `R12-TEXT-product-strings`; reported to the orchestrator for `R12-TEXT-product-strings` p2
- `custom_components/heatpump_optimizer/narrative.py` (`D6-s6-11`): comfort-floor wording (`golvet`/`lattia`/`gulvet`) plus wind/rain and solar-surplus narrative templates. Carry: dismissed: the carry check reads the round 11 roster until main holds round 12's, so it refuses `R12-TEXT-product-strings`; reported to the orchestrator for `R12-TEXT-product-strings` p2
- `custom_components/heatpump_optimizer/services.yaml` (`D6-k2-9`, `D4-s2-06`): `wood_price_sek_m3` selector `unit_of_measurement: SEK/m³` still hard-coded to SEK. Carry: dismissed: the carry check reads the round 11 roster until main holds round 12's, so it refuses `R12-TEXT-product-strings`; reported to the orchestrator for `R12-TEXT-product-strings` p2
- `custom_components/heatpump_optimizer/comfort_band.py` and `config_flow.py` (`#4423` / `D4-k2-A5`, `D4-k2-B1`): pass numeric bounds as `description_placeholders` for conflict/range error keys (`config_flow.py` is outside `p1` roster `files`). Carry: dismissed: the carry check reads the round 11 roster until main holds round 12's, so it refuses `R12-TEXT-product-strings` and `#4423`; reported to the orchestrator for `R12-TEXT-product-strings` p2
- `custom_components/heatpump_optimizer/services.py` and `coordinator.py` (`D10-s2-01`): fixed English messages beside `translation_key`. Carry: dismissed: the carry check reads the round 11 roster until main holds round 12's, so it refuses `R12-TEXT-product-strings`; reported to the orchestrator for `R12-TEXT-product-strings` p2
- `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` (`#4547` remaining 1 instance: `STRINGS.de` quote style): out of scope for `R12-TEXT-product-strings` per ADR-R12-050. Carry: dismissed: the carry check reads the round 11 roster until main holds round 12's, so it refuses `R12-TEXT-card`; reported to the orchestrator for `R12-TEXT-card`
- `docs/configuration.md` (`D5-s2-04`): repeated clause and `"both sensors"` after naming three; out of scope per ADR-R12-050. Carry: dismissed: the carry check reads the round 11 roster until main holds round 12's, so it refuses `R12-TEXT-docs-setup`; reported to the orchestrator for `R12-TEXT-docs-setup`
- Remaining sentence-level rows in `D6-s6-13`, `D6-s8-01`, `D6-s9-01`, `D6-s10-01`, `D6-s11-14` whose underlying behaviour is under open groups or unpatched at `5058e9d1086f` should be re-checked after `p2` and verified by `R12-TEXT-verify-strings`. Carry: dismissed: the carry check reads the round 11 roster until main holds round 12's, so it refuses `R12-TEXT-verify-strings`; reported to the orchestrator for `R12-TEXT-verify-strings`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
