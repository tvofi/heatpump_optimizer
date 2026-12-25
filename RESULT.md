# RESULT: pinfast-c-5ea352d5-f7

head=5ea352d5243b89cec7eb167b090b9b2e8453c80e
main=459a8346896673f7eb0c73476d1fce1da76ff1b0
shard=7/7
state=partial
written=15
survivors=0

24 site(s): 18 killed, 6 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 15 min on 4 workers.

pinned   custom_components/heatpump_optimizer/const.py:1621 BOOLOP -- killed by tests/config_flow_steps.py: a boolean or NaN step or base snaps nothing; null: text and numpy scalars never did, a number does
pinned   custom_components/heatpump_optimizer/coordinator.py:1280 GUARD_OFF -- killed by tests/guard_pins.py: R11-MUTPIN-coordinator 16fff8db a NaN lower-floor residual is not oversized
pinned   custom_components/heatpump_optimizer/coordinator.py:9317 GUARD_OFF -- killed by tests/features_model.py: D6-s1-88, driven: at 120 min the coordinator updates every 30 min while the experiment runs and every 120 after it ends, is aborted or is fr
pinned   custom_components/heatpump_optimizer/dhw_charges.py:113 CONST -- killed by tests/guard_pins.py: R11-D3-PINS-solver b1074e70 refill window is local
pinned   custom_components/heatpump_optimizer/dhw_charges.py:140 CLAMP_DROP -- killed by tests/guard_pins.py: R11-D3-PINS-solver b1074e70 refill window is local; R11-D3-PINS-solver ddf46025 demand 1e-6 under the ceiling is not spare; R11-D3-PINS-solv
pinned   custom_components/heatpump_optimizer/dhw_charges.py:161 CMP_BOUND -- killed by tests/features_surface.py: a 4 kW pump's hot-water run is at or over its floor at every minimum, so the commit never gives up on it; the run is 0.8 of nameplate or the
pinned   custom_components/heatpump_optimizer/external_heat.py:602 GUARD_OFF -- killed by tests/features_inputs.py: external heat: a clock set back 60 minutes restarts the fade at full confidence, never above it, and it ends one window later (D1-s2-10); nu
pinned   custom_components/heatpump_optimizer/fabric_learning.py:109 GUARD_OFF -- killed by tests/features_surface.py: 7-day house scale folds inside the null arm's band of truth while release-removed folds below it
pinned   custom_components/heatpump_optimizer/fabric_learning.py:330 CMP_BOUND -- killed by tests/features_model.py: ... the first interval, one after a gap and one at the same instant lend no earlier dT and are not folded; one 2.1 h after a two-hour sample
pinned   custom_components/heatpump_optimizer/fabric_learning.py:405 CLAMP_DROP -- killed by tests/features_model.py: ... gains fitted below zero pull the hours toward zero and no lower, the unseen ones with the level
pinned   custom_components/heatpump_optimizer/flow_lift.py:269 CMP_BOUND -- killed by tests/features_model.py: CouplingShare.advance_wood: a second reading at the same instant is no rate (no division by a zero interval), and a 90-minute gap anchors no
pinned   custom_components/heatpump_optimizer/flow_lift.py:269 CMP_BOUND -- killed by tests/features_model.py: CouplingShare.advance_wood: a rate within COUPLING_ANCHOR_MAX_H, None on the first reading, past the horizon, or on a missing reading; the h
pinned   custom_components/heatpump_optimizer/scenario_offer.py:621 GUARD_OFF -- killed by tests/features_surface.py: a backfill on a disabled install writes, saves and refreshes nothing
pinned   custom_components/heatpump_optimizer/sysid.py:1486 CMP_BOUND -- killed by tests/features_actuation.py: an experiment stamped a day ahead of the clock is no run, so the probe and the fit may arm; null: a run under the new clock, an hour ago or 
pinned   custom_components/heatpump_optimizer/sysid.py:1486 CMP_BOUND -- killed by tests/features_actuation.py: null: on a steady clock the probe waits at 1 and 6.9 days and arms at 7, the fit at its minimum of 30
pinned   custom_components/heatpump_optimizer/sysid.py:1642 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/thermal_model.py:2534 RETURN_DEL -- killed by tests/guard_pins.py: R11-D3-PINS-solver 936bcb2d unreachable breach skipped, later one repaired; R11-D3-PINS-solver 91617fb4 step 0.1 K under its ceiling is pinn
pinned   custom_components/heatpump_optimizer/zone_learning.py:51 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
OPEN custom_components/heatpump_optimizer/duty_legs.py:429 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 23 
OPEN custom_components/heatpump_optimizer/duty_switch.py:804 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/duty_switch.py:804 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/fabric_learning.py:330 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 28 
OPEN custom_components/heatpump_optimizer/optimizer.py:4333 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/optimizer.py:4333 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 30 

still running: custom_components/heatpump_optimizer/optimizer.py:4333 CMP_BOUND tests/features_model.py for 2 min; custom_components/heatpump_optimizer/optimizer.py:4333 CMP_BOUND tests/features_model.py for 2 min; custom_components/heatpump_optimizer/optimizer.py:4333 CMP_BOUND tests/validate.py for 0 min; custom_components/heatpump_optimizer/optimizer.py:4333 CMP_BOUND tests/features_actuation.py for 0 min
VERDICT: INCOMPLETE
