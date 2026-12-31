# D16-s1, round 13

Baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. Scope: D16.M1 and D16.M2 over every cell of `python3 -I tools/audit/enumerate.py d16-writes --cells`.

## Result

7 findings, 29 non-findings. **All 1022 cells examined, none left unreached.** Part 1 (132 cells) and part 2 (the rest) are joined here.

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

### D16-s1-06 (medium, bug): A mixing-valve target or circulation-pump command the device loses is never sent again

When the valve's target or a circulation pump's state changes at the device after the write (a device restart brings its own value back), the optimizer sends nothing while its own target stands: the space circulation pump stays off through heating steps and the valve stays at its old target.

- Measured: **180.0** min of 180 off target, valve and space pump alike; the hot-water pump 180, of which 75 are its own demand windows
- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s1/lost_write.py`
- Mechanism: ValveTarget.command and circulation.command skip a write equal to their own record of the last one, and nothing compares that record with the entity's reading. The heat curve, the supply switch and the water set-point do recover in the same run.
- Perturbation: lost_write.py --fix: the record is dropped where the entity reads another value (in memory): valve 0, space pump 0
- Null control: 0.0 (nothing lost at the device: valve 0, space pump 0)
- Property: A record that suppresses a repeated write is released, with no person, once the entity reads another value than the one recorded.
- Seams: `grep -n 'commanded_c is not None\|record.get(entity_id) == on\|self.commanded is not None' custom_components/heatpump_optimizer/*.py`
- Fix scope: Compare the record with the entity's reading before the skip, with the heat curve's bounded resend as the pattern. Whether a change by hand should instead be left alone is a design choice: today it is neither adopted nor corrected. The frequency record has the same skip but a watchdog that reports the difference; it was not measured.

### D16-s1-07 (low, bug): A supply write to an unavailable switch is sent and recorded as landed

While the heat pump's power switch is unavailable, each cycle still calls turn_on, which Home Assistant drops for an unavailable entity, and notes the write in the duty ledger, whose contract is a write that landed.

- Measured: **4.0** writes noted as landed over 4 cycles with the switch unavailable (4 calls sent)
- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s1/supply_gone.py`
- Mechanism: switch_supply has no delivers_to check, unlike the arbiter's slots, the valve, the frequency and the circulation pumps, and notes the write after any call that did not raise.
- Perturbation: supply_gone.py --skip: switch_supply returns where delivers_to refuses the state (in memory): 0 calls, 0 noted
- Null control: 0.0 (with the --skip arm; the switch comes on in the first cycle after its return in both arms, so the effect is the record, not the heat)
- Property: No writer records a write as made while its entity is unavailable.
- Seams: `grep -n 'delivers_to(' custom_components/heatpump_optimizer/*.py`
- Fix scope: Check delivers_to in switch_supply before the call.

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
| every write and hold site in all 14 states: the refused, unread, capped or dropped write is held, and writes again on its own once the cause is gone, ending equal to a clean run | 0 of 2310 checks failed | `cells.py` |
| control changed to observe or off by a reload, 3 set-point units: mode and both set-points return to their baseline once and are not written again | 0 failures in 6 runs (case_duty) | `cells.py` |
| a disinfection cycle is credited at 59.0 for a target of 60.0, not at 58.9; the 1 degC margin is the documented one | 59.0 degC first credited | `cells.py` |
| plan gone stale: frequency, curve (offset and persistent), MQTT displace, valve and space pump are each handed back once, also after a refused hand-back | 0 failures (state baseline) | `cells.py` |
| set-points on climate and water_heater entities, degC and Fahrenheit, steps 0.5, 1 and 5; 6 of 12 fail with the unit conversion removed | 0 of 12 | `units_more.py` |
| a refused compressor frequency, curve, valve, MQTT or pump write is retried within the documented interval | 0 failures over 14 states | `cells.py` |
| harness limit: the tank and room readings are held constant within a case, so no thermal feedback is measured here | stated, not measured | `cells.py` |

## The sites, classed (M1)

| class | sites |
|---|---|
| Writers (10 sites) | pump_arbiter.py:1497, 1899; inputs.py:856; pump_mode.py:384; coordinator.py:2488, 7755; heat_curve.py:287, 310; circulation.py:93. assistant_flow.py:141 is an AI task request, not a pump write |
| Holds on a branch that withholds a write (6) | pump_arbiter.py:547; coordinator.py:5235; heat_curve.py:451, 469, 603, 646 |
| Holds that decide a reading, a solve or the restore's bookkeeping (5) | inputs.py:1272; coordinator.py:4743, 4759, 4801; off_restore.py:563 |
| Gates no write (52): a log latch only, set or cleared after the decision | the other hold sites, in coordinator.py, disinfection.py, heat_curve.py, log_latch.py, off_restore.py, price_model.py, pump_arbiter.py, pump_mode.py, pv_forecast.py and store.py |

## Coverage

| step | universe | examined | not reached |
|---|---|---|---|
| D16.M1 | 1022 | 1022 | 0 |
| D16.M2 | 1022 | 1022 | 0 |

cells.py drove all 1022 cells on the real coordinator: 996 hit at the site in the state, 26 where the state owes no write and the same case hit the site in partial; 0 of 2310 checks failed (out/cells.txt, one verdict per cell in out/cells_verdict.tsv). A latch that never clears turns 84 checks red (--perturb stuck). 

- M1: Each hold was broken, held, healed and seen to write again; the release that is missing is finding 06. product_reads.py cannot witness writers outside pump_arbiter.apply, nor the states boost-partial, disinfection and upgrade (findings 04 and 05); own run of its operation read: RESULT read=operation universe=1022 examined=132 moved=16 reached=116. Known open D16-s1-04 (stale on an idle step) was not driven.
- M2: Delivered values were graded against the plan arrays by rig.grade and per actuator. units_more.py covers climate and water_heater set-points in degC and Fahrenheit. Known open D16-s1-02 and -03 were met in part 1. In observe and off the supply switch, frequency, curve and valve still follow the plan: they have their own settings, so the row was applied to the mode and the two set-points.
- C1, C2: examined.

## Leads

- D16-s2, `pump_arbiter.py` `_pump_off`: Entering a heating step from idle, the pass that switches the supply on writes the mode only; the tank and water set-points follow on the next pass (seen while driving cells.py, not measured). Whether the step tick makes that pass soon enough is a timing question.

## Unfinished

Nothing.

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
- `dev/audit/rounds/round13/D16/s1/cells.py`
- `dev/audit/rounds/round13/D16/s1/lost_write.py`
- `dev/audit/rounds/round13/D16/s1/supply_gone.py`
- `dev/audit/rounds/round13/D16/s1/units_more.py`
- `dev/audit/rounds/round13/D16/s1/build_part2.py`
