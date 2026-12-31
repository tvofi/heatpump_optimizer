# D16-s1, round 13

Baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. Scope: D16.M1 and D16.M2 over every cell of `python3 -I tools/audit/enumerate.py d16-writes --cells`.

## Result

5 findings, 22 non-findings. **132 of 1022 cells count as examined; 890 do not**, and both steps are reported unfinished.

## Method

The real coordinator runs over `tests/harness.py`'s fake Home Assistant with a hand-built plan (`rig.py`). The oracle indexes the plan's arrays and reads the entities after the pass; it calls none of the arbiter's step selectors. The matrix is 3 set-point units x 3 mode selects x a supply switch or none.

Finding ids restart at 01 this round. The known open list uses the same ids for other findings; the text says which is meant.

## Findings

### D16-s1-01 (medium, bug): An idle step with no supply switch configured asks the pump to charge the tank

On a plan-idle step, where no supply switch is configured and the mode left on the pump serves hot water, the arbiter writes the full configured tank set-point, so the pump's own thermostat charges a tank below it in an hour the plan booked 0 kW.

- Measured: **90.0** min of 90 plan-idle min (Heat + DHW select); 60 on the five-mode select
- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s1/idle_tank.py`
- Mechanism: _idle_row gates the tank only where supply_on(inp) is truthy (or a mode is written, or a block stands). With no switch configured supply_on is None, so the gate is skipped, although nothing then stops the pump: on a select with no heating-only mode the heating step before it had gated the tank, and the idle step opens it.
- Perturbation: _idle_row gates the tank also where supply_on is None and the mode read serves hot water (in memory, in the harness): 0.0
- Null control: 0.0 (a configured switch that reads on: 0 min; a tank at its set-point: 0 min)
- Property: On a step the plan books at 0 kW in both schedules, no set-point the arbiter holds asks either circuit to start, whatever actuators the install has.
- Seams: `grep -n 'supply_on(' custom_components/heatpump_optimizer/*.py`
- Fix scope: _idle_row: treat an unconfigured supply switch as a pump that runs through the step. The module docstring's idle row and docs/configuration.md say the tank set-point is left as configured, so the row moves with it.

### D16-s1-02 (medium, bug): A select with no combined mode is never handed back: the pump stays in hot water only

Where the mode select offers Heating and hot water only but no Heating + DHW option, the baseline writes no mode, so after a hot-water step the house stays refused once the plan ends, goes stale or the cold-weather hot-water lease lapses.

- Measured: **180.0** min of 180 after the plan went stale; also 180 of 180 past its end, 85 of 85 past the cold lease
- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s1/single_duty.py`
- Mechanism: _mode_for(None) looks for the combined option only and returns None without it, so the last single duty stands; the same fallback serves a held disinfection cycle, which then never leaves Heating.
- Perturbation: _mode_for falls back to Heating for the baseline where the combined option is not offered (in memory): 0.0
- Null control: 0.0 (the same run with Heating + DHW offered: 0 min in all three cases)
- Property: Every path that hands the pump back leaves the house able to heat on every set of options a select can offer, or says the install cannot be controlled.
- Seams: `grep -n 'MODE_HEAT_DHW' custom_components/heatpump_optimizer/*.py`
- Fix scope: _mode_for's fallback for the baseline and for a held cycle; or refuse Control on such a select with a repair. How common such a select is was not measured.

### D16-s1-03 (medium, bug): A space boost on a water set-point whose maximum is above 70 C leaves the plan's partial target

With a space boost live over a partial step, a water set-point entity whose own maximum is above 70 C is held at the plan's partial target (45 C) instead of the top of its band, 10 K under a full-power step; at a maximum of 70 C the same boost writes 70 C.

- Measured: **45.0** degC written under a boost at an entity maximum of 75
- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s1/boost_top.py`
- Mechanism: _boost_ceiling_c answers None above FLOW_HEAT_C_MAX, and _map_inputs reads that as no boost: level and ceiling both fall back to the plan step's. It resembles the known open D16-s1-03 (indoor unit); the seam and mechanism here are the water unit's ceiling rule.
- Perturbation: pump_arbiter.FLOW_HEAT_C_MAX = 90 (in memory): 75.0
- Null control: 70.0 (entity maximum 70: the boost writes the top)
- Property: A live space boost writes a target no lower than a full-power plan step's, for every range a water set-point entity can state.
- Seams: `grep -n '_boost_ceiling_c\|FLOW_HEAT_C_MAX' custom_components/heatpump_optimizer/*.py`
- Fix scope: _boost_ceiling_c / _map_inputs: above the offered maximum, map the boost to the band top under the heating ceiling. The function's docstring states the present fallback as intended.

### D16-s1-04 (low, hygiene): 282 of the 1022 d16-writes cells can be witnessed by no run of product_reads.py

product_reads.token_holds answers True for no pass state the launcher records in boost-partial, disinfection and upgrade, nor for a hold in unavailable, so those cells cannot count however they are driven; and writes the step tail makes under a live plan are filed as outside every pass.

- Measured: **282.0** cells of 1022
- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s1/ledger_ceiling.py`
- Mechanism: plan_state records the duty mode, the plan index and the coordinator's ordinal, not a boost, a held cycle or the store's origin; the pass is pump_arbiter.apply alone, while supply, frequency and curve writes run in the cycle's tail.
- Perturbation: token_holds answers True where it now answers None (in memory): 0.0
- Property: Every cell the enumerator prints is one a correct run can be graded on, or the enumerator does not print it.
- Seams: `python3 -I tools/audit/enumerate.py d16-writes --cells`
- Fix scope: Record the boost, the cycle hold and the store's origin per pass, and open a pass around the step tail; or cut the states from --cells.

### D16-s1-05 (low, bug): product_reads.py records no hold of inputs.py or log_latch.py: harness imports both before the hook

launch() imports tests/harness.py before it installs its import hook; that import loads heatpump_optimizer.inputs and log_latch, so their log_held is never patched and 42 hold cells read as never reached while the site runs.

- Measured: **0.0** holds recorded at inputs.py's site, of 2630 made
- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s1/recorder_order.py`
- Mechanism: _Hook patches a module as it finishes executing; a module already in sys.modules is not executed again.
- Perturbation: launch() also patches modules already loaded when the hook goes in (a temp copy of tools/audit): 2630.0
- Null control: 1602.0 (store.py, not loaded before the hook, is recorded)
- Property: Every module in HOLD_MODULES is recorded, whatever the launcher imports first.
- Seams: `grep -n 'HOLD_MODULES\|import harness\|meta_path' tools/audit/product_reads.py`
- Fix scope: Patch what sys.modules already holds after inserting the hook, or insert it before importing harness.

## Non-findings

| held | value | command |
|---|---|---|
| state partial: the delivered command satisfies the brief's row on 3 set-point units x 3 selects x switch or none | 0 violations over 18 cells | `value_matrix.py` |
| state full: the delivered command satisfies the brief's row on 3 set-point units x 3 selects x switch or none | 0 violations over 18 cells | `value_matrix.py` |
| state min-cold-tank: the delivered command satisfies the brief's row on 3 set-point units x 3 selects x switch or none | 0 violations over 18 cells | `value_matrix.py` |
| state dhw-only: the delivered command satisfies the brief's row on 3 set-point units x 3 selects x switch or none | 0 violations over 18 cells | `value_matrix.py` |
| state both: the delivered command satisfies the brief's row on 3 set-point units x 3 selects x switch or none | 0 violations over 36 cells | `value_matrix.py` |
| a space boost over partial and over idle writes the water band top at an entity maximum of 60 C | 0 violations over 18 cells | `value_matrix.py` |
| a water set-point does not fall as booked kW rises | 0 | `value_matrix.py` |
| state restart: no violation | 0 of 12 runs | `lifecycle.py dev/audit/rounds/round13/D16/s1/store_v12.0.0.json` |
| state unavailable recorded: no violation | 0 of 18 runs | `lifecycle.py dev/audit/rounds/round13/D16/s1/store_v12.0.0.json` |
| state unavailable back: no violation | 0 of 18 runs | `lifecycle.py dev/audit/rounds/round13/D16/s1/store_v12.0.0.json` |
| state observe: no violation | 0 of 6 runs | `lifecycle.py dev/audit/rounds/round13/D16/s1/store_v12.0.0.json` |
| state off: no violation | 0 of 6 runs | `lifecycle.py dev/audit/rounds/round13/D16/s1/store_v12.0.0.json` |
| state optimizer off: no violation | 0 of 6 runs | `lifecycle.py dev/audit/rounds/round13/D16/s1/store_v12.0.0.json` |
| state upgrade: no violation | 0 of 6 runs | `lifecycle.py dev/audit/rounds/round13/D16/s1/store_v12.0.0.json` |
| supply, compressor frequency, curve offset, MQTT displace and valve target equal the step's plan or action in six plan states | 0 of 30 | `writers.py` |
| number set-points in degC and Fahrenheit and climate ones in degC, steps 0.1 to 5: every send is on the entity's step and range and within half a step of the plan | 0 of 108 | `units_grid.py` |
| a cooling mode is returned to heating only on an install declared to have no cooling circuit | 0 of 6 | `units_grid.py` |
| persistent curve target is baseline plus the displace inside its band; the disinfection switch is released only where this integration turned it on; the space pump runs in heating steps | 0 of 21 | `slow_writers.py` |
| known open D16-s1-02 still reproduces (tank 20 C, entity minimum 30) | 10.0 K over the tank | `boost_top.py` |
| known open D16-s1-03: with the boost overlay cut into the action an indoor set-point is written max_temp, without it the plan's; the entity's own top is 30 | 23.0 / 21.5 degC | `boost_top.py` |
| owed perturbations: P1 (selection one step late) and P2 (house-only step may heat the tank) turn the matrix red; the docstring alone moves nothing | violations in partial: 18 / 12 / 0 | `value_matrix.py --p1 | --p2 | --doc` |
| harness gap, not a defect: at 0 C outdoors with the switch off a frost hold switches the pump on in an idle step; writers.py uses 8 C | 0 violations at 8 C | `writers.py` |

## The sites, classed (M1)

| class | sites |
|---|---|
| Writers (10 sites) | pump_arbiter.py:1497, 1899; inputs.py:856; pump_mode.py:384; coordinator.py:2488, 7755; heat_curve.py:287, 310; circulation.py:93. assistant_flow.py:141 is an AI task request, not a pump write |
| Holds on a branch that withholds a write (6) | pump_arbiter.py:547; coordinator.py:5235; heat_curve.py:451, 469, 603, 646 |
| Holds that decide a reading, a solve or the restore's bookkeeping (5) | inputs.py:1272; coordinator.py:4743, 4759, 4801; off_restore.py:563 |
| Gates no write (52): a log latch only, set or cleared after the decision | the other hold sites, in coordinator.py, disinfection.py, heat_curve.py, log_latch.py, off_restore.py, price_model.py, pump_arbiter.py, pump_mode.py, pv_forecast.py and store.py |

## Coverage

product_reads.py operation printed examined=132 moved=16 reached=116 (operation_read.txt). Only those cells are counted, by the round's ruling. The rest: 282 no run can witness (D16-s1-04), 42 the recorder is blind to (D16-s1-05), and sites that run outside pump_arbiter.apply; the first two overlap. survey.py asked 14 suite scripts for more witnesses and got one cell: tests/features.py and tests/features_plan.py passed the read's own 900 s limit and tests/setup_outcomes.py recorded no check, so those three are unsurveyed. 

Not reached, by site:

- hold coordinator.py:1506 _await_off_loop | all 14 states
- hold coordinator.py:1513 _await_off_loop | all 14 states
- hold coordinator.py:1648 _await_optimize | all 14 states
- hold coordinator.py:1669 _await_optimize | all 14 states
- hold coordinator.py:4155 HeatPumpOptimizerCoordinator._solve_landed | all 14 states
- hold coordinator.py:4678 HeatPumpOptimizerCoordinator._solar_location | all 14 states
- hold coordinator.py:4694 HeatPumpOptimizerCoordinator._fetch_solar_forecast | all 14 states
- hold coordinator.py:4743 HeatPumpOptimizerCoordinator._price_series | all 14 states
- hold coordinator.py:4759 HeatPumpOptimizerCoordinator._price_series | all 14 states
- hold coordinator.py:4801 HeatPumpOptimizerCoordinator._weather_series | all 14 states
- hold coordinator.py:5235 HeatPumpOptimizerCoordinator._command_valve_target | all 14 states
- hold coordinator.py:5247 HeatPumpOptimizerCoordinator._command_valve_target | all 14 states
- hold coordinator.py:548 _note_solve_failure | all 14 states
- hold coordinator.py:7760 HeatPumpOptimizerCoordinator._command_frequency | all 14 states
- hold coordinator.py:7762 HeatPumpOptimizerCoordinator._command_frequency | all 14 states
- hold disinfection.py:232 DisinfectionSwitch.release | all 14 states
- hold disinfection.py:242 DisinfectionSwitch.release | all 14 states
- hold disinfection.py:303 DisinfectionSwitch._write | all 14 states
- hold disinfection.py:308 DisinfectionSwitch._write | all 14 states
- hold disinfection.py:315 DisinfectionSwitch._write | all 14 states
- hold heat_curve.py:300 publish_ecl110_topics | all 14 states
- hold heat_curve.py:303 publish_ecl110_topics | all 14 states
- hold heat_curve.py:323 publish_ecl110_topics | all 14 states
- hold heat_curve.py:326 publish_ecl110_topics | all 14 states
- hold heat_curve.py:451 write_displace | all 14 states
- hold heat_curve.py:453 write_displace | all 14 states
- hold heat_curve.py:454 write_displace | all 14 states
- hold heat_curve.py:461 write_displace | all 14 states
- hold heat_curve.py:469 write_displace | all 14 states
- hold heat_curve.py:496 _send | all 14 states
- hold heat_curve.py:498 _send | all 14 states
- hold heat_curve.py:603 write_persistent | all 14 states
- hold heat_curve.py:630 write_persistent | all 14 states
- hold heat_curve.py:646 _write_persistent_target | all 14 states
- hold heat_curve.py:653 _write_persistent_target | all 14 states
- hold inputs.py:1272 InputReader._age_gate | all 14 states
- hold log_latch.py:124 async_call_held | all 14 states
- hold log_latch.py:126 async_call_held | all 14 states
- hold off_restore.py:330 _armed_of | boost-partial, disinfection, observe, off, unavailable, upgrade
- hold off_restore.py:516 _captured | boost-partial, disinfection, observe, off, unavailable, upgrade
- hold off_restore.py:563 _land | boost-partial, disinfection, observe, off, unavailable, upgrade
- hold off_restore.py:704 _restore_key | all 14 states
- hold off_restore.py:707 _restore_key | all 14 states
- hold off_restore.py:796 _run_before_stop | all 14 states
- hold off_restore.py:801 _run_before_stop | all 14 states
- hold price_model.py:1086 pull_prices | all 14 states
- hold price_model.py:805 _keep_plausible_rows | all 14 states
- hold pump_arbiter.py:1501 _write | boost-partial, disinfection, observe, off, unavailable, upgrade
- hold pump_arbiter.py:1503 _write | boost-partial, disinfection, observe, off, unavailable, upgrade
- hold pump_arbiter.py:1913 switch_supply | all 14 states
- hold pump_arbiter.py:1917 switch_supply | all 14 states
- hold pump_arbiter.py:521 _space_limit_c | boost-partial, disinfection, observe, off, unavailable, upgrade
- hold pump_arbiter.py:537 _space_target | boost-partial, disinfection, observe, off, unavailable, upgrade
- hold pump_arbiter.py:547 _space_target | boost-partial, disinfection, observe, off, unavailable, upgrade
- hold pump_mode.py:387 write_mode | all 14 states
- hold pump_mode.py:389 write_mode | all 14 states
- hold pv_forecast.py:254 read_forecast | all 14 states
- hold store.py:301 save_held | boost-partial, disinfection, observe, off, unavailable, upgrade
- hold store.py:303 save_held | boost-partial, disinfection, off, unavailable, upgrade
- hold store.py:401 QuarantiningStore.async_load | boost-partial, disinfection, off, unavailable, upgrade
- hold store.py:416 QuarantiningStore.async_load | boost-partial, disinfection, off, unavailable, upgrade
- hold store.py:475 QuarantiningStore._surface_version | boost-partial, disinfection, off, unavailable, upgrade
- hold store.py:509 QuarantiningStore.async_save | boost-partial, disinfection, observe, off, unavailable, upgrade
- write assistant_flow.py:141 async_answer_from_ai_task domain=? | all 14 states
- write circulation.py:93 _send domain=homeassistant | all 14 states
- write coordinator.py:2488 _disinfection_switch domain=? | all 14 states
- write coordinator.py:7755 HeatPumpOptimizerCoordinator._command_frequency domain=number | all 14 states
- write heat_curve.py:287 publish_ecl110_topics domain=mqtt | all 14 states
- write heat_curve.py:310 publish_ecl110_topics domain=mqtt | all 14 states
- write inputs.py:856 write_setpoint domain=? | boost-partial, disinfection, observe, off, unavailable, upgrade
- write pump_arbiter.py:1497 _write domain=? | boost-partial, disinfection, observe, off, unavailable, upgrade
- write pump_arbiter.py:1899 _send_supply domain=? | all 14 states
- write pump_mode.py:384 write_mode domain=? | all 14 states

## Unfinished

- D16.M1: 890 of 1022 cells have no witness product_reads.py accepts; listed by site in not_reached
- D16.M2: 890 of 1022 cells have no witness product_reads.py accepts; listed by site in not_reached
- D16.M2: Not driven for value: whether a disinfection cycle is recorded complete only at its target, the hot-water circulation pump, climate set-points in Fahrenheit and water_heater ones

## Exposure

One helper counted the rows of dev/audit/rounds/round11/product-reads/operation.tsv (the seed ledger; none matched a printed cell, none was used). Known open findings were given in the task. No other earlier round, register or GitHub text was read.

## Harnesses

- `dev/audit/rounds/round13/D16/s1/idle_tank.py`
- `dev/audit/rounds/round13/D16/s1/single_duty.py`
- `dev/audit/rounds/round13/D16/s1/boost_top.py`
- `dev/audit/rounds/round13/D16/s1/ledger_ceiling.py`
- `dev/audit/rounds/round13/D16/s1/recorder_order.py`
- `dev/audit/rounds/round13/D16/s1/value_matrix.py`
- `dev/audit/rounds/round13/D16/s1/lifecycle.py`
- `dev/audit/rounds/round13/D16/s1/writers.py`
- `dev/audit/rounds/round13/D16/s1/units_grid.py`
- `dev/audit/rounds/round13/D16/s1/slow_writers.py`
- `dev/audit/rounds/round13/D16/s1/ledger.py`
- `dev/audit/rounds/round13/D16/s1/make_ledger.py`
- `dev/audit/rounds/round13/D16/s1/survey.py`
- `dev/audit/rounds/round13/D16/s1/rig.py`
- `dev/audit/rounds/round13/D16/s1/build_report.py`
