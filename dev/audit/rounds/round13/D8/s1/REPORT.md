# D8-s1, round 13: sensor verification (D8.M1, D8.M2)

Baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. 4 findings, 15 non-findings. Every number is a count, so it does not depend on load.

## Method

`matrix.py` builds the real coordinator for each of the 6 `coordinator_scenarios()` topologies crossed with 28 feature toggles. It runs the light first refresh and two solving cycles 30 minutes apart with changed inputs, then builds every entity of every platform through `async_setup_entry`. `reach.py` drives states the matrix does not reach, `states.py` publishes every declared state, and `lang_cells.py` checks every `d8-cells` line. Each finding has its own harness with a control and a `--perturb` run.

Run `matrix.py` before `lang_cells.py`, which reads its cached cells. All commands run from the tree root.

## Findings

### D8-s1-01 (high, N-no-expiry): Plan, savings and cost sensors keep publishing an expired plan in Off, Boost and Comfort

After the optimizer mode changes to off, boost or comfort, or after every solve starts failing, eight available plan sensors still publish the last plan 25 to 120 h later: slots that have all ended, a next_slot_start in the past, and savings and costs of a finished horizon.

Mechanism: Nothing solves in the modes outside SOLVING_MODES and a failed solve keeps the last plan, so the payload carries the old plan. The coordinator publishes plan_stale=True in all of these cycles, and the actuator side refuses a stale plan, but no plan sensor reads the flag. Predicted indoor temperature on the same device does go unavailable in these modes.

- Number: 576 publications; `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s1/stale_plan.py`
- Perturbation: stale_plan.py --perturb: the payload the sensors read holds no plan once the coordinator's own plan_stale is True: 0
- Control: 0 (expired_auto: the same hours with the optimizer solving)
- Leave one out, per topology: {'cells': 6, 'min': 96, 'max': 96, 'drop_most_favourable': 480}
- Property: No available entity states a plan, or a figure of a plan, after that plan's horizon has ended or while plan_stale is True, whatever stopped the solving.
- Seams: `grep -nE '_payload_path = \("(predicted|baseline|savings|dhw_heating)_|_plan_key|"insight"|horizon_of' custom_components/heatpump_optimizer/sensor.py`
- Fix scope: One rule in sensor.py, on the payload's plan_stale, that every plan-derived sensor uses for availability or its no-plan state; no change to the solver.

### D8-s1-02 (medium, P2): Comfort, Boost and a timed boost publish space heating while the pump mode blocks it

With the pump's operating mode entity reading hot-water-only or cooling, comfort mode, boost mode and a timed space boost publish Heat Pump Action comfort/boost, Recommended Power 3.5 or 5.0 kW and climate hvac_action heating, while the same payload says space_blocked is True.

Mechanism: The solve path honours heat_pump_signals.space_blocked; _fixed_mode_action and boost.overlay build the action without reading it. The Space Heating Plan sensor of the same cycle says 'no heating planned'.

- Number: 216 publications; `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s1/blocked_mode.py`
- Perturbation: blocked_mode.py --perturb: the action's space channel is zeroed while space_blocked, as the solve path does: 0
- Control: 0 (control_auto and control_heatdhw: auto mode, and the same arms with the pump in HEATDHW)
- Leave one out, per topology: {'cells': 6, 'min': 36, 'max': 36, 'drop_most_favourable': 180}
- Property: No entity attributes space-heating state or power to the pump in a cycle whose payload says the pump's mode cannot serve space heating, whichever path wrote the action.
- Seams: `grep -nE 'def _fixed_mode_action|adopt_plan\(|def overlay' custom_components/heatpump_optimizer/coordinator.py custom_components/heatpump_optimizer/boost.py`
- Fix scope: Apply the pump mode's block to the action where fixed modes and the boost overlay write it, beside the existing block overlay. Whether a pump whose mode the arbiter may switch is exempt is for the designer; this harness uses a mode the optimizer only reads.

