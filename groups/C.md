# D17-k1 group C: feature behaviour, options away / comfort / heat_curve / rooms / tuning

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Every item was set as a user sets it: the
real options flow (`HeatPumpOptimizerOptionsFlow`, sections and `after_save` included, with a
finished flow's data applied as HA's manager does), then a real `HeatPumpOptimizerCoordinator`
on that entry (rig: `dev/audit/rounds/r12pre/D17-k1/C/rig.py`, the `tests/plants.py:_r9f13_make`
pattern, in-process solve). "Restart" means a fresh `FakeEntry` with the same id and options
over the same hass and stores. Run every command from the tree root with `PYTHONPATH=tests/hastub`.
Non-finding probes are under `dev/audit/rounds/r12pre/D17-k1/C/nf/` (`nf/` below).

## Findings

- **D17-k1-C1** (high): Economy mode, and an open window with "Ease heating while a window is open"
  on, raise the away floor to 15 C when `away_temperature` is below 15 C (`away.py:435`). At away
  10 C the mean planned room is 13.881 C in economy against 10.212 C in auto (+3.668 K, 50.6 against
  16.4 kWh). With `ECONOMY_ABSOLUTE_FLOOR=0` the gap is -0.210 K. Null control at away 18 C: -0.230 K on
  both readings. `away_economy_floor.py [--perturb]`
- **D17-k1-C2** (medium): while away, the hot-water plan still charges for the expected draws and
  the window ready temperatures. With the tank at 40 C and the away minimum at 20 C it plans
  1.677 kWh and heats the tank to 47.19 C (`dhw_preheat`). With the draws zeroed it plans 0.000 kWh.
  Null control at home: 4.885 kWh on both readings. `away_dhw_draws.py [--perturb]`
- **D17-k1-C3** (medium): the recovery ramp is sized to the weekday comfort at the current hour
  (`coordinator.py:9608`), not to the comfort at the return. For a Saturday return with weekend
  comfort 23 C, the ramp starts 9.25 h before the return and the house is 1.462 K short. Sized to the
  return instant's comfort, it starts 16.00 h before and is 0.396 K short. Null control on a Thursday:
  0.069 against -0.074 K. `away_recovery_target.py [--perturb] [--weekday]`, about 90 s per reading.

## Items (30)

