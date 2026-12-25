# RESULT: pinfast-d-553583e7-r7

head=553583e71d003bddf1037d011f6f9ae34596063e
main=4c8394524d74a8aa1228baface554ea3921ca99e
shard=7/8
state=partial
written=12
survivors=0

17 site(s): 12 killed, 5 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 17 min on 4 workers.

pinned   custom_components/heatpump_optimizer/batchmath.py:73 CMP_BOUND -- killed by tests/features_actuation.py: recovery with the return in the plan buys less at the 10x price than one band for the whole plan, and the room is at the configured floor at
pinned   custom_components/heatpump_optimizer/comfort_floor.py:46 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/drift.py:108 BOOLOP -- killed by tests/guard_pins.py: R11-SEAM-cycle-reporting-p2 ac6bedc7 active override publishes manual_plan; R11-D3-PINS-inputs 349b2e11 stale wood probe warns once; R11-D3-
pinned   custom_components/heatpump_optimizer/external_heat.py:460 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/fabric_learning.py:167 GUARD_OFF -- killed by tests/features_surface.py: two floors stated as two groups that report calling learn the lower floor's own ratio to 0.06, off by 1.15 and right
pinned   custom_components/heatpump_optimizer/heat_curve.py:623 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/inputs.py:1573 GUARD_OFF -- killed by tests/features_inputs.py: every failure mode falls back cleanly: 1440-min boundary (r2b), missing, unavailable, state-only, no/unknown unit, lone period, past-only, a
pinned   custom_components/heatpump_optimizer/manual_plan.py:299 BOOLOP -- killed by tests/manual_plan.py: fixed_mode_manual_pins: comfort and boost honour space pinned off above floor without stale release; fixed_mode_manual_pins: comfort serves 
pinned   custom_components/heatpump_optimizer/off_restore.py:462 BOOLOP -- killed by tests/features_cycle.py: #4398 (D16-k1-1): a cycle failing in its reads under the update-failure hold, the plan stale, returns the supply switch to on and the freque
pinned   custom_components/heatpump_optimizer/published_plan.py:99 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/pump_schedule.py:132 GUARD_OFF -- killed by tests/guard_pins.py: R11-D3-PINS-actuation srr-holiday rails read the holiday setback floor; R11-D3-PINS-actuation srr-away rails read the away setback floor; R1
pinned   custom_components/heatpump_optimizer/quiet_windows.py:275 GUARD_OFF -- killed by tests/features_inputs.py: a whole day is no window the registers hold: the next one that is stands, and a row of it alone is not enforced
OPEN custom_components/heatpump_optimizer/away.py:448 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 22 
OPEN custom_components/heatpump_optimizer/heat_curve.py:679 GUARD_OFF -- table's own verdict: killed by tests/features_actuation.py; crash: {'tests/features_actuation.py': "NameError: name 'running' is not defined"}; time limit: none; cannot judge: ['tests/entities.py']; not run: 28 
OPEN custom_components/heatpump_optimizer/learner_progress.py:263 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 22 
OPEN custom_components/heatpump_optimizer/plan_rows.py:56 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 22 
OPEN custom_components/heatpump_optimizer/sensor.py:1485 BOOLOP -- table's own verdict: killed by tests/plan_view.py; crash: {'tests/plan_view.py': 'IndexError AT THE MUTATED LINE, to be read: IndexError: list index out of range', 'tests/features_surface.py': 'IndexError AT THE MUTATED LINE, to be read: IndexError: list index out of range', 'tests/features_actuation.py': 'IndexError AT THE MUTATED LINE, to be read: IndexError: list index out of range'}; time limit: none; cannot judge: ['tests/entities.py']; not run: 17 

still running: custom_components/heatpump_optimizer/away.py:448 GUARD_OFF tests/features_model.py for 2 min; custom_components/heatpump_optimizer/plan_rows.py:56 GUARD_OFF tests/features_actuation.py for 2 min; custom_components/heatpump_optimizer/learner_progress.py:263 CMP_BOUND tests/features_actuation.py for 1 min; custom_components/heatpump_optimizer/heat_curve.py:679 GUARD_OFF tests/features_model.py for 0 min
VERDICT: INCOMPLETE