### D8-s1-03 (medium, N-dead-input): Wood Burn Advisor says "none" for a cold tank unless the two-tank layout is modelled

On a wood install not modelled as two tanks, Wood Burn Advisor is available and publishes 'none' while both configured wood tank probes read 24 degC and the evening is dearer than wood; the same readings under the two-tank layout give 'light Thu 18:45'.

Mechanism: The coordinator reads the wood tank probes only while two_tank_modelled; otherwise wood_tank_temperature stays None and _attach_night_advice returns without advice. wood_fuel_ready, which the sensor's availability follows, asks only that a probe is configured, so the sensor presents 'not measured' as 'no advice'.

- Number: 16 cells; `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s1/wood_advisor.py`
- Perturbation: wood_advisor.py --perturb: the advisor gets the probes' reading where the model holds none: 0
- Control: 0 (control_two_tank (the layout that reads the probe) and control_half_full_advice (55 degC, where 'none' is right))
- Leave one out, per topology: {'cells': 6, 'min': 1, 'max': 3, 'drop_most_favourable': 13}
- Property: An advisor that is available on a configured probe uses that probe's reading, or says that it has none; it never publishes 'none' for an input it did not read.
- Seams: `grep -nE 'two_tank_modelled|wood_tank_temperature|def wood_fuel_ready|night_advice' custom_components/heatpump_optimizer/coordinator.py custom_components/heatpump_optimizer/wood_fuel.py custom_components/heatpump_optimizer/sensor.py`
- Fix scope: Give the advisor the probe reading independently of the thermal model's topology, or make its availability follow whether a reading exists. The model's own state stays gated.

### D8-s1-04 (low, P2): Observed COP's modelled_cop is computed at an outdoor temperature nobody measured

With no outdoor thermometer and no forecast, Observed COP publishes a modelled_cop of 3.32 (the 5.0 degC default) or 2.45 (the last forecast, now gone), while Estimated COP and Outdoor Temperature publish unknown in the same cycle.

Mechanism: ObservedCOPSensor._modelled_cop reads data['outdoor_temperature'], which keeps a default or an old stand-in; CurrentCOPSensor asks effective_outdoor, which answers None.

- Number: 24 cycles (invented_cop_nothing + invented_cop_never); `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s1/cop_outdoor.py`
- Perturbation: cop_outdoor.py --perturb: _modelled_cop asks effective_outdoor: 0
- Control: 0 (invented_cop_thermometer and invented_cop_forecast)
- Leave one out, per topology: {'cells': 6, 'min': 4, 'max': 4, 'drop_most_favourable': 20}
- Property: Every published figure of the COP curve at the current outdoor temperature uses effective_outdoor, and is absent when that has no answer.
- Seams: `grep -rnE "compute_cop\(|get\(.outdoor_temperature." custom_components/heatpump_optimizer/sensor.py custom_components/heatpump_optimizer/climate.py custom_components/heatpump_optimizer/binary_sensor.py`
- Fix scope: One line in ObservedCOPSensor._modelled_cop.

## Non-findings

