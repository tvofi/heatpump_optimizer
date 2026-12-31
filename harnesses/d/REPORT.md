# Seat d: class P2 (#3744) and #4458 #4452 #4697 #4698, on 9fdad610b6dde673db474719a0c1ba8b0383131c (git rev-parse HEAD; the brief named 5f85c2f1, the checkout was already at 9fdad610 when the runs began)

Paths are under custom_components/heatpump_optimizer/. `ran` = production symbol driven; `test` = the named regression checks in tests/ run alone with harnesses/d/slice.py (FILE FIRST LAST); `read` = code only.
Ported harnesses (renamed symbols) are under port/, outputs under out/.

## Findings (23)
| id | status | file:line symbol | evidence | note |
|---|---|---|---|---|
| D2-s1-01 | REPAIRED | cop_law.py:189 carnot_ratio (one law) | ran port/d2/batch_parity.py: 0 mismatches | scalar = batch |
| D2-s1-02 | REPAIRED | valve_store.py:1099 nzone_valve_delivery (np.maximum 0) | ran batch_parity: 0; read floor | |
| D12-s2-01 | REPAIRED | entry_config.py:732 two_zone_from_config | ran two_zone_auto: invented_zone_cells=0 | |
| D12-s3-01 | REPAIRED | thermal_model.py:1553 declared_modulation | ran modulation.py: on_off failing cells 0 | |
| D12-s3-02 | REPAIRED | setpoint_check.py:189 grid.bounded(hi=dhw_hard_max_temp) | ran repairs_surfaces: bad_fix_writes=0; test features.py 66293-67810 | |
| D1-s3-04 | REPAIRED | worker_pipe.py:58 reap_killed | test features.py 102262 | atexit arm still waits unbounded on purpose (#533, documented in _shutdown_process_pool); repro/r_atexit_wait.py shows it |
| D16-s1-03 | REPAIRED | pump_arbiter.py:554 _space_target (lifted) | test features.py D16-s1-03 + null | |
| D16-s2-03 | REPAIRED | pump_arbiter.py:1820 _lead_mode drops stale record | test features.py D16-s2-03 + null | |
| D17-s1-02 | REPAIRED | config_flow.py:2503 _omit_unstored_computed | ran h_computed: kept_value_lost=0/8 | |
| D17-s3-51 | REPAIRED | dhw_schedule.py:448 windows_in_force | ran dhw_window_weekday: cells_wrong=0/336 | |
| D1-s2-52 | REPAIRED | coordinator.py:6473 _indoor_humidity_value | ran humidity_reader_settings: config_arms_disagree=0 | |
| D10-s2-01 | REPAIRED | config_flow.py:2998 _async_save_reconfigure (placed) | ran port/d10: shadowed=0, null 0 | |
| D12-s1-01 | REPAIRED | coordinator.py _build_plan_views | ran plan_zone: zone_rows=0 | |
| D15-s1-04 | REPAIRED | store_schema.py:207 predicted_cost null allowed; :572 armed/*/entity_id,value | ran repro/p_d15.py: row kept 1/1 | |
| D15-s1-05 | REPAIRED | thermal_learning.py:789 _learned_pairs(least=0) | ran repro/p_d15.py: count-0 bucket reloads | |
| D17-s1-03 | REPAIRED | config_flow.py thermal_model page | ran port/d17s1/h_zone: no-effect rendered fields 0 (4 newer fields without a probe value skipped) | |
| D17-s2-03 | REPAIRED (by disclosure) | strings.json quick_setup data_description; quick_setup.py:25-33 | read | plan still ignores wood tank without throttling valve; page now says so |
| D17-s3-01 | REPAIRED | services.py:613 handle_run_optimization | ran port/f01: service 2.0 = button 2.0 | |
| D17-s3-02 | REPAIRED | services.py:778 _refuse_house_fields_on_two_zones | ran port/f02: two zones refuse both fields | |
| D2-s3-06 | REPAIRED | tariff.py:1056 _exact_topk_sum [-k:] | read | |
| D7-s3-04 | REPAIRED | const.py:232 WATER_SPECIFIC_HEAT; drift.py:42 utc_instant; entity.py:201 payload_number; replay_doc.py:295 numeric | ran repro/p_numbers.py (TZ=Asia/Tokyo) | water constant read |
| D8-s1-01 | REPAIRED | sensor.py:2938 _gap_probe_terms (dhw_enabled_from_config) | read (old harness import renamed) | |
| D8-s1-03 | REPAIRED, then changed on purpose | sensor.py MonthlySavingsSensor._open_saving/_waiting_for | ran monthly.py + read | state is again "unknown" while the open month waits (avail_none_cycles=9), by design so receipts survive (entities.py R11-MONTHLY-SAVINGS); waiting_for attribute says why |

## Sweep instances (32)
| instance | status | evidence |
|---|---|---|
| upper_floor_thermal_mass / lower_floor / inter_zone (3, one zone) | REPAIRED: services.py:748 _refuse_zone_fields_on_one_zone | ran port/f02 + port/auto_switch.py (under auto the call switches to two zones at the reload its options write causes) |
| _apply_result_payload upper/lower temps | REPAIRED | ran: 0 non-null rows on one zone |
| boost._window_open (boost.py:1131) | REPAIRED | ran repro/p_windows.py |
| _async_drive_pumps -> pump_schedule.py:52 vvc_should_run_at | REPAIRED | ran p_windows.py |
| dhw_learning.py:766 draw label | REPAIRED | ran the gate expression (windows_in_force); fold itself read |
| replay_doc._number | REPAIRED | ran p_numbers.py |
| _run_in_process wait | REPAIRED | test (D1-s3-04) |
| _indoor_humidity_value; _async_save_reconfigure; CONF_HOUSE_THERMAL_MASS; house_heat_loss_coefficient; house_thermal_mass; _build_plan_views | REPAIRED | ran (findings above) |
| setpoint_check._dhw; DhwSetpointRepairFlow | REPAIRED | ran + test |
| debugger._repair/_kept; capacity envelope fold/load | REPAIRED | ran p_d15.py |
| pump_arbiter._space_target; _write/_lead_mode | REPAIRED | test |
| _omit_unstored_computed; handle_run_optimization; _dhw_in_demand_window | REPAIRED | ran |
| quick_setup.derive wood | REPAIRED (disclosure) | read |
| sensor._gap_probe_terms 4.187; rank_sensor_gaps dhw row | REPAIRED | read |
| open_meteo naive instant; entity.payload_number; sensor._as_float; replay_doc.numeric | REPAIRED | ran p_numbers.py |
| MonthlySavingsSensor._waiting_for | REPAIRED (see D8-s1-03) | ran |

## Issues
| id | status | file:line symbol | evidence |
|---|---|---|---|
| #4458 | REPAIRED for the reported set-ups; LIVE residue | pump_arbiter.py:1143 _row_mode, _idle_row | test features_actuation 5030-5200; ran repro/r_4458.py |
| #4452 | REPAIRED | coordinator.py:3184 _fixed_mode_action honours pins | ran tests/manual_plan.py fixed_mode_manual_pins checks |
| #4697 | REPAIRED | learning_freeze.py:166 (TANK_DRAW, PLANT) | test features_model 9683-9727 |
| #4698 | REPAIRED | coordinator.py:7824 record_setpoint_override | test features_actuation 3885-3996 |

## LIVE: #4458 residue
- Where: pump_arbiter.py:1143 _row_mode -> _mode_for("dhw") (pump_arbiter.py ~1279) returns HEATDHW when the select has no DHW-only option; _idle_row then has no space set-point to lower.
- Repro: `repro/r_4458.py` exit 1: block_in_force=(True, False), mode='Heat + DHW', switch on, tank_set=30. Null `--null` (select offers DHW (Hot Water)) exit 0.
- Set-ups: Pump duty Control, hot-water tank, mode select without single duties (the GCHV Modbus list Off / Cool + DHW / Heat + DHW), no space set-point entity (the field is optional).
- Arrives by: the Block Space Heating switch (or the block service), for the whole two hours, every press on such an install. Callers upstream do not prevent it: full_block is False (space only), so the supply is not switched off.
- User sees: the house keeps being heated (cost) while the card and README say space heating is held at zero. The pump_duty_mode option text describes lowering "the other duty's set-point" and does not cover the case with none.
- Not verified on a real pump: that Heat + DHW heats on its own curve with the block in force.
- Smallest repair (not tried): where a space block leaves neither a heat-excluding mode nor a space set-point, refuse the block press or raise a repair notice naming the missing set-point entity. Switching the supply off would also stop hot water. Within boost.py/pump_arbiter.py plus strings.

---
# Follow-ups (same sha 9fdad610; publishable reproducers in repro/: run from the repository root with PYTHONPATH=tests/hastub:tests:custom_components; exit 1 = fault, 0 with --control)

## Unpaired P2 pairs
| pair | status | evidence |
|---|---|---|
| card window grammar / server weekly parser | LIVE F1 | ran repro/r_dayless.py, p_card_windows.py |
| card quietOverlapProblem / quiet_windows.overlap_problem | consequence of F1 (26/3000 verdicts differ, 0 otherwise) | ran p_card_windows.py |
| card clockInDemandWindow / server clock | LIVE F3 | ran repro/r_card_timezone.py |
| boost.py overlay / operation mode (what is written) | LIVE F2 | ran repro/r_boost_off.py |
| boost.py / silent windows, global boost mode | same answer | read pump_arbiter.py:1043 _silent_target |
| boost blocks / supply_hold minimum run | documented delay, no fault | read |
| off_restore / pump_arbiter.supply_on | one reader, inputs.switch_reads | read; off_restore internals otherwise not compared |
| supply_hold.tank_reason / boost._dhw_floor | different questions (window, < against <=) | read |
| duty_switch / pump_arbiter, dhw_start start threshold | one function, thermal_model.dhw_start_below_c | read only; duty_switch learning not compared |
| disinfection.py / legionella.py | no divergence seen | read only, NOT driven |
| card money, savings, plan totals, units | rendered from published figures; tiles add the two per-channel plan totals | read only |

## F1 (LIVE, high): windows with no day selector typed before the first selector are dropped on EVERY day
- dhw_schedule.py:362-372 parse_weekly_windows: a dayless segment is added to the week only if a selector segment already came; earlier ones are lost when `weekly` is created, on the named days too (Saturday gets only the weekend window).
- `06:00-08:00, weekend 09:00-10:00` -> Monday [] (null order `weekend 09:00-10:00, 06:00-08:00` -> Monday 06-08). The module doc (line 24-26) and the options text say a range without a selector applies every day; the flat parser and the card read it so.
- Arrives by: the card editor (formatWindows keeps row order: add a weekend row below existing daily rows -> `06:00-08:30, 17:00-22:00, weekend 08:00-09:30` -> no weekday hot water at all, and Saturday loses the daily windows), the options text field, apply_schedule. No validator refuses it.
- User sees: no guaranteed hot water on weekdays; the editor then shows only the weekend window. Same parser serves silent and pump-off windows (`12:00-13:00, weekend 14:00-15:00` -> Monday off window gone, pump runs when told not to).
- Repair: collect dayless segments and add them to all seven days after the loop; a few lines in dhw_schedule.py. An install storing such a spec gets more hot-water time after the fix.

## F2 (LIVE, low-medium): boost published while the optimizer is Off
- coordinator _overlay_boost/_apply_action (5201, 5272): the overlay is applied in every mode, the writes are skipped in Off. Switches and set_boost do not refuse.
- mode=off: published mode=boost, heat_pump_on=True, 5.0 kW, no service call; auto writes 4.
- User sees a running boost and "boost" heat pump action, house not heated. The manual-plan sibling already stops reporting in Off (#4452).
- Repair: refuse the press in Off, or skip the overlay in Off (boost.py/coordinator).

## F3 (LIVE, low): card judges hot-water windows on the browser clock
- card clockInDemandWindow uses Date.getHours; no hass.config.time_zone anywhere in the card. 06:30 Stockholm, window 06-08: London browser says outside.
- Only for a browser in another time zone than Home Assistant; affects the card's band/overlay, not control.

## #4458 residue: options for the planner (line counts are estimates)
| option | code | strings | safe everywhere? |
|---|---|---|---|
| refuse the space-only block press | ~40-50 (predicate in pump_arbiter.py, services.py handle_set_boost, switch.py BlockSpaceSwitch) | strings.json exceptions + 6 translations (da de en fi nb sv) | no: must not refuse channel all; an unavailable mode select or set-point entity makes the answer flap |
| repair notice while the block cannot gate | ~20-30 (pump_arbiter.py set/clear issue) | strings.json issues + 6 translations; pump_duty_mode text, README ~line 715 optional | yes: changes no write; does not make the block work |
| switch supply off when no hot water is due | ~30-50 (boost/pump_arbiter/supply_hold) | README says a single-duty block leaves supply on; docs + option text | no: a third "is hot water due" predicate, can stop reheat, min run/pause delays it, nothing without a supply switch |
Recommendation: the notice (optionally plus refusal later).
- How common: not measurable from the repo. No preset or prefill produces it: modbus_prefill.py suggests set-point UNIT and write-target kind but neither the mode entity nor the space set-point entity; device_prefill/name_match suggest neither. The list comes from the external GCHV package (register 44), chosen by hand (docs/configuration.md:1028, which also points at register 401 as the space set-point). So: GCHV package + Control + that optional field left empty (or misdeclared/unavailable).
