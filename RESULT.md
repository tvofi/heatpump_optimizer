# RESULT: pinfast-c-5ea352d5-b1

head=5ea352d5243b89cec7eb167b090b9b2e8453c80e
main=459a8346896673f7eb0c73476d1fce1da76ff1b0
shard=1/4
state=partial
written=32
survivors=0

48 site(s): 34 killed, 13 open, 0 crash only, 0 timed out, 1 skipped, 0 survived every driver. 60 min on 4 workers.

pinned   custom_components/heatpump_optimizer/accuracy.py:801 CONST -- killed by tests/features_model.py: ... a cycle five seconds over its interval is one sample for the house learner, the slab, the wood tank's rate, the settlement and the heat 
pinned   custom_components/heatpump_optimizer/boost.py:132 CLAMP_DROP -- killed by tests/boost_duration.py: remedy A's tail: 12 h at 2 h (unchanged), 14.43 h at 3 h, 16.16 h at 4 h, 20.32 h at 8 h, past it and for an unknown sum; a live four-hour b
pinned   custom_components/heatpump_optimizer/config_flow.py:2605 GUARD_OFF -- killed by tests/config_flow_steps.py: a computed value kept while its source changes is stored; kept with its source unchanged it stays unstored; the same location over a working
pinned   custom_components/heatpump_optimizer/coordinator.py:892 CMP_BOUND -- killed by tests/guard_pins.py: R11-D3-PINS-inputs 845155d3 gap of exactly OUTAGE_GAP_MINUTES is no outage
pinned   custom_components/heatpump_optimizer/coordinator.py:1278 RETURN_DEL -- killed by tests/features.py: external heat freezes the split learner too
pinned   custom_components/heatpump_optimizer/coordinator.py:1282 GUARD_OFF -- killed by tests/guard_pins.py: R11-MUTPIN-coordinator 16fff8db a NaN lower-floor residual is not oversized
pinned   custom_components/heatpump_optimizer/coordinator.py:7190 CMP_BOUND -- killed by tests/features_model.py: the house learner takes a residual inside the shared 1 K gate and refuses one outside it on either side; the lower floor reads learned from 
pinned   custom_components/heatpump_optimizer/coordinator.py:7466 GUARD_OFF -- killed by tests/guard_pins.py: R11-SEAM-cycle-reporting-p2 ac6bedc7 active override publishes manual_plan
pinned   custom_components/heatpump_optimizer/coordinator.py:9041 CMP_BOUND -- killed by tests/guard_pins.py: R11-D3-PINS-fabric df697cc0 duty window of a quarter interval observed
pinned   custom_components/heatpump_optimizer/coordinator.py:9041 CMP_BOUND -- killed by tests/guard_pins.py: R11-D3-PINS-fabric 0c99189b duty window of 3 intervals observed
pinned   custom_components/heatpump_optimizer/dhw_charges.py:102 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/dhw_charges.py:107 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/dhw_charges.py:133 CLAMP_DROP -- killed by tests/guard_pins.py: R11-D3-PINS-solver b1074e70 refill window is local
pinned   custom_components/heatpump_optimizer/dhw_charges.py:136 GUARD_OFF -- killed by tests/guard_pins.py: R11-D3-PINS-solver a1bf87cc refill window spans 6 h
pinned   custom_components/heatpump_optimizer/dhw_planner.py:1421 CLAMP_DROP -- killed by tests/guard_pins.py: R11-D3-PINS-solver b1a8d305 negative space demand prices as zero
pinned   custom_components/heatpump_optimizer/duty_legs.py:85 CMP_BOUND -- killed by tests/features_plan.py: #4401: a 5-min share computing 4.999999999999999, a 5-min heating remainder computing 4.999999999999998 and a 7.5-min second share computing
pinned   custom_components/heatpump_optimizer/external_heat.py:299 GUARD_OFF -- killed by tests/features_inputs.py: R11-D12-no-indoor-house: one real input read writes the house to the room and the upper floor; the climate entity's flag stays the indoor th
pinned   custom_components/heatpump_optimizer/external_heat.py:310 BOOLOP -- killed by tests/features_inputs.py: wood provenance (d): fading, joined, pump heat into the wood tank while it is debited: the booking is below the f = 1 one and sums to the fi
pinned   custom_components/heatpump_optimizer/fabric_learning.py:314 CLAMP_DROP -- killed by tests/features_model.py: ... the first interval, one after a gap and one at the same instant lend no earlier dT and are not folded; one 2.1 h after a two-hour sample
pinned   custom_components/heatpump_optimizer/fabric_learning.py:348 CMP_BOUND -- killed by tests/features_model.py: ... 191 samples are too few and 192 are enough, 1.99 K^2 within the hours too little and 2.0 enough
pinned   custom_components/heatpump_optimizer/fabric_learning.py:402 CLAMP_DROP -- killed by tests/features_model.py: ... gains fitted below zero pull the hours toward zero and no lower, the unseen ones with the level
pinned   custom_components/heatpump_optimizer/fd_gradient.py:40 GUARD_OFF -- killed by tests/guard_pins.py: R11-D3-PINS-solver the cheapest end with its starts priced ships; R11-D3-PINS-solver both solve paths commit every end
pinned   custom_components/heatpump_optimizer/flow_lift.py:193 GUARD_OFF -- killed by tests/features_model.py: learner: the median of supply - tank, the ceiling band and a supply below its return dropped, prior below 5
pinned   custom_components/heatpump_optimizer/open_meteo.py:203 GUARD_OFF -- killed by tests/open_meteo.py: drops null samples rather than zeroing them; rejects negative, absurd and non-numeric values; drops NaN samples; inf was already refused by 
pinned   custom_components/heatpump_optimizer/optimizer.py:749 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/scenario_offer.py:625 GUARD_OFF -- killed by tests/features_surface.py: a backfill with no month pending ends ok, without judging the hourly inputs
pinned   custom_components/heatpump_optimizer/sysid.py:139 CMP_BOUND -- killed by tests/features_model.py: ... the interval in force is the longest of 10, 15 and 30 min not above the configured one, in the settle, the step and the relax alone; nul
pinned   custom_components/heatpump_optimizer/sysid.py:1418 CMP_BOUND -- killed by tests/features_actuation.py: an experiment stamped a day ahead of the clock is no run, so the probe and the fit may arm; null: a run under the new clock, an hour ago or 
pinned   custom_components/heatpump_optimizer/sysid.py:1686 GUARD_OFF -- killed by tests/features_model.py: ... and a probe whose cheap hours shrank during the settle ends with that reason, unmissed
pinned   custom_components/heatpump_optimizer/sysid.py:2784 CMP_BOUND -- killed by tests/features_model.py: D6-s1-88: at every interval from 10 to 120 min each of a sweep's five levels stands half an hour, the last one too, and it says five of five
pinned   custom_components/heatpump_optimizer/sysid.py:2784 CMP_BOUND -- killed by tests/features_model.py: ... the command an experiment ended on stands one interval of it, a re-run inside that included; null control, from then on, before any comm
pinned   custom_components/heatpump_optimizer/valve_store.py:158 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_learning.py:49 GUARD_OFF -- killed by tests/features_model.py: R11-D12-no-indoor-lower-floor: two zones and a lower-floor sensor learn the ratio with an indoor entity, a list or not, and freeze not_confi
pinned   custom_components/heatpump_optimizer/zone_learning.py:72 GUARD_OFF -- killed by tests/guard_pins.py: R11-MUTPIN-coordinator 16fff8db a NaN lower-floor residual is not oversized
OPEN custom_components/heatpump_optimizer/coordinator.py:1097 GUARD_OFF -- table's own verdict: killed by tests/features_model.py; crash: {'tests/features_model.py': "NameError: name 'dt_h' is not defined", 'tests/features_surface.py': "NameError: name 'dt_h' is not defined"}; time limit: none; cannot judge: ['tests/entities.py']; not run: 26 
OPEN custom_components/heatpump_optimizer/dhw_charges.py:190 GUARD_OFF -- table's own verdict: killed by tests/features_surface.py; crash: {'tests/features_surface.py': "KeyError: b'\\x80\\x05\\x95\\xaf\\x03\\x00\\x00\\x00\\x00\\x00\\x00(\\x8c\\x16numpy._core.multiarray\\x94\\x8c\\x06scalar\\x94\\x93\\x94\\x8c\\x05numpy\\x94\\x8c\\x05dtype\\x94\\x93\\x94\\x8c\\x02f8\\x94\\x89\\x88\\x87\\x94R\\x94(K\\x03", 'tests/features_model.py': "KeyError: b'\\x80\\x05\\x95\\xaf\\x03\\x00\\x00\\x00\\x00\\x00\\x00(\\x8c\\x16numpy._core.multiarray\\x94\\x8c\\x06scalar\\x94\\x93\\x94\\x8c\\x05numpy\\x94\\x8c\\x05dtype\\x94\\x93\\x94\\x8c\\x02f8\\x94\\x89\\x88\\x87\\x94R\\x94(K\\x03", 'tests/features_plan.py': 'KeyError: b"\\x80\\x05\\x95\\xaf\\x03\\x00\\x00\\x00\\x00\\x00\\x00(\\x8c\\x16numpy._core.multiarray\\x94\\x8c\\x06scalar\\x94\\x93\\x94\\x8c\\x05numpy\\x94\\x8c\\x05dtype\\x94\\x93\\x94\\x8c\\x02f8\\x94\\x89\\x88\\x87\\x94R\\x94(K\\x03'}; time limit: none; cannot judge: ['tests/entities.py']; not run: 31 
OPEN custom_components/heatpump_optimizer/duty_switch.py:760 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 28 
OPEN custom_components/heatpump_optimizer/duty_switch.py:760 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 28 
OPEN custom_components/heatpump_optimizer/duty_switch.py:801 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 28 
OPEN custom_components/heatpump_optimizer/duty_switch.py:804 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 28 
OPEN custom_components/heatpump_optimizer/fabric_learning.py:99 CONST -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/fabric_learning.py:116 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/fabric_learning.py:344 GUARD_OFF -- table's own verdict: killed by tests/features_model.py; crash: {'tests/features_model.py': "NameError: name 'total' is not defined"}; time limit: none; cannot judge: ['tests/entities.py']; not run: 28 
OPEN custom_components/heatpump_optimizer/off_restore.py:291 GUARD_OFF -- table's own verdict: SKIP-TIMED-OUT; crash: none; time limit: ['tests/features_actuation.py', 'tests/config_flow_steps.py', 'tests/features_surface.py']; cannot judge: ['tests/entities.py']; not run: 20 
OPEN custom_components/heatpump_optimizer/optimizer.py:1563 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 20 
OPEN custom_components/heatpump_optimizer/sysid.py:1730 GUARD_OFF -- table's own verdict: killed by tests/features_actuation.py; crash: {'tests/features_actuation.py': "TypeError: unsupported operand type(s) for -: 'float' and 'NoneType'", 'tests/features_model.py': "TypeError: unsupported operand type(s) for -: 'float' and 'NoneType'"}; time limit: none; cannot judge: ['tests/entities.py']; not run: 27 
OPEN custom_components/heatpump_optimizer/thermal_model.py:870 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 17 
SKIPPED custom_components/heatpump_optimizer/duty_legs.py:43 CONST -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 35 SKIP-UNPARSEABLE

still running: custom_components/heatpump_optimizer/dhw_charges.py:190 GUARD_OFF tests/features.py for 13 min; custom_components/heatpump_optimizer/duty_switch.py:760 CMP_BOUND tests/features.py for 11 min; custom_components/heatpump_optimizer/duty_switch.py:760 CMP_BOUND tests/features.py for 5 min; custom_components/heatpump_optimizer/coordinator.py:1097 GUARD_OFF tests/boost_drift_replay.py for 4 min
VERDICT: INCOMPLETE
