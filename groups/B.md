# D17-k1 group B — options-flow fields and steps (entities, entities_metering, entities_pump, modbus_prefill)

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Harnesses under `dev/audit/rounds/r12pre/D17-k1/B/`
(tree root, `PYTHONPATH=tests/hastub python3 <harness> [--perturb]`). Shared builders: `_common.py`
(options flow, submit), `_cycle.py` (a real coordinator with real `_async_update_data` cycles, from
`tests/cycle_lane.py`'s `_measure`; a fresh entry id per build so the store stub carries nothing between runs).
Method: per item, the documented effect from strings.json / docs/configuration.md turned into an
oracle before I read the implementation, then driven through the options flow (frontend-shaped posts:
rendered defaults and suggestions plus edits) and/or real coordinator cycles, with feature on/off arms,
and a coordinator rebuilt from the saved entry as the restart.

## Findings

| id | item | harness | reading (baseline / perturbed) | severity |
|---|---|---|---|---|
| D17-k1-B1 | option modbus_prefill.dhw_windows | b1_prefill_dhw_windows.py | dhw_planned 0 / 1 (perturbation: entry without the explicit dhw_enabled key) | medium |
| D17-k1-B2 | option entities_pump.heat_pump_dhw_booster_entity | b3_booster_runs.py | rescues_booked 0 of 3 switch-ons / 3 (optimization_interval 5); spanning control 1 / 1 | low |
| D17-k1-B3 | option modbus_prefill.after_save (first form) | b7_prefill_first_after_save.py | closes 0 / 1 (carry form-1 choice); offer_carried 1 / 1 | low |
| D17-k1-B4 | option entities_pump.pump_duty_mode (Control's 90-minute hot-water-only cap) | b9_dhw_lease.py | max_dhw_only_min 173.0 / 91.0 (lease on the served duty), room 16.0 under planned 19.0; null control room 23.0: 300 / 300 | high |

Details, evidence and fixes are in `B.jsonl`.

## Every item

Command abbreviations: b0 = b0_nav.py, b2 = b2_prefill_fields.py, b4 = b4_pump_survey.py,
b5 = b5_prefill_device.py, b6 = b6_entity_pages.py, b8 = b8_mode_legs.py.

| item | verdict | command and number |
|---|---|---|
| option entities.after_save | non-finding | b0: route_ok_entities=1 (menu -> menu_sensors, close -> create_entry, never stored); --perturb (choice ignored) -> 0 |
| option entities_metering.after_save | non-finding | b0: route_ok_entities_metering=1; --perturb -> 0 |
| option entities_pump.after_save | non-finding | b0: route_ok_entities_pump=1; --perturb -> 0 |
| option entities_pump.dhw_hysteresis_entity | non-finding | b4: dhw_hyst_early_kwh=0.0 (null, no hysteresis: 1.138 kWh in 4 h, tank 50 C, target 55, 10 K); dhw_hyst_f_k=10.0 from 18 degF |
| option entities_pump.fault_hold | non-finding | b4: faulthold_writes_on=0 vs off=6 (Control, fault on 30 min, fresh coordinator = restart case); faulthold_heatcurve_writes_on=0 vs off=1; faulthold_switch_off_on=0 |
| option entities_pump.heat_pump_backup_heater_entity | non-finding | b4: cop_blocked_backup=1 (none 0); freeze reason stays None, so house learners keep running |
| option entities_pump.heat_pump_capacity_limited_entity | non-finding | b4: cop_blocked_caplimit=1 (none 0). Control's night-switch hold checked in a scratch probe only (turn_on inside a card silent window, turn_off outside), not committed |
| option entities_pump.heat_pump_defrost_entity | non-finding (partial) | b4: freeze_defrost=defrosting (none: None). The defrost energy accounting was not driven |
| option entities_pump.heat_pump_dhw_booster_entity | finding D17-k1-B2 | b3 |
| option entities_pump.heat_pump_duty_entity | non-finding | b4: duty_entity_keeps_dhw=1 (sensor hot_water for 3 min keeps the select in hot water; null arm with no duty entity writes Heating) |
| option entities_pump.heat_pump_fault_entity | non-finding (partial) | b4: freeze_fault=pump_fault; fault_log.flag_text keeps a numeric reading as hex (17 -> 0x0011, scratch check). Duty-switch measurement discard not driven |
| option entities_pump.heat_pump_fault_text_entities | non-finding | b5: fault_rows=1 (description E5 then OK -> one 20 s episode, code E5, source text), fault_rows_after_restart=1; the four-entity cap is held by the page (tests/config_flow_steps.py opt_fault_text, not my oracle). The 200-row retention was not driven |
| option entities_pump.heat_pump_mode_entity | non-finding | b4: mode_dhw_only_space_kwh=0.0 with the select in "DHW (Hot Water)" (null "Heating": 148.477) |
| option entities_pump.heat_pump_online_entity | non-finding | b4: freeze_online=pump_offline |
| option entities_pump.heat_pump_return_temp_entity | non-finding | b4: floor_c_ret40=45.0 (40 C return + 5 K lift; null, no return: 35.0) |
| option entities_pump.heat_pump_supply_temp_entity | non-finding | b4: supply_plan_delta_kwh=0.0 with the lift pricing off (bias learned 25.98 K); with flow_curve_cop_enabled the plan moves 27.257 kWh |
| option entities_pump.mode_leg_dhw_min_minutes | non-finding | b8: min_dhw_10_10=10.0 (null 0/0: 8.0), 8 h, minute ticks |
| option entities_pump.mode_leg_heat_min_minutes | non-finding | b8: min_heat_between_10_10=10.0 (null 0/0: 6.0) |
| option entities_pump.no_cooling_circuit | non-finding | b4: nocool_writes_on=1, off=0 (duty Off, the default); scratch probe also showed 0 writes under fault hold and with the optimizer off, for every duty mode |
| option entities_pump.pump_duty_mode | finding D17-k1-B4 (the hot-water-only cap); the rest held | b9: max_dhw_only_min=173.0 > 90. Held: b4 duty_writes_off=0, duty_writes_observe=0, Control writes (faulthold_writes_off=6), ledger_rows_after_restart=5 (5 before) |
| option entities_pump.space_hysteresis_entity | non-finding | b4: floor_c_ret40_hyst8=48.0 (vs 45.0 without) |
| option modbus_prefill.after_save | finding D17-k1-B3 (first form); the preview form's choice routes: b0 route_ok_modbus_prefill=1 |
| option modbus_prefill.compressor_freq_sensor | non-finding | b2: suggest_mismatch=0, saved_mismatch=0, coord_mismatch=0, filled_slot_suggested=0 |
| option modbus_prefill.dhw_legionella_interval_days | non-finding | b2 (7 // 3 days = 2.0); --perturb (7-day bitmap) -> suggest_mismatch=1 |
| option modbus_prefill.dhw_legionella_temperature | non-finding | b2 (0195H x 0.1 = 65.0) |
| option modbus_prefill.dhw_min_temperature | non-finding | b2 (0196H x 0.1 = 44.0) |
| option modbus_prefill.dhw_setpoint | non-finding | b2 (0194H x 0.1 = 53.0) |
| option modbus_prefill.dhw_temp_entity | non-finding | b2 (suggested only while empty) |
| option modbus_prefill.dhw_windows | finding D17-k1-B1 (the suggestion itself holds: b2, 05:30-07:15) |
| option modbus_prefill.heat_pump_capacity_limited_entity | non-finding | b2 |
| option modbus_prefill.heat_pump_fault_entity | non-finding | b2 (package HP Alarm); b5 device route saved_fault_slots=2, coord_fault_slots=2 |
| option modbus_prefill.heat_pump_fault_text_entities | non-finding | b5: device_suggests_fault=1; --perturb (slot already set) -> 0 |
| option modbus_prefill.heat_pump_max_power | non-finding | b2 (9.1 kW / COP 3.5 = 2.6); b4: plan_max_kw_at_max2=2.0 |
| option modbus_prefill.heat_pump_return_temp_entity | non-finding | b2 |
| option modbus_prefill.heat_pump_supply_temp_entity | non-finding | b2 |
| option modbus_prefill.mixing_valve_write_target_kind | non-finding | b2: two_zone_valve_ok=1 (flow suggested on two-zone only) |
| option modbus_prefill.modbus_prefill_prefix | non-finding | b2: prefix_stored_without_package=0 (default "hp" omitted as unchanged) |
| option modbus_prefill.outdoor_temp_entity | non-finding | b2 |
| option modbus_prefill.prefill_device | non-finding | b5: device route suggests and saves (saved_fault_slots=2) |
| option modbus_prefill.prefill_offer | non-finding | b0: offer_kept=1 (stored True survives an untouched visit), offer_off_saved=1, offer_install_wide=1 |
| option modbus_prefill.silent_mode_power_fraction | non-finding | b2 saves/reaches the coordinator; b4: plan_max_kw_in_silent_window=3.5 (0.7 x 5.0) |
| option modbus_prefill.silent_mode_windows | non-finding | b2 (0206H/0207H = 22:30-06:00); b4 window cap above |
| option modbus_prefill.space_setpoint_unit | non-finding | b2 (100DH = 0 -> flow) |
| options-step entities | non-finding | b6: page_mismatch_entities=0, cleared_still_read=0; --perturb (no clearing) -> 1 and 1; b0 menu_lists_entities=1 |
| options-step entities_metering | non-finding | b6: page_mismatch_entities_metering=0; b0 menu_lists=1 |
| options-step entities_pump | non-finding | b6: page_mismatch_entities_pump=0; b0 menu_lists=1 |
| options-step modbus_prefill | non-finding (two findings above on its fields) | b2 saves reach the rebuilt coordinator (coord_mismatch=0); b0 menu_lists_modbus_prefill=1 |

not_reached: none by item. Partial coverage, stated above: defrost energy accounting, the fault entity's
duty-switch discard and the 200-row fault retention cap were not driven.

## Leads outside D17

- D17/config-flow seat (wizard), `custom_components/heatpump_optimizer/config_flow.py`
  `async_step_device_prefill` / `async_step_dhw`: docs/configuration.md:148 says keeping the pump's
  hot water schedule on the setup wizard's pre-fill screen "turns hot water planning on", but the
  wizard's later Hot water step and Quick setup store an explicit dhw_enabled (False when untouched),
  which wins over the window's presence (same mechanism as D17-k1-B1). Not measured here.
- D3/D14 (test instruments), `custom_components/heatpump_optimizer/pump_arbiter.py` `_reader`: the
  arbiter builds its InputReader without the Home Assistant clock (stdlib fallback), unlike the
  coordinator's reader. Production is unaffected (both clocks are real time), but a harness that freezes
  `homeassistant.util.dt` sees every arbiter read age against the wall clock (the actual-duty sensor read
  as `stale`, 486962 min), so arbiter behaviour that depends on input age goes untested under a frozen
  clock. My harnesses b4/b8 align the fallback in memory.
- D5 (docs), `custom_components/heatpump_optimizer/fault_log.py` `HEALTHY`: the help text calls the
  no-fault words "OK, normal or an idle word"; the set also holds activity words (active, running,
  heating, heat) and offline/disconnected, which a fault description reading those would not record.

## exposure

Read: custom_components/heatpump_optimizer/strings.json (options.step.entities, entities_metering,
entities_pump, modbus_prefill, grid_connection, hot_water, selector.after_save), docs/configuration.md
(the options-flow tables for these pages, After saving, Pre-fill sections, the telemetry table),
README.md line 1144 (silent windows). No earlier round's findings, registers or backlog were read.

universe=47 examined=47