- Every entity of every platform builds, translates and publishes a well-typed value over 168 cells (6 topologies x 28 toggles), two solving cycles each. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s1/matrix.py`: 28308 publications: bad_number 0, bad_timestamp 0, bad_enum 0, bad_unit 0, bad_state_class 0, unserialisable 0, dup_id 0, untranslated 0
- Published operating state and power match the plan's own draw (power + dhw_power, heat_pump_on), DHW-only and minimum-modulation cells included. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s1/matrix.py`: op_state 0 of 28308 in the matrix, 0 over the 49 arms of reach.py (perturbed: 16)
- The climate says heating while only the tank charges. Counted, not a violation: D8.md's oracle is the whole draw, and tests/entities.py asserts this behaviour. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s1/matrix.py`: climate_heating_tank_only 9
- The only entities available with an unknown state are Away Expected Return with no override set and Plan Optimization Score with no scored day, which names what it waits for. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s1/matrix.py`: none_with_available 672 = 336 + 336; both publish a value once driven (reach.py away_override, scored)
- Every d8-cells line has text in its language, equal to strings.json in English, with matching placeholders, and no two entities of a platform share a name. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s1/lang_cells.py`: 1152 cells: missing 0, mismatch 0, state_not_an_option 0, duplicate_name 0 (perturbed: missing 2)
- Away Expected Return is named in de, en and sv (redispatched C1-C3), and publishes the override's return as an aware instant, a typed local time included. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s1/lang_cells.py ; PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s1/reach.py`: 'Abwesenheit erwartete Rückkehr' / 'Away Expected Return' / 'Borta förväntad hemkomst'; arms away_override, away_naive_return, away_expired: 0 misses
- Every declared state and attribute state comes out of the real entity when its payload key holds it. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s1/states.py`: 93 facets, 558 cells, not_published 0 (perturbed: 1)
- Rare states are reached from their inputs or learners: boosts, blocks, pump modes, wood, upper slab, frequency map, heavy day, COP, alarms, open window, mold floor, stale input, nine hybrid source states. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s1/reach.py`: 49 arms, target_misses 2, both the wood_cold_tank arm of D8-s1-03
- Sensors in the away configuration ignore the retired return-time helper: it is migrated once into the away override, so its absence is not a lost value. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s1/matrix.py`: away cells: away_return_time None with no override
- No step or slot says preheat_weather under flat weather at a learned heat-loss scale of 1.2 or 1.4. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s1/special.py`: 0 at scale 1.0, 0 at 1.2, 0 at 1.4 (18 cells)
- Slot energy follows from average power and duration, and no slot on an on/off pump under-reports the pump. One slot averages 0.87 kW under a 1.5 kW minimum because hot water takes the rest of the step, and its shared_kwh says so. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s1/special.py`: 212 slots: slot_energy_mismatch 0, slot_avg_below_min_on_off 1
- Estimated COP and Observed COP's modelled_cop agree whenever an outdoor reading or a forecast exists. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s1/special.py`: cop_disagree 0 of 24
- Plan Narrative's options lack block, boost, comfort_mode and system_identification. These are reasons of the running action, and no arm that sets them made the narrative publish one. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s1/states.py ; PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s1/reach.py`: 4 codes; bad_enum 0
- Monthly savings publishes the open month's row, rounded, and the debug finalize button is available only while a collector is open. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s1/cop_outdoor.py`: 12.345 -> 12.35 (row put in the payload; no month settled in six cycles); [True, False]
- The wood advice names the user's local time. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s1/cop_outdoor.py`: UTC 18:45+00:00, Europe/Stockholm 18:45+01:00

## Coverage

Both steps: universe 1152, examined 1152, nothing left. C1 to C5 examined. `states.py` puts each declared state at the key the entity reads, so it proves the entity's half of the path; only the states reached in `matrix.py` and `reach.py` are proven from the inputs on.

## Limits

- Monthly savings: no month settled in six cycles, so its value was checked with a row put in the payload.
- D8-s1-02 uses a pump mode entity the optimizer only reads. A pump whose mode the arbiter may switch was not measured.

## Harnesses

- `dev/audit/rounds/round13/D8/s1/d8common.py`
- `dev/audit/rounds/round13/D8/s1/matrix.py`
- `dev/audit/rounds/round13/D8/s1/reach.py`
- `dev/audit/rounds/round13/D8/s1/states.py`
- `dev/audit/rounds/round13/D8/s1/lang_cells.py`
- `dev/audit/rounds/round13/D8/s1/special.py`
- `dev/audit/rounds/round13/D8/s1/stale_plan.py`
- `dev/audit/rounds/round13/D8/s1/blocked_mode.py`
- `dev/audit/rounds/round13/D8/s1/wood_advisor.py`
- `dev/audit/rounds/round13/D8/s1/cop_outdoor.py`

## Unfinished

Nothing.

## Exposure

No earlier report, issue or pull request was read. `dev/audit/config/bugclasses.json` was read for the class ids; it names earlier findings by id.
