# D17-s2, round 13: setup fields and steps

Baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. 160 of 160 enumerator lines examined (138 config-field, 22 config-step). One finding, 7 non-findings.

## Method

The oracle for each item is its own help text (`ORACLE.tsv`). `rig.py` walks the real wizard through the schemas each page shows, posts what the frontend posts for an untouched field, builds the coordinator on a running loop so its stores load, and solves full cycles at a frozen clock. Each field is set two ways and the documented observable compared, then again on a new coordinator over the same entry and stores.

## Finding

### D17-s2-01 (high): A radiator loop's return reading is stored as upper-floor slab heat, or dropped, not as that loop's heat

With the lower floor on radiators, the loop return sensor placed where its help says (in the radiator loop) is written to the upper floor's slab on a two-zone house, taking planned heating from 16.54 to 0.00 kWh at 38 C, and has no effect at all on a one-zone house.

emitters.read_fields names the house's only slab whichever floor it is on, so on radiators below and floor heating above ThermalModel.update_slab_from_return_temp merges the radiator water into upper_slab_temperature (3.15 kWh/K). slab_seed.above_room_limit lifts the 12 K guard because the lower emitter is radiators, so the hot water is accepted. On a one-zone radiator house slabs() is empty, read_fields is (), and the accepted reading is written nowhere.

| Loop reading | Two zones, radiators below, floor heating above | One zone, radiators |
|---|---|---|
| no sensor | 16.54 kWh | 18.06 kWh |
| 21 °C | 16.43 | 18.06 |
| 25 °C | 12.68 | 18.06 |
| 30 °C | 7.91 | 18.06 |
| 34 °C | 0.00 | 18.06 |
| 38 °C | 0.00 | 18.06 |

These are plans from one instant; how a real loop cools once the pump stops was not simulated. With `--fix` the 38 °C arm plans 16.43 kWh. The mirrored house plans 21.28 kWh with and without the sensor.

## Non-findings

- 52 numeric, choice and switch fields of temperature, building_describe, building_extras, thermal, zones, dhw and weather_sensitivity move the plan or payload in the documented direction, live and after a restart: cells_failing=0 of 52. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s2/cells.py`
- Each of the 14 sensor and entity fields has its documented observable on the fresh page and on Reconfigure, restart included: checks_failing=0 of 28. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s2/sensor_cells.py`
- Prices, scenario savings, quick setup, device pre-fill, assistant, AI task, zone editor, reauth, name and weather fields and the 22 steps do what their text says: checks_failing=0 of 34 checks (68 rows). `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s2/flow_cells.py`
- Weekend selectors, windows across midnight, day hours 0 to 24, degF sensors, sensor dropout, a 10-minute fault, zone removal, cleared sensors and a JSON round-trip restart follow the text: checks_failing=1 of 18; the one is D17-s2-01. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s2/state_cells.py`
- The disinfection temperature and interval reach the plan once the start-up store load has run. Harness gap: tests/harness.py FakeHass.async_create_task closes every coroutine unrun, so under it the clock never starts and no cycle is planned: 56.0 and 67.98 C planned peaks for 56 and 68 C; interval 2 days 60.0, 9 days 55.0. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s2/cells.py dhw.dhw_legionella_temperature dhw.dhw_legionella_interval_days`
- The on/off switch follows the plan above the frost hold's threshold and is handed back on at unload; at -3 C the documented frost hold (on by default, +2 C) keeps it on: plan and switch agree on 17 of 17 cycles at +6 C; off before unload, on after. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s2/sensor_cells.py heat_pump_switch_entity`
- Known open D17-s2-02 did not reproduce in this rig: with a 48-hour forecast at -3 C the outdoor sensor sets the plan's first hours and fades to the forecast: sensor -8 C: 27.94 kWh, horizon outdoor starts at -8.0; sensor +6 C: 18.59 kWh, starts at 6.0. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s2/sensor_cells.py outdoor_temp_entity`

## Perturbations

- `cells.py --stub` (parameters read as defaults): 3 of 52 rows still hold. They are `thermal.optimization_interval` and `thermal.comfort_weight`, which are also read outside the two stubbed loaders, and `building_describe.upper_floor_emitter`, whose oracle is equality.
- `sensor_cells.py --drop`: 28 of 28 fail. `flow_cells.py --noderive quick_setup`: every quick-setup row fails. `state_cells.py --weekday weekend`: the weekend row fails.

## Not done

C1, C2 (system_identification_enabled), C3 (backup heater, capacity limited, booster entities) and C4 (148 section-nested option fields), and the comfort step's weekend and holiday sections: an options-page item: the option axis is seat D17-s1's cell, whose answer decides it.

`thread_factor` here is the parent's: the work runs in a process pool, and no number in this report is a timing.

Saved outputs are in `out/`; the token rows there leave out the made-up test tokens the harness prints.

## Leads

- D17-s3, `slab_reading_flags`: A floor return reading refused by the 12 K rule (38 C over a 21 C room) still publishes reading_ok.slab_temperature True and lists slab in battery.measured_components, while the slab shown is the model's estimate.
- unknown, `config.step.thermal / building_extras heat_pump_cop_nominal, heat_pump_min_power`: D5: the help says what the number is, not what it changes, so the item has no documented effect.
- unknown, `FakeHass.async_create_task`: Closes start-up store loads unrun, so any coordinator test on it that needs loaded stores (the disinfection clock, learners after a restart) passes or fails on an unloaded coordinator.
- D17-s1, `options.step.comfort.sections weekend and holiday`: C1 to C4 and the owed weekend and holiday cell are option items and were left to this seat.

## Exposure

README.md, docs/configuration.md and strings.json, as the brief requires; no earlier round's findings.

## Harnesses

- `dev/audit/rounds/round13/D17/s2/cells.py`
- `dev/audit/rounds/round13/D17/s2/sensor_cells.py`
- `dev/audit/rounds/round13/D17/s2/flow_cells.py`
- `dev/audit/rounds/round13/D17/s2/state_cells.py`
- `dev/audit/rounds/round13/D17/s2/loop_return.py`
- `dev/audit/rounds/round13/D17/s2/rig.py`
