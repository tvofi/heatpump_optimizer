# RESULT: pinfast-d1-7147637d-s1

head=7147637d451e7b494bb42de235573afe28a3e01a
main=88b4b39842505cf7c2b084d1c38ee3a5de9623ee
shard=1/1
state=partial
written=59
survivors=0

62 site(s): 59 killed, 3 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 24 min on 4 workers.

pinned   custom_components/heatpump_optimizer/arbiter_record.py:176 RETURN_DEL -- killed by tests/features_actuation.py: the arbiter's own last space write is its record, else the one a loop move dropped, and letting go keeps only it
pinned   custom_components/heatpump_optimizer/arbiter_record.py:266 GUARD_OFF -- killed by tests/features_actuation.py: D16-s3-05 controls: a reload keeps the hold, an install with no window is never written, and the rest hand back
pinned   custom_components/heatpump_optimizer/comfort_band.py:121 BOOLOP -- killed by tests/config_flow_steps.py: clearing solar_radiation_entity sticks once the manager validates the post; the same clear without the schema call clears solar_radiation_en
pinned   custom_components/heatpump_optimizer/comfort_band.py:121 CMP_BOUND -- killed by tests/config_flow_steps.py: R11-LATE-P1-OPTIONS: a stored floor equal to the ceiling is not refused
pinned   custom_components/heatpump_optimizer/disinfection.py:93 BOOLOP -- killed by tests/features_dhw.py: a stored lost record keeps its entity ids and drops the rest; a malformed one reads as none
pinned   custom_components/heatpump_optimizer/disinfection.py:243 GUARD_OFF -- killed by tests/guard_pins.py: R12-SEAM-kernel-time disinfection release boundary
pinned   custom_components/heatpump_optimizer/disinfection.py:261 BOOLOP -- killed by tests/features_dhw.py: recover owns again only a switch that reads on, and that once; one still unread stays lost
pinned   custom_components/heatpump_optimizer/disinfection.py:261 GUARD_OFF -- killed by tests/features_dhw.py: a lost disinfection switch that reads on again takes its repair down (control, switch.al_new configured, restarted=False): on is turned off,
pinned   custom_components/heatpump_optimizer/drift.py:108 BOOLOP -- killed by tests/guard_pins.py: R11-SEAM-cycle-reporting-p2 ac6bedc7 active override publishes manual_plan; R11-D3-PINS-inputs 349b2e11 stale wood probe warns once; R11-D3-
pinned   custom_components/heatpump_optimizer/drift.py:108 CMP_BOUND -- killed by tests/features_inputs.py: null: a stamp in the past, at the clock, or absent is kept
pinned   custom_components/heatpump_optimizer/drift.py:108 RETURN_DEL -- killed by tests/features_inputs.py: a clock set back by 1 min, 1 h or a day makes the plan stale no later than a steady clock does; null: a stamp in the past, at the clock, or 
pinned   custom_components/heatpump_optimizer/duty_switch.py:666 BOOLOP -- killed by tests/features_inputs.py: the weekly snapshot takes no learner that stands in for an unread record; null: it takes one that was read
pinned   custom_components/heatpump_optimizer/duty_switch.py:666 RETURN_DEL -- killed by tests/features_inputs.py: the weekly snapshot takes no learner that stands in for an unread record; null: it takes one that was read
pinned   custom_components/heatpump_optimizer/external_heat.py:184 GUARD_OFF -- killed by tests/features_inputs.py: an observation built without the refusal flags refuses nothing (both default False), and a rise exactly at min_rise_c_per_h (1.5) is still e
pinned   custom_components/heatpump_optimizer/external_heat.py:185 CMP_BOUND -- killed by tests/features_inputs.py: pump_idle: a meter at the idle draw is off and above it on, then the frequency class, then a commanded draw is on; nothing measured and noth
pinned   custom_components/heatpump_optimizer/external_heat.py:186 GUARD_OFF -- killed by tests/features_inputs.py: the frequency sensor answers where no meter does, the meter wins over it, and a commanded draw reads as running; pump_idle: a meter at the i
pinned   custom_components/heatpump_optimizer/external_heat.py:188 CMP_BOUND -- killed by tests/features_inputs.py: pump_idle: a meter at the idle draw is off and above it on, then the frequency class, then a commanded draw is on; nothing measured and noth
pinned   custom_components/heatpump_optimizer/external_heat.py:417 GUARD_OFF -- killed by tests/features_inputs.py: row 9: an inferred fire held active and then fading carries one no-mix line per update, never a pile; an unknown pump is no evidence against
pinned   custom_components/heatpump_optimizer/fabric_learning.py:167 GUARD_OFF -- killed by tests/features_surface.py: two floors stated as two groups that report calling learn the lower floor's own ratio to 0.06, off by 1.15 and right
pinned   custom_components/heatpump_optimizer/fabric_learning.py:598 GUARD_OFF -- killed by tests/features_surface.py: fabric: the re-anchor is None below its gate, zeroes evidence a later basis voids, and resets with the count
pinned   custom_components/heatpump_optimizer/heat_curve.py:275 BOOLOP -- killed by tests/features_actuation.py: D16-s2-01: the same in each of the cycle's ten calls, and while any of its restores is saved
pinned   custom_components/heatpump_optimizer/heat_curve.py:275 GUARD_OFF -- killed by tests/features_actuation.py: every row of the matrix: the space writers write outside cooling and not in it (mode Cool and Cool + DHW), the null control rows (Heating, A
pinned   custom_components/heatpump_optimizer/heat_curve.py:296 GUARD_OFF -- killed by tests/features_actuation.py: D16-s2-01: the same in each of the cycle's ten calls, and while any of its restores is saved; a release in any call, at a boundary or not, i
pinned   custom_components/heatpump_optimizer/heat_curve.py:463 BOOLOP -- killed by tests/features_actuation.py: a held heat-curve write that raises answers False and records nothing written; a refused one sends nothing; D16-s2-01: the same in each of t
pinned   custom_components/heatpump_optimizer/heat_curve.py:463 GUARD_OFF -- killed by tests/features_actuation.py: the cooling hand-back: each armed space writer restored once to its baseline, the supply switch untouched, nothing at the next cooling pass,
pinned   custom_components/heatpump_optimizer/heat_curve.py:665 GUARD_OFF -- killed by tests/features_actuation.py: a persistent curve write whose step ends while its record is saved sends nothing, stores the record before it again and stays owed; null: wi
pinned   custom_components/heatpump_optimizer/inputs.py:1569 GUARD_OFF -- killed by tests/features_inputs.py: every failure mode falls back cleanly: 1440-min boundary (r2b), missing, unavailable, state-only, no/unknown unit, lone period, past-only, a
pinned   custom_components/heatpump_optimizer/inputs.py:1571 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/inputs.py:1587 GUARD_OFF -- killed by tests/features_inputs.py: MODE_ENTITY fee unavailable/stale returns None for fee, price, and view; _input_health tracks the slot; rules mode and live 0.40 remain fini
pinned   custom_components/heatpump_optimizer/inputs.py:1589 GUARD_OFF -- killed by tests/features_inputs.py: each unavailable secondary input is a published problem, the first dead forecast entity and the boiler's flag with it (D6-s4-01/unavailable-
pinned   custom_components/heatpump_optimizer/inputs.py:1592 GUARD_OFF -- killed by tests/features_inputs.py: each unavailable secondary input is a published problem, the first dead forecast entity and the boiler's flag with it (D6-s4-01/unavailable-
pinned   custom_components/heatpump_optimizer/inputs.py:1597 GUARD_OFF -- killed by tests/features_inputs.py: each unavailable secondary input is a published problem, the first dead forecast entity and the boiler's flag with it (D6-s4-01/unavailable-
pinned   custom_components/heatpump_optimizer/learner_progress.py:263 CMP_BOUND -- killed by tests/features_model.py: a group exactly at the least difference to outdoors is warm enough, and the aperture has its count at the last of 30 samples and not one bef
pinned   custom_components/heatpump_optimizer/learner_progress.py:263 RETURN_DEL -- killed by tests/features_model.py: each group with a ratio has its own row: its count, frozen by what holds it back, waiting where it is cold; the lower floor is off
pinned   custom_components/heatpump_optimizer/learner_progress.py:268 RETURN_DEL -- killed by tests/features_model.py: each group with a ratio has its own row: its count, frozen by what holds it back, waiting where it is cold; the lower floor is off
pinned   custom_components/heatpump_optimizer/learner_progress.py:325 CMP_BOUND -- killed by tests/features_model.py: a group exactly at the least difference to outdoors is warm enough, and the aperture has its count at the last of 30 samples and not one bef
pinned   custom_components/heatpump_optimizer/legionella.py:548 GUARD_OFF -- killed by tests/features_dhw.py: a lost disinfection switch that reads off again takes its repair down (control, switch.al_new configured, restarted=False): on is turned off
pinned   custom_components/heatpump_optimizer/off_restore.py:267 GUARD_OFF -- killed by tests/features_actuation.py: #4411: with 40 armed, the row is sent at the switch-on; a pump that drops that write gets it again within the minute ticks, with no refused-
pinned   custom_components/heatpump_optimizer/off_restore.py:269 BOOLOP -- killed by tests/features_actuation.py: D1-s2-08: a stored baseline that is not a number sends nothing: a pump that was off stays off; D1-s2-08: the dropped entry is named in the l
pinned   custom_components/heatpump_optimizer/off_restore.py:269 GUARD_OFF -- killed by tests/features_actuation.py: #4411: with 40 armed, the row is sent at the switch-on; a pump that drops that write gets it again within the minute ticks, with no refused-
pinned   custom_components/heatpump_optimizer/off_restore.py:271 GUARD_OFF -- killed by tests/features_actuation.py: the circulation restore returns each pump to the state it read before the first write (a pump the user had off stays off); a legacy baseline
pinned   custom_components/heatpump_optimizer/off_restore.py:462 BOOLOP -- killed by tests/features_cycle.py: #4398 (D16-k1-1): a cycle failing in its reads under the update-failure hold, the plan stale, returns the supply switch to on and the freque
pinned   custom_components/heatpump_optimizer/off_restore.py:462 GUARD_OFF -- killed by tests/features_actuation.py: D16-s3-03: a circulation pump whose entity was cleared from the settings is returned to its prior state, and commanded afresh once configure
pinned   custom_components/heatpump_optimizer/published_plan.py:94 GUARD_OFF -- killed by tests/guard_pins.py: R11-SEAM-cycle-reporting-p2 3304e65b zero-step result publishes empty plans
pinned   custom_components/heatpump_optimizer/published_plan.py:98 BOOLOP -- killed by tests/guard_pins.py: R11-SEAM-cycle-reporting-p2 4498461f valve hold schedule in the space plan
pinned   custom_components/heatpump_optimizer/published_plan.py:135 GUARD_OFF -- killed by tests/features_model.py: hybrid sensor and plan chart price a step's pump heat at one COP, so they name the same cheaper source on a step where the derate flips it (
pinned   custom_components/heatpump_optimizer/published_plan.py:137 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/published_plan.py:142 GUARD_OFF -- killed by tests/guard_pins.py: R11-SEAM-cycle-reporting-p2 3304e65b zero-step result publishes empty plans
pinned   custom_components/heatpump_optimizer/published_plan.py:162 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/quiet_windows.py:247 BOOLOP -- killed by tests/features_inputs.py: a whole day is no window the registers hold: the next one that is stands, and a row of it alone is not enforced
pinned   custom_components/heatpump_optimizer/quiet_windows.py:275 GUARD_OFF -- killed by tests/features_inputs.py: a whole day is no window the registers hold: the next one that is stands, and a row of it alone is not enforced
pinned   custom_components/heatpump_optimizer/quiet_windows.py:408 BOOLOP -- killed by tests/features_inputs.py: a pump outside silent mode, one whose silent flag is unread and one on standby leave the configured 0.9 x 4 kW; a silent running pump's draw
pinned   custom_components/heatpump_optimizer/quiet_windows.py:436 GUARD_OFF -- killed by tests/features_inputs.py: a pump outside silent mode, one whose silent flag is unread and one on standby leave the configured 0.9 x 4 kW; a silent running pump's draw
pinned   custom_components/heatpump_optimizer/quiet_windows.py:442 CMP_BOUND -- killed by tests/features_inputs.py: a pump outside silent mode, one whose silent flag is unread and one on standby leave the configured 0.9 x 4 kW; a silent running pump's draw
pinned   custom_components/heatpump_optimizer/running_signal.py:105 RETURN_DEL -- killed by tests/features_inputs.py: the coordinator hands the detector the frequency sensor's class: 0 Hz off, 60 Hz on, else unknown
pinned   custom_components/heatpump_optimizer/sysid.py:410 CLAMP_DROP -- killed by tests/features_actuation.py: the sweep's comfort bound, both sides: on the leaky house at -5 degC five levels at the band top fit 0.8 K but five with no heat do not, so 
pinned   custom_components/heatpump_optimizer/sysid.py:1968 BOOLOP -- killed by tests/guard_pins.py: R11-D3-PINS-sysid b4f7503c one-state UA half-width main path (D3-wave-b4f7503c6959449d); R11-D3-PINS-sysid f6016f6a one-state UA half-width 
pinned   custom_components/heatpump_optimizer/thermal_model.py:645 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/thermal_model.py:653 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
OPEN custom_components/heatpump_optimizer/room_history.py:353 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 30 
OPEN custom_components/heatpump_optimizer/sysid.py:1971 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/sysid.py:1971 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 

still running: custom_components/heatpump_optimizer/room_history.py:353 GUARD_OFF tests/features_model.py for 2 min; custom_components/heatpump_optimizer/sysid.py:1971 BOOLOP tests/features_model.py for 1 min; custom_components/heatpump_optimizer/sysid.py:1971 GUARD_OFF tests/features_model.py for 1 min; custom_components/heatpump_optimizer/sysid.py:1971 BOOLOP tests/features_actuation.py for 0 min
VERDICT: INCOMPLETE
