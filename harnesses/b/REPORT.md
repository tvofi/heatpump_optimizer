# Re-verification, worker b (HEAD = origin/main 9fdad610)

BRIEF.md names 5f85c2f1. It is an ancestor of HEAD, 325 commits back; 72 production and 1020 test files differ (`git diff --stat 5f85c2f1 HEAD -- custom_components tests`). Every row below is for 9fdad610 only. The async_step_dhw line exists on both.

Reproducers in this folder; `bash run1.sh <name>...` runs each with and without --null (`run.sh` likewise). Exit 1 = fault shows (r_4704/r_4463 nulls: see the printed line; r_4463 --null "accepted" lists the readable entity and exits 0).

| id | status | guarding file:line symbol | evidence | note |
|---|---|---|---|---|
| 4710 | REPAIRED | hybrid_source.py:195,221,243; wood_fuel.py:179,429,529; price_model.py:1047; scenario_offer.py:383 (all EntryConfig.from_mapping) | ran r_4710, scan_readers.py | 0 of 30 probes disagree; component enumeration below |
| 4433 | REPAIRED | thermal_model.py:1258 dhw_windows_save_updates; config_flow.py:2980,3996,4005 | ran r_4433 | Hot water and pre-fill pages turn planning on |
| 4417 | REPAIRED | config_flow.py:944 _freq_range_errors, :3687 | ran r_4417 | 250/1 refused at menu and close; a previously stored inverted pair is not revisited (read) |
| 4463 | REPAIRED | config_flow.py:468 price_entity_error, :2846, :3680; price_model.py:1002 series_error | ran r_4463 | absent/numeric/unavailable refused at setup and options |
| 4702 | REPAIRED | scenario_offer.py:362 _UNIT_NORMALIZERS, :369 | ran r_4702 | MW/mW/K/kJ/none/unlisted agree with inputs |
| 4465 | REPAIRED | config_flow.py:529 identity_update raises AbortFlow; services.py:1012-1037 | ran r_4465 (options menu/close, reauth) | service path read |
| 4484 | REPAIRED | entry_config.py _OneOf.__call__ (isinstance str), stored_repairs | ran r_4484 | 12 choice keys, 72 runs, 0 failures |
| 4418 | REPAIRED | www card PlanSource.resolveEntity (plan_kind check) | ran r_4418_4426.mjs | editor picker narrowing: read (tests/card.mjs) |
| 4424 | REPAIRED | config_flow.py _price_page (vol.Required(own)), async_step_price_tibber/_sensor | ran r_4424 | |
| 4426 | REPAIRED | www card parseConfig currency check | ran r_4418_4426.mjs | 5, {}, ["EUR"] refused |
| 4704 | REPAIRED | supply_hold.supply_on -> inputs.switch_reads; pump_slots.py:59; away.py:201,210 | ran r_4704 | 0 disagreements |
| 4705 | REPAIRED | hybrid_source.py:221 cost_per_kwh (EntryConfig), _finite deleted | ran r_4705 | |
| 4708 | REPAIRED | hybrid_source.py:438-447 _plan_metrics (heat_price raw prices) | ran r_4708 | |
| 4709 | REPAIRED | ledger.py:454 savings_pct; optimizer.py:3497,3965 | ran r_4709 | near-zero baseline -> None |

No LIVE or UNCLEAR instance rows. One LIVE finding outside the 14 (below).

## Component enumeration for 4710 / 4704 (scan_readers.py, output in scan_readers.out; classification by read)