| item | verdict | command; number that showed it |
|---|---|---|
| option away.after_save | non-finding | `nf/probe12.py`: menu → `menu_comfort_hot_water`, close → `create_entry`, default → menu. Each saves the edit and keeps the other pages' keys (`dhw_setpoint` 52.0 kept). `nf/probe24.py`: a changed save reloads once (menu and close). |
| option away.away_dhw_min_temperature | **D17-k1-C2** | The minimum itself takes effect. `nf/probe14.py` with the tank at 35 C: home charges 4 kW at once; away with min 20 or 10 holds (idle); away with min 40 charges. The expected draws still reach the plan while away (C2). |
| option away.away_presence_entity | non-finding | `nf/probe5.py`: person home → not away; `not_home`, a zone ("Work"), device_tracker `not_home`, calendar on, input_boolean on and binary_sensor on (no device class) → away. The source is published. `nf/probe15.py`: the toggle wins; with the toggle off a person `not_home` is still away. The presence and calendar listeners each request a refresh on change. `nf/probe6.py`: holds across a restart. |
| option away.away_temperature | **D17-k1-C1** | In auto mode the setback applies: `nf/probe5.py` target 12 → published 12, mean room 20.19 → 17.97. `nf/probe26.py`: away on a Saturday with weekend comfort 23 still holds 14.23 C. It fails in economy and with an open window (C1). |
| option away.holiday_calendar_entity (owed cell: weekend and holiday comfort) | non-finding | `nf/probe4.py` (UTC and `HASTUB_TZ=Pacific/Auckland`, identical): calendar off 20.481 → on 18.827 C (holiday 17/16). Saturday with weekend 23/22: 21.096 against 20.481. `nf/probe7.py`: a holiday replaces the weekend profile (21.128 = 21.128 with matched spans). `nf/probe6.py`: away wins over a holiday (18.643 against 20.596) and survives a restart. `nf/probe21.py`: the holiday hot-water windows replace the weekday ones (next window 1.0 → 5.0 h). `nf/probe8.py`: room lift yields `gate: holiday`. `nf/probe15.py`: a calendar change requests a refresh. |
| option comfort.after_save | non-finding | `nf/probe12.py`: menu → `menu_comfort_hot_water`, close → `create_entry`, saved 21.5. `nf/probe24.py`: reload 1. |
| option heat_curve.after_save | non-finding | `nf/probe12.py`: menu → `menu_heating_building`, close → `create_entry`. `nf/probe24.py`: reload 1. |
| option heat_curve.ecl110_command_topic | non-finding | `nf/probe9.py`: a legacy JSON payload goes to `ecl/cmd` with `"displace": 3`. `nf/probe23.py`: off publishes `off_restore` JSON. |
| option heat_curve.ecl110_displace_max | non-finding | `nf/probe11.py`: range -2/1 → plan min/max -1.6/0.8; range -30/30 → -29.6/23.0; default -19.6/15.3. |
| option heat_curve.ecl110_displace_min | non-finding | Same command and readings as `ecl110_displace_max`. |
| option heat_curve.ecl110_displace_set_topic | non-finding | `nf/probe9.py`: `ecl/set` receives payload '3'. With no topic, nothing is published. |
| option heat_curve.ecl110_mqtt_qos | non-finding | `nf/probe9.py`: both publishes carry qos 2. `nf/probe20.py`: the state subscription carries the configured qos (1). |
| option heat_curve.ecl110_mqtt_retain | non-finding | `nf/probe9.py`: retain True on both topics. `nf/probe23.py`: the off publish of 0 is retained. |
| option heat_curve.ecl110_pid_time_constant_hours | non-finding | `nf/probe11.py`: max per-step change in the planned displace is 39.6 / 6.6 / 1.6 K at 0.25 / 1.5 / 6 h. |
| option heat_curve.ecl110_state_topic | non-finding | `nf/probe20.py`: subscribed to `ecl/state` and not subscribed when empty. A payload `{"displace":4}` sets the current displace to 4.0. |
| option heat_curve.heat_curve_displace_entity | non-finding | `nf/probe9.py`: `number.set_value` 3. `nf/probe18.py`: off writes 0 (offset) or the 40 baseline (persistent). `nf/probe25.py`: after renaming the entity, unload writes the baseline 40 back to the old entity. |
| option heat_curve.heat_curve_offset_band_k | non-finding | `nf/probe9.py`: band 1 → written 1 (planned 3.3); default band → 3. |
| option heat_curve.heat_curve_persistent_band_k | non-finding | `nf/probe10.py`: band 1 → writes 41/39 around baseline 40; default → 43/37. |
| option heat_curve.heat_curve_persistent_min_dwell_minutes | non-finding | `nf/probe10.py`: dwell 60 → 4 writes an hour apart; dwell 180 → 2 writes, 06:00 and 09:00. |
| option heat_curve.heat_curve_persistent_writes_per_day | non-finding | `nf/probe10.py`: 1 → 0 writes; 3 → 2 writes (one kept back). After a restart 3 h later there are 0 more writes that day. |
| option heat_curve.heat_curve_target_kind | non-finding | `nf/probe18.py` / `nf/probe25.py`: offset writes the displace and 0 on off. Persistent writes the baseline + displace and the baseline on off. The persistent fields appear on reopen and take effect (probe10). |
| option rooms.after_save | non-finding | `nf/probe12.py`: menu → `menu_comfort_hot_water` (the page's own section), close → `create_entry`. |
| option rooms.room_lift_enabled | non-finding | `nf/probe8.py`: off 20.185 → on 20.520 C mean, lift 1.0 from `climate.bed`. It yields to a holiday (20.185) and to away. `nf/probe27.py`: 0 steps where the floor is above that hour's comfort. |
| option rooms.room_temperature_entities | non-finding | `nf/probe19.py`: two sensors give avg 21.0 / spread 2.0. Unavailable, implausible (85) and stale (30 h) rooms are dropped. 71.6 F reads as 22 C. A 33rd room is refused (`too_many_rooms`). |
| option tuning.after_save | non-finding | `nf/probe12.py`: menu → `menu_savings_energy`, close → `create_entry`. |
| options-step away | non-finding | `nf/probe13.py`: away 13 → coordinator 13.0, and after a restart 13.0. `nf/probe24.py`: reload on change. |
| options-step comfort | non-finding | `nf/probe13.py`: day 22 / min 18 → solve config (22.0, 18.0), and the same after a restart. |
| options-step heat_curve | non-finding | `nf/probe13.py`: displace max 7 → 7.0, and after a restart 7.0. |
| options-step rooms | non-finding | `nf/probe13.py`: room list → valid_count 1, and after a restart 1. |
| options-step tuning | non-finding | `nf/probe13.py` (and an earlier run): price_weight 2.5, comfort_weight 20/5, cycling 0.5, lambda 0.7 reach the solve config and survive a restart. |

Closed-loop recovery to a weekday return (`nf/probe17.py 16`): 20.54 C at a 22:00 return,
above the 20 C night comfort. It held, and it is the control for C3.

## Leads outside these cells (no harness)

- D6, `docs/heat-curve.md:51` and `:226-227`: "off your minimum" and "The MQTT topics are not
  written on off" contradict lines 219-221 and the behaviour. Off publishes displace 0 to each
  topic, retained (`nf/probe23.py`; `coordinator.py` `MODE_OFF` row, `heat_curve._mqtt_restorer`).
- D6/D5, `strings.json` `options.step.heat_curve.data_description.ecl110_mqtt_qos` reads "0 is
  fine for almost everyone", while the default is 1 (`const.py:1729`).
- D16, `heat_curve.write_displace` / `optimizer`: the plan's displace reaches ±20 K (the ecl110
  range), while the entity arm writes at most the offset band (±3 K by default). The plan's physics
  assumes the unclamped displace (`nf/probe9.py`: planned 3.3 → 10.4, written 3).
- D16/D6, `coordinator._build_data_dict`: `dhw_min_temperature` stays at 45 while away with an
  away minimum of 20 in force (`nf/probe14.py`).
- D17 (next round) / D2, `away._setback_fields`: an `away_temperature` above a comfort field
  (range 5–21, so away 21 against night 20) raises that comfort field while away. `solve_bands`
  ignores an `away_dhw_min_temperature` above `dhw_min_temp` (min). Not measured.
- D16, `heat_curve` persistent off restore: off writes the baseline even when the entity already
  reads it, which spends one write of the daily cap (`nf/probe18.py`: off writes [40] with the
  entity at 40).

## exposure

Read: `custom_components/heatpump_optimizer/strings.json` (options steps away, comfort,
heat_curve, rooms, tuning; selector after_save); `docs/configuration.md` (Away and holiday mode,
Comfort: weekend/holiday rows, rooms row); `docs/how-it-works.md` "Away and holiday mode";
`docs/heat-curve.md` (options, entity kinds, turning it off); README.md (grep for away, holiday and
weekend lines).

universe=30 examined=30
