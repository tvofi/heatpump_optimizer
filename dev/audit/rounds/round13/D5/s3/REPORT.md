# D5-s3, audit round 13

Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Cells: 72 files (production modules `_` to `i`, `tests/features_inputs.py`).

## Method

Every unit of both enumerators was read beside its code by a helper reader (41 shards), who wrote one Python expression per claim that is True when the claim holds. The expressions run on the code with comments and docstrings removed (ns.py), so no comment vouches for another. The seat ran every expression again, read each contradiction beside the code it cites, and overturned those in adjudicate.json. The mechanical criteria (absent files and names, sentence length, restatement, history) ran over all units in mech.py and c3c4.py.

## Coverage

| step | universe | examined |
|---|---|---|
| D5.M1 | 0 | 0 |
| D5.M2 | 0 | 0 |
| D5.M3 | 1315 | 1315 |
| D5.M4 | 4366 | 4366 |

D5.M1: The enumerator prints no line: the cells hold no document. C383 is examined as far as it is this seat's (s3), and that part is empty. A redispatched item marked not_reached names files or documents in another seat's cells, or no file at all.

D5.M2: The enumerator prints no line: the cells hold no heading and no link. C384's s3 part is empty.

D5.M3: ledger_m3.tsv: 916 true, 31 false, 6 unverifiable, 362 no-claim; text_ledger.py check --dim D6 --plant: unrowed 0, orphan 0, malformed 0, plant_refused 1. C4, C6, C7, C8 and C385 are examined inside these cells: every docstring is a row of ledger_m4.tsv with its own check. A redispatched item marked not_reached names files or documents in another seat's cells, or no file at all.

D5.M4: ledger_m4.tsv: 3821 true, 323 false, 7 unverifiable, 215 no-claim; text_ledger.py check --dim D5 --plant: unrowed 0, orphan 0, malformed 0, plant_refused 1. Known open D5-s3-03 met: 292 units over 40 words. Two blind second readings of a random 200 of the units first rowed true found 4 more false ones (now rowed false), 2.0 %: about 75 of the other rows marked true may still be wrong. A redispatched item marked not_reached names files or documents in another seat's cells, or no file at all.

## Findings (70)

### D5-s3-01 Finnish combi-store note swaps the tap and tank temperatures

medium, bug, D5.M3. The Finnish COMBI_STORE_NOTE tells the user the tap gets {needed} °C and that the setting needs {tap} °C in the tank; the other five languages have the two figures the right way round.

Value 1 of 6 languages: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/fi_note.py`; perturbed: 0.

### D5-s3-02 assistant_flow.py: 1 of 7 strings contradicts the code (C1)

low, hygiene, D5.M3. In assistant_flow.py, 1 of 7 strings states something the code does not do; first: line 574: assistant_flow.py:574 sends stage_banner 'Copy the prompt below into your assistant' unconditionally; when build_entry_brief raises ValueError (assistant_flow.py:555-559) there is no prompt below, only 'Could not build a tuning brief for the current state.'

Value 1 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /assistant_flow.py`; perturbed: 0.

### D5-s3-03 boost.py: 1 of 12 strings contradicts the code (C1)