Raw readers left (file:line in scan_readers.out):
- bool()/truth tests of flags and entity slots (config_flow, thermal_model, hybrid_source, wood_fuel, scenario_offer, settings_index, setup_page, flow_meter, process_plant, topology, quick_setup): same result as EntryConfig _flag/_entity = bool(value). No reader default differs from the const default (only scenario_offer.py:774, a fallback chain).
- Text/choice str()/`or`: grid_fee.py:105, entry_config.py:745, thermal_model.py:1158,1174, quiet_windows.py:802, config_flow.py:3965: same for stored text.
- thermal_model._tabled_values (:1087) and bool loop (:1100): raw numbers. Differ from EntryConfig only for a stored 0 under _nonzero_number keys (heat_pump_cop_nominal; dhw_tank_volume, where 0 = no tank is deliberate and tested). Not storable by pages or services (min 1.5 / 50 via option_range).
- thermal_model.py:1214,1216 (combi), :1863,:1882 (flow heat / lift <= 0 -> default, not storable: selector min 0.5): same or unstorable.
- grid_fee.py:126 float() vs _whole int: differ only for text like "60.0", which no writer stores.
- setup_history.py:187 float(stored heat loss), quick_setup.py:170, setup_check.py:478-521 finite_float: no differing result for a stored number.
- thermal_model.py:1238 `buffer_cooling_rate or derived` (one-time migration): 0 means derive, as the model reads 0.
- finite_float of service/form input (wood_fuel.py:432, repairs.py:89, presets.py:318, quick_setup.py:300): not stored-value readers.

One differs for a storable state: config_flow.py async_step_dhw, LIVE, below.

On/off parsers not via parse_bool/entry_config:
- entry_config._flag is bool(), so a stored "false"/"off" would read on; pages and service schemas (cv.boolean) store real booleans.
- away.py:195 and :758 calendar `== "on"`; inputs.py:591 climate `== "off"`: HA emits only lowercase domain states; no real difference.

## LIVE (outside the 14): setup Hot water step turns off hot water a chosen tank sensor had on

config_flow.py `async_step_dhw`: `"suggested_value": bool(held.get(CONF_DHW_ENABLED, False))`. Evidence: ran `e2e_dhw.py` (real flow steps, each form submitted as shown; tibber check stubbed; HA frontend's posting of a suggested False is emulated).

| run | model before step | suggested | stored | ThermalParameters.dhw_enabled |
|---|---|---|---|---|
| A Continue setup, tank sensor, untouched | True | False | False | False |
| B same, box ticked | True | False | True | True |
| C no sensor, untouched | False | False | False | False |
| D Finish setup now, sensor (no dhw step) | - | - | absent | True |
| E Quick setup, sensor, untouched | True | True | True | True |
| F reconfigure key-absent entry, add sensor | False | (no dhw step) | absent | True |
| G reconfigure, sensor already chosen | True | (no dhw step) | absent | True |

- Initial setup is the only affected path. Reconfigure never opens the step.
- Key absent with sensor exists: path D (also F, G), and pre-explicit-flag entries.
- User sees: "The house has a hot water tank" / "On: hot water is planned and the tank charged. Leave off unless the heat pump really heats a tank — the other fields only apply when this is on." The sensor field: "Hot water tank temperature sensor / Optional but recommended...".
- What they get: no hot water planned, despite the sensor. Once per setup. Recovery: Quick setup on Configure, the service's dhw toggle, or (per #4433) saving a hot water window.
- History: 3110b24df0 (tvofi, 2026-09-27, R9 D12-s3-01) introduced the False suggestion so an untouched submit "answers no instead of storing keys whose presence configures the plant"; 7e154fdf0d (2026-12-24) changed self._data to held. The concern was the page's own defaulted tank size/windows. Neither commit nor any test I read says "off" with a user-chosen sensor is meant. Against it: quick_setup.suggested_answers suggests dhw_enabled_from_config (#4442), and changed_answers says an unasked "no" is not stored over a tank sensor.
- Verdict: LIVE (P2). The owner may still rule it a question that defaults to no.
- Repair (one module): `"suggested_value": held.get(CONF_DHW_ENABLED, dhw_enabled_from_config(self._data))`. Use self._data, not held, for the fallback so the page's defaulted fields do not count. Not implemented or tested.
- Tests pinning present behaviour, all with no sensor, so the repair should keep them green (not run): tests/config_flow_steps.py:12075 ("never answered ... suggests no"), tests/entities.py:3539, tests/features.py ~1771-1790. No test pins the with-sensor case. tests/entities.py P2 registry dispositions this read as "answer read-back".
- Zones step: not the same fault for floor sensors (TWO_ZONE_FIELDS holds no sensor key; read).
