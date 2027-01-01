# verify-D17-1

Harnesses: `v_flows.py`, `v_coord.py` (own), `run_finders.sh` (finders' own, logs in `logs/`). Run from the baseline root.

| id | vote | severity | number |
|---|---|---|---|
| D17-s1-01 | weaken | medium | 0 of 96 plan steps change with the option; 5.24 kWh/day pump hot water on and off |
| D17-s1-02 | verify | medium | 0 switch-offs in 12 of 12 idle cycles at 18 C and at 10 C outdoors |
| D17-s1-03 | verify | medium | 4 of 8 cells wrong with zones, 0 of 8 without |
| D17-s1-04 | weaken | low | 2 of 2 rescues lost at 18 and 22 C outdoors, 0 of 2 at 5 and 12 C |
| D17-s1-05 | verify | medium | 2 targets changed by a proposal; 4 dropped by a reply that obeys the rule, moving the plan 41.94 to 24.23 kWh |
| D17-s1-71 | verify | low | 0 of 2 source errors shown when the brief fails on a stored enum; 2 of 2 otherwise |
| D17-s1-72 | weaken | low | 8 of 8 cells with release above rated exceed the rated value; plan effect 1.29 kWh/day at most |
| D17-s1-73 | weaken | medium | 5 recorded with only a duty sensor; 0 recorded with a mode entity; 0 recorded when the meter reads 0 |
| D17-s2-01 | weaken | medium | closed loop: heat with the sensor +2 to -6 % of without; lowest room within 0.25 C |
| D17-s2-71 | weaken | low | 0 of 15 physically possible readings give a wrong suggestion |
| D17-s2-72 | weaken | low | 2 keys stored against the answer; 0.00 kWh plan change |
| D17-s2-73 | verify | low | 4 of 8 edits refused with hot water off; untouched defaults pass |

## D17-s1-01: weaken, medium

- **value**: 0 of 96 plan steps change with the option; 5.24 kWh/day pump hot water on and off
- **metric_definition**: Steps of the published 24 h plan whose hot-water draw differs by > 0.01 kW between option on and off, source active and available
- **method**: Finder's k_hybrid_dhw.py with its arms; own: PYTHONPATH=tests/hastub python3 $HOME/verify-D17-1/v_coord.py hybrid (entry written as data, tank 42/50/55 C) Box: 4 cores, load1 0.6-13 during the runs, thread_factor 1.00-1.01 (loop_return.py 1.5-1.8: pool); every number is a count or a solver-plan quantity, none a timing.
- **attacks**: Perturbation moves: 5.58 to 0.00. Null controls hold: off 5.58, source unavailable 5.52, flat price 5.60. Leave-one-out by tank temperature: the option changes 0 of 96 steps at each of 42, 50 and 55 C; even at 55 C the pump is planned 3.87 kWh. Consequence: the pump makes hot water the owner said the boiler makes, about 4-5 kWh of electricity every day, and under duty control 2 'Hot water' mode writes. What stops it today: turning hot water off altogether (own run: 0.00 kWh), which then also loses it when the source is unavailable. Not high: no comfort or safety loss, needs the optional boiler mode plus this option, and a manual way round exists. The help describes who heats the water; it does not say 'the plan stops', but no other effect was seen either: freeze_reason was None.
- **reproduced**: 5.58 kWh on and off; perturbed 0.00
- **independent_value**: 0 of 96 steps changed; 5.24 kWh on, 5.24 off
- **reachable**: Yes: options page, building, plain boolean; no stub-only path. Judged from the code and the stub: no real Home Assistant was run.
- **class**: N-dead-input
- **seam_rule_enumerates**: Partly: it lists the flag's readers (hybrid_source, learning_freeze, topology, const), not the solve inputs where the reader is missing

## D17-s1-02: verify, medium

- **value**: 0 switch-offs in 12 of 12 idle cycles at 18 C and at 10 C outdoors
- **metric_definition**: Cycles of 12, one an hour, in which the plan commands no space heat now or next, and the number of turn_off calls to the configured pump switch over them
- **method**: Finder's n_circ.py; own: PYTHONPATH=tests/hastub python3 $HOME/verify-D17-1/v_coord.py circ (18 C/23 C and 10 C/22.5 C, with and without a curve output, and a cold control) Box: 4 cores, load1 0.6-13 during the runs, thread_factor 1.00-1.01 (loop_return.py 1.5-1.8: pool); every number is a count or a solver-plan quantity, none a timing.
- **attacks**: Perturbation moves: 0 to 22 of 24 (own: switch goes off at the first idle cycle and stays off). Null: cold house 0. Own cold control with the perturbation on still runs the pump (freezing rail). With a curve output the pump also stays on, which the rail intends. The suite calls space_pump_follows with displace as a parameter of its own helper, so no coordinator-built idle plan (-3.3) reaches it. Consequence: the feature does nothing in a house with neither a curve output nor the valve-and-buffer path: the pump runs through every warm idle slot, as if the switch were not configured. Costs pump electricity only, no comfort: medium for a feature wholly inert in an ordinary layout, not higher.
- **reproduced**: 0 of 24 paused; perturbed 22; valve and buffer 24
- **independent_value**: 0 of 12 at both temperatures; corrected 1 switch-off, then off throughout
- **reachable**: Yes: any entry with the pump switch and no curve output. Judged from the code and the stub: no real Home Assistant was run.
- **class**: P2
- **seam_rule_enumerates**: Yes: 18 hits include the producers and pump_schedule, the one faulty reader

## D17-s1-03: verify, medium

- **value**: 4 of 8 cells wrong with zones, 0 of 8 without
- **metric_definition**: Cells of 4 outdoor temperatures x 2 room temperatures (21.0, 20.3; target 21, house sensor 21.0) whose published lift is > 0.15 C off clip(room shortfall - house shortfall, 0, 1)
- **method**: Finder's h_lift.py; own: PYTHONPATH=tests/hastub python3 $HOME/verify-D17-1/v_coord.py lift lift2 Box: 4 cores, load1 0.6-13 during the runs, thread_factor 1.00-1.01 (loop_return.py 1.5-1.8: pool); every number is a count or a solver-plan quantity, none a timing.
- **attacks**: Finder's arm reproduces: 0.70 C for a room at target; perturbation moves it to 0; unzoned 0; option off 0. It is not general: in my house the unmeasured zone model drifts down, not up, and a room at target gets 0.0 in 4 of 4 cells. There the same fault shows the other way: a room 0.7 C short gets 0.10-0.49 C instead of 0.70 in 4 of 4 cells, 0.7 without zones in 4 of 4. A room 1.5 C short still gets the full 1.0 C. So the comparison with a model temperature is the fault and its sign follows the drift. Consequence: a cold room gets part of the help, or a room at target raises the plan; bounded by the 1 C cap and the comfort target. A full 1.0 C lift was worth 5.3-5.8 kWh/day of planned heat in my house. Option is off by default. The help says it yields to the two-zone model and says nothing of zone groups.
- **reproduced**: 0.70 C; perturbed 0
- **independent_value**: zoned 4 of 8 cells wrong, unzoned 0 of 8
- **reachable**: Yes: zones saved on the page with room thermostats; no form writes sensor_entity (scout's listing). Judged from the code and the stub: no real Home Assistant was run.
- **class**: P5
- **seam_rule_enumerates**: Yes, but wide: 67 hits, the faulty reader in rooms among them

## D17-s1-04: weaken, low

- **value**: 2 of 2 rescues lost at 18 and 22 C outdoors, 0 of 2 at 5 and 12 C
- **metric_definition**: Rescue events held before an orderly async_shutdown less those held by the next coordinator on the same store; one booster switch-on a day, hourly cycles, 2 days
- **method**: Finder's c3b_rescue.py --summer and --half-hour; own: PYTHONPATH=tests/hastub python3 $HOME/verify-D17-1/v_coord.py rescue Box: 4 cores, load1 0.6-13 during the runs, thread_factor 1.00-1.01 (loop_return.py 1.5-1.8: pool); every number is a count or a solver-plan quantity, none a timing.
- **attacks**: Perturbation moves: 3 lost to 0. Nulls: winter 0 of 3, 12 C 0 of 3. Attack tried: the finder never shuts the coordinator down, and an unload might write the store; refuted by number, an orderly async_shutdown still loses 2 of 2 at 18 C, as does none. Consequence: after a restart in warm weather the planning margin falls from 2.0 to 0.0 C until rescues recur; the cost is a few more booster starts. What bounds it: the option is off by default, it needs a booster entity, warm weather and a restart, and the events come back by themselves. Hence low.
- **reproduced**: 3 of 3 lost, margin 2.0 to 0.0; saved arm 0
- **independent_value**: 2 of 2 lost at 18 C and 22 C with orderly shutdown; 0 of 2 at 5 C and 12 C
- **reachable**: Yes: any restart or reload in warm weather. Judged from the code and the stub: no real Home Assistant was run.
- **class**: N-restart
- **seam_rule_enumerates**: Yes for the recording seams (8 hits); the missing save itself is not something it can list

## D17-s1-05: verify, medium

- **value**: 2 targets changed by a proposal; 4 dropped by a reply that obeys the rule, moving the plan 41.94 to 24.23 kWh
- **metric_definition**: Planned 24 h space heat with zones stored at given targets against the same zones with the targets dropped, as an obedient reply leaves them
- **method**: Finder's t_zones.py; own: PYTHONPATH=tests/hastub python3 $HOME/verify-D17-1/v_coord.py omit Box: 4 cores, load1 0.6-13 during the runs, thread_factor 1.00-1.01 (loop_return.py 1.5-1.8: pool); every number is a count or a solver-plan quantity, none a timing.
- **attacks**: Perturbation moves: 2 to 0. Nulls hold: same targets 0; the house's own comfort temperature is refused. Attack: the person approves the review and it prints old and new targets, so the 25/24 case is visible and consented to; that alone would be low. The omitted case carries the severity: the prompt forbids proposing comfort temperatures, a reply that obeys drops all 4 stored targets, and the review shows that only by leaving them out. Own number: zones stored at 23/22 C plan 41.94 kWh, with targets dropped 24.23; at 18/16 C 1.34 against 24.23. README and docs/configuration.md both say comfort temperatures are never proposed. The suite accepts a list with day_c as good (tests/assistant.py), so it pins the behaviour.
- **reproduced**: targets_changed 2; perturbed 0; null 0; dropped when omitted 4
- **independent_value**: 41.94 to 24.23 kWh (23/22 C dropped); 1.34 to 24.23 (18/16 C dropped)
- **reachable**: Yes: options flow, assistant page, pasted reply. Judged from the code and the stub: no real Home Assistant was run.
- **class**: P2
- **seam_rule_enumerates**: Yes: both files that hold the key set, the ranges and the brief

## D17-s1-71: verify, low

- **value**: 0 of 2 source errors shown when the brief fails on a stored enum; 2 of 2 otherwise
- **metric_definition**: Of the two source mistakes (both fields filled, neither filled), how many the returned form still names, by kind of stored value
- **method**: Finder's f_assistant_source_error_clobbered.py; own: PYTHONPATH=tests/hastub python3 $HOME/verify-D17-1/v_flows.py Box: 4 cores, load1 0.6-13 during the runs, thread_factor 1.00-1.01 (loop_return.py 1.5-1.8: pool); every number is a count or a solver-plan quantity, none a timing.
- **attacks**: Perturbation moves: 1 to 0 for each error. Own sweep: only the invalid enum triggers it; a text number and a NaN number in the pump's max power leave 2 of 2 shown, as does a healthy entry. Consequence: on an entry that already holds an invalid value the person reads the brief failure (with the field named) instead of 'fill one field'. That message is true and the more basic fault, and pasting a reply still works. Needs a value no form writes. Low.
- **reproduced**: one_source 1 to 0, no_source 1 to 0
- **independent_value**: 0 of 2 (invalid enum); 2 of 2 in three other entries
- **reachable**: Narrowly: needs a stored value outside the select's options (hand edit or a removed option). Judged from the code and the stub: no real Home Assistant was run.
- **class**: new: a later form error overwrites an earlier one under the same key
- **seam_rule_enumerates**: Yes: one hit, the only merge

## D17-s1-72: weaken, low

- **value**: 8 of 8 cells with release above rated exceed the rated value; plan effect 1.29 kWh/day at most
- **metric_definition**: Cells of 4 rated x 4 release values, those with release > rated, whose forecast peak exceeds rated; and the 24 h plan with the peak capped less uncapped
- **method**: Finder's f_room_source_rated_kw_no_stored_cap.py; own: PYTHONPATH=tests/hastub python3 $HOME/verify-D17-1/v_coord.py rated Box: 4 cores, load1 0.6-13 during the runs, thread_factor 1.00-1.01 (loop_return.py 1.5-1.8: pool); every number is a count or a solver-plan quantity, none a timing.
- **attacks**: Perturbation moves: excess 5.869 kW to 0. Control: the flag-only instant source follows its rating (1 to 4 kW). Attack: is max() meant? tests/features_inputs.py asserts that the rated power lifts a smaller release's cap, so the code is as tested, but strings.json ('to bound stored peaks') and docs/configuration.md ('step ceiling on stored releases') both promise a ceiling; the two disagree. Consequence measured: with a 9.8 kW computed release and 2 kW rated the plan is 24.90 kWh, capped 26.19 (+1.29); with a 2.45 kW release 25.70 against 25.76. The stove's stored energy is unchanged and only its timing moves. Needs a stored source, a surface sensor and a rating set by hand (preset 0). Low.
- **reproduced**: 5.869 kW over rated; capped 0
- **independent_value**: 8 of 8 cells; plan 24.90 to 26.19 kWh (+1.29), 25.70 to 25.76 (+0.06)
- **reachable**: Yes: building page, stored kinds show the field. Judged from the code and the stub: no real Home Assistant was run.
- **class**: N-dead-input
- **seam_rule_enumerates**: Yes: one hit, shared by both slots

## D17-s1-73: weaken, medium

- **value**: 5 recorded with only a duty sensor; 0 recorded with a mode entity; 0 recorded when the meter reads 0
- **metric_definition**: Calls of MeasuredCop.record over 6 half-hour cycles of a hot-water run, heat_meter_sees_dhw off, running signal not patched, by signal and by what the heat meter reads
- **method**: Finder's f_heat_meter_sees_dhw_thermal_power.py (patches running_now); own: PYTHONPATH=tests/hastub python3 $HOME/verify-D17-1/v_coord.py cop (16 cells: signal none/duty/mode/both x meter 9, 1.5, 0 kW, and 9 kW declared as seeing hot water) Box: 4 cores, load1 0.6-13 during the runs, thread_factor 1.00-1.01 (loop_return.py 1.5-1.8: pool); every number is a count or a solver-plan quantity, none a timing.
- **attacks**: Perturbation moves: 3 to 0; the flow-meter control records 0. Attack 1, a second gate: with a mode entity the install probe's cop_measured(dhw) refuses the record, 0 in all cells with the option off, so the promise holds there; only the COP scale still trains. Attack 2, the physics: the finder's meter reads 9 kW while declared not to see hot water. A meter placed as declared reads about 0 on a hot-water run and records 0 in all four signal set-ups. What is left: a duty sensor without a mode entity and a meter that reads something. At 9 kW the recorded COP 3.0 is the real figure, filed on the space curve (scale 1.02); at 1.5 kW it records 0.5 and the scale every plan's cost uses falls to 0.886 in 5 cycles. Documented promise broken on part of the installs: medium, not high.
- **reproduced**: 3 samples; perturbed 0; flow meter 0
- **independent_value**: duty only: 5 (9 kW), 5 (1.5 kW), 0 (0 kW); mode entity: 0, 0, 0
- **reachable**: Partly: a duty sensor, no mode entity, and a thermal meter with a non-zero reading during hot water. Judged from the code and the stub: no real Home Assistant was run.
- **class**: P2
- **seam_rule_enumerates**: No: it finds the one branch in flow_meter, not cop_sample/cop_measured, which decide the record, nor the scale fold

## D17-s2-01: weaken, medium

- **value**: closed loop: heat with the sensor +2 to -6 % of without; lowest room within 0.25 C
- **metric_definition**: Heat delivered over 24 h and the lowest room temperature when the loop's return follows the commanded heat (simple one-room plant), sensor against no sensor
- **method**: Finder's loop_return.py and --fix; own: PYTHONPATH=tests/hastub python3 $HOME/verify-D17-1/v_coord.py loop (48 half-hour cycles; 1.5 kW pump, three plants; and a 5 kW pump, logs/v_loop_5kW.log) Box: 4 cores, load1 0.6-13 during the runs, thread_factor 1.00-1.01 (loop_return.py 1.5-1.8: pool); every number is a count or a solver-plan quantity, none a timing.
- **attacks**: Reproduces exactly: 16.54 to 0.00 kWh at 38 C; --fix gives 16.43; mirrored house 21.28 both; one-zone spread 0.000. The write is wrong: radiator water lands in the upper floor's slab (37.47 C). Attack: the 0.00 kWh is one plan at a frozen 38 C. When heating stops the loop cools, the finder's own table plans 16.43 kWh at 21 C, and heating returns. Closed loop, sensor / none: 68.7/67.2 kWh (5 kW pump), 67.0/68.5, 64.6/68.5 and 89.4/93.4 kWh, that is +2 to -6 %; lowest room +0.23, -0.12, +0.11 and -0.14 C; end of day up to 0.6 C lower. So the house does not go unheated; heat is mistimed and a little low, and the published plan is wrong on every cycle with a warm loop. What stops worse: the loop's own cooling. Limits of this attack: a one-room plant with assumed constants, and the pump following the plan; a house whose pump heats by its own curve keeps a warm loop and a zero plan. The sensor is optional, radiators below and floor heating above is an uncommon layout, and the one-zone case is a missing effect. Medium.
- **reproduced**: 0.00 kWh at 38 C against 16.54; --fix 16.43; one-zone spread 0.000
- **independent_value**: closed loop heat -2 %, -6 %, -4 % (1.5 kW pump, three plants), +2 % (5 kW pump); lowest room within 0.25 C
- **reachable**: Yes: quick setup offers both emitters and the sensor field, and the help tells the owner to place it there. Judged from the code and the stub: no real Home Assistant was run.
- **class**: new: a sensor's reading is written to another store than the one it is in
- **seam_rule_enumerates**: Yes: read_fields' definition and its callers, the guard included

## D17-s2-71: weaken, low

- **value**: 0 of 15 physically possible readings give a wrong suggestion
- **metric_definition**: Of 8 pump capacities of 3-30 kW stated in W and 7 set-points of 308-343 K, those for which the prefill form suggests a wrong value
- **method**: Finder's f71_unit_scale.py; own: PYTHONPATH=tests/hastub python3 $HOME/verify-D17-1/v_flows.py Box: 4 cores, load1 0.6-13 during the runs, thread_factor 1.00-1.01 (loop_return.py 1.5-1.8: pool); every number is a count or a solver-plan quantity, none a timing.
- **attacks**: Perturbation moves: 4 to 0. Attack: the finder's inputs cannot occur. 60 W is not a heat pump's capacity and 55 K is -218 C; an entity that says 55 with unit K is mislabelled and 55 C is then right. Own sweep: every possible W or K reading is dropped by the form's range check, 0 of 15; the largest W figure that gets through is 60 W. Control: kW capacities of 5-30 are suggested correctly and 55 C as 55. What is left: a capacity published in W or a set-point in K is silently not pre-filled, so the person types it, and any suggestion is reviewed on the form before saving. Lost convenience, no wrong value: low.
- **reproduced**: 4 wrong suggestions; perturbed 0
- **independent_value**: 0 of 15; largest W value suggested 60 W
- **reachable**: The wrong-value path: no, not with a possible reading. The lost suggestion: yes. Judged from the code and the stub: no real Home Assistant was run.
- **class**: N-missing-unit-scale
- **seam_rule_enumerates**: Partly: it names the unit families, not device_prefill's scale or modbus_prefill.infer, where a factor would go

## D17-s2-72: weaken, low

- **value**: 2 keys stored against the answer; 0.00 kWh plan change
- **metric_definition**: Planned 24 h space heat plus hot water with the two leaked probes (65/55 C) less without, wood furnace answered no
- **method**: Finder's f72_wood_probe_leak.py; own: PYTHONPATH=tests/hastub python3 $HOME/verify-D17-1/v_flows.py and PYTHONPATH=tests/hastub python3 $HOME/verify-D17-1/v_coord.py wood Box: 4 cores, load1 0.6-13 during the runs, thread_factor 1.00-1.01 (loop_return.py 1.5-1.8: pool); every number is a count or a solver-plan quantity, none a timing.
- **attacks**: Perturbation moves: 2 to 0. Control: no probes picked stores 0. Attack: derive's docstring says probes are written whenever the user picked them, so the write is deliberate; but the flow first proposes 'yes' for both wood answers after the probes are picked, and the person's second, explicit 'no' is then contradicted by stored_answers (wood_buffer_tank True). The furnace answer itself is kept (wood_furnace_enabled False, answers False). Consequence measured: none in the plan, 0.00 kWh, layout unchanged (no valve). The next visit to Quick setup shows 'yes' for the tank. Needs contradictory input (sensors picked, tank denied). Low.
- **reproduced**: 2 keys leaked; perturbed 0
- **independent_value**: 2 with probes, 0 without; plan change 0.00 kWh
- **reachable**: Yes: both fields and both answers are on one page. Judged from the code and the stub: no real Home Assistant was run.
- **class**: P2
- **seam_rule_enumerates**: Yes: both the write and the inference in quick_setup

## D17-s2-73: verify, low

- **value**: 4 of 8 edits refused with hot water off; untouched defaults pass
- **metric_definition**: Of 8 single edits of the default hot-water setup form sent with dhw_enabled off, those the step refuses
- **method**: Finder's f73_dhw_disabled_validation.py; own: PYTHONPATH=tests/hastub python3 $HOME/verify-D17-1/v_flows.py Box: 4 cores, load1 0.6-13 during the runs, thread_factor 1.00-1.01 (loop_return.py 1.5-1.8: pool); every number is a count or a solver-plan quantity, none a timing.
- **attacks**: Perturbation moves: 2 to 0. Own sweep: refused are set-point 45, set-point 48, windows '-' and 'none'; accepted are the defaults, minimum 50, empty windows and volume 0. With hot water on the same 4 are refused, so the switch changes nothing in the check. The help says the other fields only apply when this is on. What bounds it: a person without a tank who leaves the fields alone is never stopped, and the error names the field. One extra correction during setup: low.
- **reproduced**: 2 refusals; perturbed 0
- **independent_value**: 4 of 8; defaults 0
- **reachable**: Yes: setup step and its own schema; the options page's _hot_water_errors has no such check of the switch either. Judged from the code and the stub: no real Home Assistant was run.
- **class**: new: validation ignores the switch that makes the fields inert
- **seam_rule_enumerates**: Yes: setup, options and prefill callers all listed