low, hygiene, D5.M3. In boost.py, 1 of 12 strings states something the code does not do; first: line 86: 'below its plan' is not established: pump_arbiter.py:1372 returns True when room is None or there is no planned value, and block_cold_lease passes plan=None when the plan is stale (pump_arbiter.py:1366). boost.py:1163-1164 then publishes this reason (before th

Value 1 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /boost.py`; perturbed: 0.

### D5-s3-04 climate.py: 1 of 2 strings contradicts the code (C1)

low, hygiene, D5.M3. In climate.py, 1 of 2 strings states something the code does not do; first: line 283: Logged before anything is set: climate.py:283 precedes async_set_target_temperature, which raises ServiceValidationError on a comfort-band violation (coordinator.py:3322-3327) and writes nothing, after the log already said the target was set.

Value 1 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /climate.py`; perturbed: 0.

### D5-s3-05 coordinator.py: 6 of 138 strings contradict the code (C1)

low, hygiene, D5.M3. In coordinator.py, 6 of 138 strings state something the code does not do; first: line 1592: Says 'solving in this process instead', but _await_optimize calls _note_worker_fallback (coordinator.py:1657) before 'if n > WORKER_FALLBACK_CAP' (1659): from the 4th consecutive failure it raises UpdateFailed and does not solve in process, yet the warning sti

Value 6 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /coordinator.py`; perturbed: 0.

### D5-s3-06 defrost.py: 1 of 3 strings contradicts the code (C1)

low, hygiene, D5.M3. In defrost.py, 1 of 3 strings states something the code does not do; first: line 432: Says the measured duty 'takes over from the inferred estimate: X -> Y' with X the inferred value, but below 12 samples _decide already uses the measured value whenever it is the lower (defrost.py:295-297), so in that case measured was already in force and the 

Value 1 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /defrost.py`; perturbed: 0.

### D5-s3-07 dhw_planner.py: 2 of 2 strings contradict the code (C1)

low, hygiene, D5.M3. In dhw_planner.py, 2 of 2 strings state something the code does not do; first: line 1402: Says 'using greedy planner', but the failure path returns best (dhw_planner.py:1397-1406): on the second COP-refinement pass best holds the first pass's LP schedule (1411), which is used as the seed instead of falling back (None) to the greedy planner.

Value 2 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /dhw_planner.py`; perturbed: 0.

### D5-s3-08 entry_config.py: 2 of 44 strings contradict the code (C1)

low, hygiene, D5.M3. In entry_config.py, 2 of 44 strings state something the code does not do; first: line 575: 'its default would leave an assigned radiation sensor unread': the radiation entity is read on every cycle whatever the source (coordinator.py:4310 `solar, om = reader.read(CONF_SOLAR_RADIATION_ENTITY), self._open_meteo`); the source only gates the Open-Meteo 

Value 2 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /entry_config.py`; perturbed: 0.

### D5-s3-09 fault_hold.py: 1 of 2 strings contradicts the code (C1)

low, hygiene, D5.M3. In fault_hold.py, 1 of 2 strings states something the code does not do; first: line 105: 'the optimizer stops actuating the pump until it clears': a switch-ON still goes through while the hold is on (fault_hold.py:141 `if value is not False or not consult(entry, inp): return value`, last gate of supply_hold.gated; docstring 'An ON passes'), so coo

Value 1 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /fault_hold.py`; perturbed: 0.

### D5-s3-10 features_inputs.py: 9 of 792 strings contradict the code (C1)

low, hygiene, D5.M3. In features_inputs.py, 9 of 792 strings state something the code does not do; first: line 1431: 'never judges draw tracking' is false: with a dead COP sensor bias.observed is False, so thermal_learning.py _fold_cop runs `if not observed and (refusal := self.measured_cop.judge_ratio(...))`, and accuracy.py MeasuredCop._judge_ratio applies `abs(ratio - ewm

Value 9 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /features_inputs.py`; perturbed: 0.

### D5-s3-11 heat_curve.py: 2 of 21 strings contradict the code (C1)

low, hygiene, D5.M3. In heat_curve.py, 2 of 21 strings state something the code does not do; first: line 631: 'range narrower than the displace': the persistent arm flags saturation when baseline+delta leaves [lo, hi] (heat_curve.py persistent_target: `target = _within_range(banded, reading); return target, target != banded`), e.g. range 20..90 (70 K wide) with baseli

Value 2 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /heat_curve.py`; perturbed: 0.

### D5-s3-12 inputs.py: 1 of 12 strings contradicts the code (C1)

low, hygiene, D5.M3. In inputs.py, 1 of 12 strings states something the code does not do; first: line 998: The debug line says 'which no reader converts', but _value_in_model_units (custom_components/heatpump_optimizer/inputs.py:989-1004) only exempts temperature, energy and power units. read_flow_kg_s (inputs.py:1442-1445) calls read(), which logs this for L/min, 

Value 1 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /inputs.py`; perturbed: 0.

### D5-s3-13 issues.py: 3 of 8 strings contradict the code (C1)

low, hygiene, D5.M3. In issues.py, 3 of 8 strings state something the code does not do; first: line 179: The message names Tibber, but 'Tibber still failing' (custom_components/heatpump_optimizer/issues.py:179) is emitted for every price source: _fetch_tibber_prices (coordinator.py:4465-4500, 'Tibber or a price entity') calls _tibber_fetch_failed and the recovery

Value 3 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /issues.py`; perturbed: 0.

### D5-s3-14 __init__.py: 4 of 37 comment units contradict the code (C1)

low, hygiene, D5.M4. In __init__.py, 4 of 37 comment units state something the code does not do; first: line 155: Says it pops the stashed plan if stamped inside one interval; it pops payload and stamp unconditionally first and only the return value depends on age (__init__.py _take_fresh_handover: .pop(entry_id, None) precedes the age test).

Value 4 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /__init__.py`; perturbed: 0.

### D5-s3-15 accuracy.py: 19 of 136 comment units contradict the code (C1)

low, hygiene, D5.M4. In accuracy.py, 19 of 136 comment units state something the code does not do; first: line 912: Says measured_heat is 'the heat counter or the thermal power entity'; probe_install sets measured_heat=metered or flow_heat (thermal_model.py:1540), so a flow meter with both water probes counts too.

Value 19 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /accuracy.py`; perturbed: 0.

### D5-s3-16 approach.py: 3 of 26 comment units contradict the code (C1)

low, hygiene, D5.M4. In approach.py, 3 of 26 comment units state something the code does not do; first: line 1: Says that per age bin since a space run's end it keeps the draw while nothing was asked; observe only samples the first quiet interval after a run (was is True), where start_s == ended_s, so only ramp bin 0 ever fills (approach.py observe: '_put(self.ramp, (st

Value 3 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /approach.py`; perturbed: 0.

### D5-s3-17 arbiter_record.py: 5 of 52 comment units contradict the code (C1)

low, hygiene, D5.M4. In arbiter_record.py, 5 of 52 comment units state something the code does not do; first: line 1: Wrong words: "The record's readers and writers are pump_arbiter's". Others write ArbiterState too: frost_hold.py:128/147 set held.frost_holding, supply_hold.py:120/248/282/291 set supply_held, cooling_asked, return_unheld, cooling_returned; fault_hold.py:143 s

Value 5 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /arbiter_record.py`; perturbed: 0.

### D5-s3-18 assistant.py: 1 of 51 comment units contradicts the code (C1)

low, hygiene, D5.M4. In assistant.py, 1 of 51 comment units states something the code does not do; first: line 984: Says 'Nothing is converted or rounded ... each item only has its value field renamed'. For zones it also rewrites the value: assistant.py _item_from_structured does `value = [_zone_from_structured(zone) for zone in value]`, which drops None fields and converts

Value 1 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /assistant.py`; perturbed: 0.

### D5-s3-19 away.py: 3 of 52 comment units contradict the code (C1)

low, hygiene, D5.M4. In away.py, 3 of 52 comment units state something the code does not do; first: line 1: 'a plain input_boolean' and 'the return time from a datetime helper' are no longer live sources: config_flow.py:1947 offers only person/device_tracker/calendar/binary_sensor, away.py:308-310,615-616 drop an input_boolean presence entity after one copy into the

Value 3 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /away.py`; perturbed: 0.

### D5-s3-20 battery.py: 2 of 25 comment units contradict the code (C1)

low, hygiene, D5.M4. In battery.py, 2 of 25 comment units state something the code does not do; first: line 195: 'a field there is overwritten only when its entity read OK ... with no probes the whole view is assembled from constructor defaults': unsensed slab temperatures are advanced by the model and published into ThermalState (coordinator.py:4433-4435, thermal_learni

Value 2 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /battery.py`; perturbed: 0.

### D5-s3-21 binary_sensor.py: 2 of 15 comment units contradict the code (C1)

low, hygiene, D5.M4. In binary_sensor.py, 2 of 15 comment units state something the code does not do; first: line 108: Says 'while it is tripped every learner freezes (reason "ventilation")'. learning_freeze.reason refuses only _ROOM_AIR_KINDS for ventilation (ROOM_AIR, OCCUPANCY, COMFORT, SPACE_HEAT, CEILING); PLANT, STORE, TANK_DRAW, METERED_SPACE_HEAT and DELIVERED_RATIO sa

Value 2 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /binary_sensor.py`; perturbed: 0.

### D5-s3-22 boost.py: 4 of 111 comment units contradict the code (C1)

low, hygiene, D5.M4. In boost.py, 4 of 111 comment units state something the code does not do; first: line 1: 'DHW boost matches the planner's own hot-water ceiling (80 % of nameplate)': boost.py:639 writes max_power*0.8 only, while the planner runs max(0.1, p_max*0.8, p_min if p_min<=p_max) (dhw_charges.py:260), so a pump whose minimum exceeds 0.8 of nameplate (fixed

Value 4 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /boost.py`; perturbed: 0.

### D5-s3-23 button.py: 3 of 18 comment units contradict the code (C1)

low, hygiene, D5.M4. In button.py, 3 of 18 comment units state something the code does not do; first: line 1: Names the seventh button 'Finalize Debug Collection'; it is 'Learning Finalize Debug Collection' (strings.json button.learning_finalize_debug.name; button.py:273), while the other six are quoted in full.

Value 3 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /button.py`; perturbed: 0.

### D5-s3-24 circulation.py: 1 of 32 comment units contradicts the code (C1)

low, hygiene, D5.M4. In circulation.py, 1 of 32 comment units states something the code does not do; first: line 225: 'a pass that runs beside it finds the pump already told to stop and sends nothing': circulation.py:237 async_stop commands SPACE with on=True (run), so the record at :124 says on, not stop.

Value 1 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /circulation.py`; perturbed: 0.

### D5-s3-25 climate.py: 1 of 21 comment units contradicts the code (C1)

low, hygiene, D5.M4. In climate.py, 1 of 21 comment units states something the code does not do; first: line 204: Says 'The sensor platform gates six temperature sensors on reading_ok'. sensor.py gates seven through _MeasuredTemperatureMixin: IndoorTemp, Slab, UpperFloor, LowerFloor, FloorReturn, BufferTank and DHWTemperature (sensor.py:705,871,1093,1142,1169,1216,1246), 

Value 1 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /climate.py`; perturbed: 0.

### D5-s3-26 comfort_band.py: 1 of 28 comment units contradicts the code (C1)

low, hygiene, D5.M4. In comfort_band.py, 1 of 28 comment units states something the code does not do; first: line 1: Wrong words: 'the slider's own maximum sitting one degree above the configured ceiling'. climate.py:139 _attr_max_temp = config.max_temperature (the overshoot was removed). Also stale: apply_schedule now runs comfort_band.violations (services.py:1216), not 'a 

Value 1 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /comfort_band.py`; perturbed: 0.

### D5-s3-27 comfort_floor.py: 1 of 5 comment units contradicts the code (C1)

low, hygiene, D5.M4. In comfort_floor.py, 1 of 5 comment units states something the code does not do; first: line 1: Says _build_comfort_bounds calls both the floor and the room-step labelling; only raised_floor is reached from it (via _comfort_bounds, optimizer.py:3404-3419), while mark_room_floor is called from _build_result (optimizer.py:3996).

Value 1 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /comfort_floor.py`; perturbed: 0.

### D5-s3-28 comfort_learning.py: 5 of 29 comment units contradict the code (C1)

low, hygiene, D5.M4. In comfort_learning.py, 5 of 29 comment units state something the code does not do; first: line 1: Says 'evidence has to be consistent before the value moves': one 2 K override at neutral price reaches EVIDENCE_THRESHOLD (comfort_learning.py:199) and moves the weight at once.

Value 5 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /comfort_learning.py`; perturbed: 0.

### D5-s3-29 config_flow.py: 30 of 293 comment units contradict the code (C1)

low, hygiene, D5.M4. In config_flow.py, 30 of 293 comment units state something the code does not do; first: line 1117: Says 'Every saving page in the options flow carries the same last field'. The set-up check confirm page saves options (setup_page.py:197 async_update_entry) with _CONFIRM_SCHEMA holding only 'confirm' (setup_page.py:23), no after_save.

Value 30 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /config_flow.py`; perturbed: 0.

### D5-s3-30 const.py: 18 of 312 comment units contradict the code (C1)

low, hygiene, D5.M4. In const.py, 18 of 312 comment units state something the code does not do; first: line 53: Without a lower-floor sensor the lower zone takes the room temperature (coordinator.py:4286 'state.lower_floor_temperature = state.room_temperature'), not floor return + 0.5 K; the floor return only seeds the slab (comment at coordinator.py:4278).

Value 18 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /const.py`; perturbed: 0.

### D5-s3-31 coordinator.py: 52 of 742 comment units contradict the code (C1)

low, hygiene, D5.M4. In coordinator.py, 52 of 742 comment units state something the code does not do; first: line 500: 'One fence, one call site' (coordinator.py:512): the fence has many call sites, e.g. coordinator.py:537, 3849, 3854, 3884, 5208-5213, 5267. The rest (first cause WARNING, repeats DEBUG, None on raise) holds.

Value 52 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /coordinator.py`; perturbed: 0.

### D5-s3-32 curve_learning.py: 2 of 18 comment units contradict the code (C1)

low, hygiene, D5.M4. In curve_learning.py, 2 of 18 comment units state something the code does not do; first: line 1: Evidence is not limited to days 'while the displace was already being driven down': track_comfort/CurveLearner.observe book every commanded-curve cycle's margin regardless of displace (thermal_learning.py track_comfort; curve_learning.py:108-130).

Value 2 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /curve_learning.py`; perturbed: 0.

### D5-s3-33 debugger.py: 4 of 85 comment units contradict the code (C1)

low, hygiene, D5.M4. In debugger.py, 4 of 85 comment units state something the code does not do; first: line 1: Says Ending it 'runs the pre-study's five self-tests once'. DebugCollector._async_finish passes six checks to run_self_tests (debugger.py:951-958: stores, accuracy, solver, sensors, setup, feeds).

Value 4 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /debugger.py`; perturbed: 0.

### D5-s3-34 defrost.py: 9 of 58 comment units contradict the code (C1)

low, hygiene, D5.M4. In defrost.py, 9 of 58 comment units state something the code does not do; first: line 161: _interp_position is piecewise linear, but 'keeps DefrostDerate.factor continuous' fails: _factor_uncached returns f00 when f00 == f10 == f01 without looking at f11 (defrost.py:351-356); with only bucket (3,1) derated factor jumps 1.0 -> 0.80 across 3.5 C at 85

Value 9 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /defrost.py`; perturbed: 0.

### D5-s3-35 device_prefill.py: 3 of 17 comment units contradict the code (C1)

low, hygiene, D5.M4. In device_prefill.py, 3 of 17 comment units state something the code does not do; first: line 85: Says the last five fields are 'carried for the fuzzy fallback (G7b-3)'. state_class is read by nothing: name_match's Named protocol (name_match.py:74-107) has no state_class and config_flow._device_record passes state_class=None (config_flow.py:2302).

Value 3 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /device_prefill.py`; perturbed: 0.

### D5-s3-36 dhw_charges.py: 4 of 46 comment units contradict the code (C1)

low, hygiene, D5.M4. In dhw_charges.py, 4 of 46 comment units state something the code does not do; first: line 166: optimizer.py:791 _padded_mask also cuts/pads the off mask to n_steps and optimizer.py:4796 applies it to off_steps (the space half), so forced_off_with is not the one place the off mask is fitted to the horizon.

Value 4 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /dhw_charges.py`; perturbed: 0.

### D5-s3-37 dhw_draws.py: 1 of 15 comment units contradicts the code (C1)

low, hygiene, D5.M4. In dhw_draws.py, 1 of 15 comment units states something the code does not do; first: line 154: Says 'max keeps +-inf (and would fold it into the reservoir)'. max(0.0, float('-inf')) is 0.0, so only +inf survives the max in DrawStats.from_dict (dhw_draws.py from_dict).

Value 1 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /dhw_draws.py`; perturbed: 0.

### D5-s3-38 dhw_learning.py: 5 of 72 comment units contradict the code (C1)

low, hygiene, D5.M4. In dhw_learning.py, 5 of 72 comment units state something the code does not do; first: line 1: Stale: 'hands it the shared ThermalParameters it learns into, and three narrow callables'. __init__ takes params: Callable[[], ThermalParameters] plus publish (dhw_learning.py:428-431); nothing is learned into a shared object, it is published (coordinator.py:1

Value 5 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /dhw_learning.py`; perturbed: 0.

### D5-s3-39 dhw_planner.py: 17 of 128 comment units contradict the code (C1)

low, hygiene, D5.M4. In dhw_planner.py, 17 of 128 comment units state something the code does not do; first: line 1: Says optimize passes the planner 'down to the two DHW builds a solve makes'; _dhw_build is called from five sites: optimizer.py:519, 1827, 1920, 4072, 5474 (two of them in multi-round loops).

Value 17 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /dhw_planner.py`; perturbed: 0.

### D5-s3-40 dhw_schedule.py: 8 of 55 comment units contradict the code (C1)

low, hygiene, D5.M4. In dhw_schedule.py, 8 of 55 comment units state something the code does not do; first: line 1: Claims renderer output is read back by every loader including spec_problem, and a range without selector applies to all seven days. 'Mo 23:50-00:10' passes spec_problem but renders as 'Mo 00:00-00:10, Mo 23:50-24:00' (split by _normalize, dhw_schedule.py:500),

Value 8 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /dhw_schedule.py`; perturbed: 0.

### D5-s3-41 diagnosis.py: 1 of 9 comment units contradicts the code (C1)

low, hygiene, D5.M4. In diagnosis.py, 1 of 9 comment units states something the code does not do; first: line 83: 'Returns None only when the baseline itself cannot run': it also returns None for a non-finite actual_temp, before the baseline runs (diagnosis.py:92-93)

Value 1 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /diagnosis.py`; perturbed: 0.

### D5-s3-42 diagnostics.py: 5 of 34 comment units contradict the code (C1)

low, hygiene, D5.M4. In diagnostics.py, 5 of 34 comment units state something the code does not do; first: line 1: 'Two kinds of entity id are an exception to ids are kept' (person/device_tracker, calendar): a third is redacted, the away presence/return and holiday options whatever their domain, e.g. binary_sensor (diagnostics.py:104-116 AWAY_ENTITY_KEYS in TO_REDACT).

Value 5 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /diagnostics.py`; perturbed: 0.

### D5-s3-43 disinfection.py: 2 of 41 comment units contradict the code (C1)

low, hygiene, D5.M4. In disinfection.py, 2 of 41 comment units state something the code does not do; first: line 124: 'ON writes issued during the current boost': disinfection.py:189 increments on_attempts before _write, which at :290-294 returns False without calling the service when the switch has no usable state, so attempts that issued no write are counted against ON_ATTE

Value 2 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /disinfection.py`; perturbed: 0.

### D5-s3-44 draw_range.py: 9 of 129 comment units contradict the code (C1)

low, hygiene, D5.M4. In draw_range.py, 9 of 129 comment units state something the code does not do; first: line 1: planned_range is read by no solve (draw_range.py:1286-1294; solve_band :1389-1429 never reads engaged), so the plan does not stop asking above the clamp ('Once engaged the plan no longer asks above the clamp'); solve_band also books the learned floor (:1412, :

Value 9 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /draw_range.py`; perturbed: 0.

### D5-s3-45 drift.py: 3 of 39 comment units contradict the code (C1)

low, hygiene, D5.M4. In drift.py, 3 of 39 comment units state something the code does not do; first: line 1: Says one CUSUM serves 'every drift detector', three places including the snapshot bias test: only thermal_learning.py:415-417 builds Cusum (vent, COP health); snapshots.py:133-167 counts bias days itself.

Value 3 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /drift.py`; perturbed: 0.

### D5-s3-46 duty_ledger.py: 1 of 21 comment units contradicts the code (C1)

low, hygiene, D5.M4. In duty_ledger.py, 1 of 21 comment units states something the code does not do; first: line 1: Says 'unmeasured (no power meter and no tank rise)'. step_verdict (duty_ledger.py:231-233) also gives unmeasured to a metered run of unread kind on a hot-water step whose tank was not read.

Value 1 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /duty_ledger.py`; perturbed: 0.

### D5-s3-47 duty_switch.py: 9 of 85 comment units contradict the code (C1)

low, hygiene, D5.M4. In duty_switch.py, 9 of 85 comment units state something the code does not do; first: line 1: 'Everything below the registry takes the pump's _Record, never the coordinator': detach(coord) duty_switch.py:561, starts_attributes(coord) :690 and planner_fields(coord, cfg) :957 sit below record_for and take the coordinator. Also 'the legs move on a latch o

Value 9 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /duty_switch.py`; perturbed: 0.

### D5-s3-48 early_cutoff.py: 2 of 41 comment units contradict the code (C1)

low, hygiene, D5.M4. In early_cutoff.py, 2 of 41 comment units state something the code does not do; first: line 1: Says the integration has no minimum on-time or off-time of its own, so this module adds both; supply_hold.py:28-29,118 already holds writes under runs.MIN_RUN/MIN_PAUSE (runs.py:45-46), and early_cutoff's MIN_ON/MIN_OFF are those very constants (early_cutoff.p

Value 2 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /early_cutoff.py`; perturbed: 0.

### D5-s3-49 emitter_learning.py: 1 of 32 comment units contradicts the code (C1)

low, hygiene, D5.M4. In emitter_learning.py, 1 of 32 comment units states something the code does not do; first: line 452: _carry_slabs splits the measured draw with the learned factors: q_in = lr._draw_kw * (float(lr.scales[k]) * draws[k][1] / tot_kw ...) (emitter_learning.py _carry_slabs), tot_kw also summing lr.scales, so the learned value does move the slabs.

Value 1 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /emitter_learning.py`; perturbed: 0.

### D5-s3-50 emitters.py: 4 of 74 comment units contradict the code (C1)

low, hygiene, D5.M4. In emitters.py, 4 of 74 comment units state something the code does not do; first: line 332: Not every reader of stored heat loops over held_slabs: the optimizer's stored heat (optimizer.py _stored_thermal_energy) is zone_solver.stored_heat_kwh (zone_solver.py:416-431), which loops over zone_table/zone_state; only battery.py and slab_keep.py call held

Value 4 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /emitters.py`; perturbed: 0.

### D5-s3-51 entity.py: 4 of 42 comment units contradict the code (C1)

low, hygiene, D5.M4. In entity.py, 4 of 42 comment units state something the code does not do; first: line 1: Wrong words: 'Nothing here imports from the package, so the core never imports the surface layer'. entity.py:28-35 imports .const, .heat_curve, .payload, .thermal_model; and core modules do import it (coordinator.py:47, boost.py:55).

Value 4 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /entity.py`; perturbed: 0.

### D5-s3-52 entry_config.py: 6 of 55 comment units contradict the code (C1)

low, hygiene, D5.M4. In entry_config.py, 6 of 55 comment units state something the code does not do; first: line 1: Says 'a coordinator never sees its configuration change': coordinator.py:4202 replaces the coordinator's _config (replace(ctx, _config=_with_quiet_keys(...))) on a runtime parameter write; 'the declaration is the only place a key is spelled' also ignores const

Value 6 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /entry_config.py`; perturbed: 0.

### D5-s3-53 entry_tasks.py: 2 of 15 comment units contradict the code (C1)

low, hygiene, D5.M4. In entry_tasks.py, 2 of 15 comment units state something the code does not do; first: line 1: Docstring says 'every module that starts work for the entry starts it here'. away.py:252, coordinator.py:2807 and 3889, notifier.py:334, debugger.py:1084, entity.py:486, services.py:736, setup_history.py:346, off_restore.py:650 and __init__.py:363 start tasks 

Value 2 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /entry_tasks.py`; perturbed: 0.

### D5-s3-54 external_heat.py: 3 of 67 comment units contradict the code (C1)

low, hygiene, D5.M4. In external_heat.py, 3 of 67 comment units state something the code does not do; first: line 1: Docstring says activation needs several confirmations 'while release is quicker'. confirm_samples=2 and release_samples=2 (external_heat.py:130,132), and the coordinator overrides neither (coordinator.py:3595), so release needs as many samples as activation, a

Value 3 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /external_heat.py`; perturbed: 0.

### D5-s3-55 fabric_learning.py: 2 of 46 comment units contradict the code (C1)

low, hygiene, D5.M4. In fabric_learning.py, 2 of 46 comment units state something the code does not do; first: line 1: Says every function 'writes nothing it was given'. fabric_learning.fold_joint_heat_loss_and_gains records into the JointGainsMoments it is handed (`moments.add(...)`, which sets self.last and self.hours); fold_house_heat_loss_step also calls fallback callbacks

Value 2 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /fabric_learning.py`; perturbed: 0.

### D5-s3-56 fault_hold.py: 1 of 14 comment units contradicts the code (C1)

low, hygiene, D5.M4. In fault_hold.py, 1 of 14 comment units states something the code does not do; first: line 1: Wrong words: 'no slot are unusable: an unusable reading never starts a hold and never ends one'. fault_hold.py:87-89: with no fault entity configured, latch.since=None and _move(False), which ends a hold and clears the repair.

Value 1 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /fault_hold.py`; perturbed: 0.

### D5-s3-57 fault_log.py: 1 of 35 comment units contradicts the code (C1)

low, hygiene, D5.M4. In fault_log.py, 1 of 35 comment units states something the code does not do; first: line 48: Comment says 'a row is at most ~361 B in memory'. A clipped item is '…' + 160 chars (fault_log.py:122), a two-byte-per-char str of about 380 B, so the row list plus its two ints and text is about 524 B on CPython (measured); eviction of the oldest at 200 is ri

Value 1 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /fault_log.py`; perturbed: 0.

### D5-s3-58 fd_gradient.py: 2 of 14 comment units contradict the code (C1)

low, hygiene, D5.M4. In fd_gradient.py, 2 of 14 comment units state something the code does not do; first: line 55: Says the perturbed schedules are 97 where all 96 steps are free: fd_gradient.py:144-151 builds 96 perturbed rows; the 97th row exists only when f0 is None and is the unperturbed x0.

Value 2 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /fd_gradient.py`; perturbed: 0.

### D5-s3-59 features_inputs.py: 21 of 326 comment units contradict the code (C1)

low, hygiene, D5.M4. In features_inputs.py, 21 of 326 comment units state something the code does not do; first: line 4686: The helper takes `raw` and writes it to disk before the cycle (features_inputs.py:4687-4688); the null control passes the healthy ring _r12rh_doc (features_inputs.py:4707), so the loaded record does hold a room ring and report_of returns climate.a and climate.

Value 21 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /features_inputs.py`; perturbed: 0.

### D5-s3-60 flow_lift.py: 9 of 58 comment units contradict the code (C1)

low, hygiene, D5.M4. In flow_lift.py, 9 of 58 comment units state something the code does not do; first: line 1: Says the only value ever passed as flow_temp is the buffer tank temperature and on a direct plant the term is never applied; compute_cop replaces it with curve_flow_temp() when flow_curve_cop is on (thermal_model.py compute_cop), and marginal_cop passes chargi

Value 9 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /flow_lift.py`; perturbed: 0.

### D5-s3-61 flow_meter.py: 2 of 22 comment units contradict the code (C1)

low, hygiene, D5.M4. In flow_meter.py, 2 of 22 comment units state something the code does not do; first: line 55: Says running on an unknown duty returns None; with sees_dhw=True metered_run returns RUN_METERED whatever the duty, None and NO_HEAT included (flow_meter.py: 'if sees_dhw or duty == SPACE: return RUN_METERED').

Value 2 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /flow_meter.py`; perturbed: 0.

### D5-s3-62 freq_control.py: 1 of 36 comment units contradicts the code (C1)

low, hygiene, D5.M4. In freq_control.py, 1 of 36 comment units states something the code does not do; first: line 60: Says a stored ratio above the cap is 'a phantom bucket that answers every target at the range's floor'. recommend interpolates from the last real bucket (freq_control.py recommend): with buckets {5:[0.02],9:[50.0]} over 20..120 Hz a 3 kW target answers 75 Hz, 

Value 1 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /freq_control.py`; perturbed: 0.

### D5-s3-63 grid_fee.py: 3 of 33 comment units contradict the code (C1)

low, hygiene, D5.M4. In grid_fee.py, 3 of 33 comment units state something the code does not do; first: line 425: 'Nothing negative returns the fixed component': lowest starts at fixed and any smaller rule rate or entity value replaces it, positive or not (grid_fee.py:441-448); fixed 0.5 with rule 0.1 returns (0.1,'rules')

Value 3 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /grid_fee.py`; perturbed: 0.

### D5-s3-64 heat_curve.py: 3 of 63 comment units contradict the code (C1)

low, hygiene, D5.M4. In heat_curve.py, 3 of 63 comment units state something the code does not do; first: line 341: Says False when 'a due write did not go out'. A write _decide ruled due but refused by the W4 guard returns without setting send_failed (heat_curve.py:468-471; persistent budget refusal 660-666 likewise), so publish returns True (heat_curve.py:373-377) and the

Value 3 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /heat_curve.py`; perturbed: 0.

### D5-s3-65 heat_energy.py: 6 of 100 comment units contradict the code (C1)

low, hygiene, D5.M4. In heat_energy.py, 6 of 100 comment units state something the code does not do; first: line 1: Words 'its three consumers' and 'a combination mode, an unrecognised one and a last-good fallback ... are not [observed]': five module functions take an Attribution (space_heat_kw heat_energy.py:296, ran_hot_water :312, cop_duty :322, dhw_share :333, unplanned

Value 6 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /heat_energy.py`; perturbed: 0.

### D5-s3-66 hybrid_source.py: 1 of 38 comment units contradicts the code (C1)

low, hygiene, D5.M4. In hybrid_source.py, 1 of 38 comment units states something the code does not do; first: line 316: No _replay_step exists in coordinator.py or anywhere; the step the coordinator passes is thermal_learning.replay_step (coordinator.py:846, thermal_learning.py:320)

Value 1 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /hybrid_source.py`; perturbed: 0.

### D5-s3-67 inputs.py: 9 of 129 comment units contradict the code (C1)

low, hygiene, D5.M4. In inputs.py, 9 of 129 comment units state something the code does not do; first: line 1: Says 'Every sensor the optimizer depends on is read through InputReader rather than directly from hass.states'. The price entity is read directly: coordinator.py:2476 'return hass.states.get(entity_id)' (_price_entity_state), handed to pull_prices at coordinat

Value 9 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /inputs.py`; perturbed: 0.

### D5-s3-68 issues.py: 2 of 19 comment units contradict the code (C1)

low, hygiene, D5.M4. In issues.py, 2 of 19 comment units state something the code does not do; first: line 1: Docstring says 'the one place a notice is raised or cleared'. coordinator._clear_worker_fallback calls ir.async_delete_issue directly (coordinator.py:1623).

Value 2 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /issues.py`; perturbed: 0.

### D5-s3-69 Three comments cite working notes that are not in the tree (C2)

low, hygiene, D5.M4. accuracy.py:892 and :960 send the reader to BLOCKED.md and const.py:1798 to BODY.md; the tree holds neither file.

Value 3 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/mech.py`; perturbed: 4.

### D5-s3-70 config_flow.py:188 comment holds history alone (C4)

low, hygiene, D5.M4. The unit '# Added in v2.8.0' at config_flow.py:188 states only when the code came, no reason or constraint.

Value 1 units: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c3c4.py`; perturbed: 2.

## Non-findings

- known open D5-s3-03 still reproduces: comment units with a sentence over 40 words `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/mech.py`: 292 of 4366 units in 36 files (this sentence splitter)
- C3: no unit confirmed as a pure restatement of its statement; the 28 candidates are section labels of flat tables or short notes that add a fact `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c3c4.py`: 28 candidates, 0 confirmed
- C4: of 42 candidates, 41 carry a reason, a constraint or a label and 1 is history alone (returned as a finding) `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c3c4.py`: 42 candidates, 1 confirmed
- C2: the other 6 of 9 unresolved names are examples, upstream files at a pinned commit, numpy's own or a harness arm that exists `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/mech.py`: 9 candidates, 3 confirmed
- harness gap found and closed: mech.py first reported the emitters.py names p.emitter_output, p.emitter_evidence and p.emitter_open_part as absent because its word pattern skipped one-letter names; all three are ThermalParameters fields `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/mech.py`: 10 candidates before, 9 after
- five of six languages of the combi-store note give the figures in the right place `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/fi_note.py`: en sv nb da de: 0 swapped
- M3 and M4 ledgers close and refuse a planted omission `python3 tools/audit/text_ledger.py check --dim D5|D6 dev/audit/rounds/round13/D5/s3/ledger_m4.tsv|ledger_m3.tsv --plant --seat D5-s3 --repo $REPO --ref 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`: unrowed 0, orphan 0, malformed 0, plant_refused 1 for both

## Leads

- D2-s1: custom_components/heatpump_optimizer/defrost.py `DefrostDerate._factor_uncached`: The shortcut `if f00 == f10 == f01: return f00` ignores f11: with only bucket (3,1) derated at 0.8 the factor steps from 1.0 at 3.4 °C to 0.80 at 3.5 °C (85.4 % humidity), where the text promises a continuous factor.
- D2-s1: custom_components/heatpump_optimizer/dhw_charges.py `hold_steps`: Reads getattr(store, 'limited', False), a field DhwStore does not have, so it returns 0 for every store and shows_a_cycle accepts one sample at temperature where the credit asks for a 20 min hold.
- D2-s1: custom_components/heatpump_optimizer/draw_range.py `solve_approach`: The solve calls it with banded parameters while the learned approach is keyed on the configured ones, so the objective gets approach=None whenever the band differs, yet solve_band and received_schedule still report the approach energy.
- D2-s1: custom_components/heatpump_optimizer/approach.py `Approach.observe`: Samples only the first quiet interval after a run, so only bin 0 of the ramp-down profile ever fills.
- D2-s1: custom_components/heatpump_optimizer/comfort_learning.py `record_quiet_period`: Two quiet weeks subtract 0.35 a day (4.9), more than one 3 K override adds (3.0), though the comment says they cannot outweigh a clear complaint; a flat span below the no-opportunity fraction counts as evidence, the reverse of its comment.
- unknown: custom_components/heatpump_optimizer/coordinator.py `weather_stale_hours`: The docstring says card, sensors and diagnostics disclose a stale forecast; the value is published as weather_forecast_stale_hours, but no card or sensor code reads it, only diagnostics and the debugger. A user is not told that a plan runs on an old forecast except by the log.
- D1-s1: custom_components/heatpump_optimizer/duty_switch.py `DutySwitchLearner.edge`: Books an off time unclamped; one over 86400 s is stored, and from_record then refuses the whole record at the next load. Whether a real pump reaches it was not shown.

## Unfinished

- D5.M4: C1: a true row says its one to three anchors hold, not that every sentence of a long unit was executed; many anchors are patterns over the code, not runs of it. Two blind second readings of a random 200 of the units first rowed true found 4 more false ones (now rowed false), 2.0 %: about 75 of the other rows marked true may still be wrong.
- D5.M4: C5's undefined-term half has no executed check; readers marked it unevenly. Issue and pull-request numbers were not resolved, as the seat reads no GitHub. 7 units are unverifiable: history, or facts about Home Assistant.
- D5.M3: 6 strings are unverifiable: external tariff facts, or who changed a value outside the integration. The labels of tests/features_inputs.py were checked against the code; the suite was not run.

## Harnesses

- `dev/audit/rounds/round13/D5/s3/ns.py`
- `dev/audit/rounds/round13/D5/s3/run_checks.py`
- `dev/audit/rounds/round13/D5/s3/c1_false.py`
- `dev/audit/rounds/round13/D5/s3/fi_note.py`
- `dev/audit/rounds/round13/D5/s3/mech.py`
- `dev/audit/rounds/round13/D5/s3/c3c4.py`
- `dev/audit/rounds/round13/D5/s3/build_ledger.py`
- `dev/audit/rounds/round13/D5/s3/build_report.py`

## Exposure

The brief's list of known open D5 findings; the earlier audit ids that code comments cite. No register, issue, pull request or earlier report was read. For C2, mech.py resolves names over the whole export, so a file name under dev/audit/rounds could vouch for a comment.
