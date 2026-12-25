# RESULT: pinfast-c-5ea352d5-f4

head=5ea352d5243b89cec7eb167b090b9b2e8453c80e
main=459a8346896673f7eb0c73476d1fce1da76ff1b0
shard=4/7
state=partial
written=15
survivors=0

19 site(s): 15 killed, 4 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 11 min on 4 workers.

pinned   custom_components/heatpump_optimizer/boost.py:132 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/coordinator.py:892 GUARD_OFF -- killed by tests/guard_pins.py: R11-D3-PINS-inputs 845155d3 gap of exactly OUTAGE_GAP_MINUTES is no outage
pinned   custom_components/heatpump_optimizer/coordinator.py:1276 GUARD_OFF -- killed by tests/features_model.py: R11-D12-no-indoor-lower-floor: two zones and a lower-floor sensor learn the ratio with an indoor entity, a list or not, and freeze not_confi
pinned   custom_components/heatpump_optimizer/coordinator.py:5247 GUARD_OFF -- killed by tests/features_model.py: R11-D12-TWOZONE-NO-LOWER-LEARNER: only two zones with no lower-floor sensor and an indoor entity carry the baseline's lower zone -- the inte
pinned   custom_components/heatpump_optimizer/dhw_charges.py:101 CLAMP_DROP -- killed by tests/features_model.py: the context's space draw is the step's demand clipped at 0, set only at a derate
pinned   custom_components/heatpump_optimizer/dhw_charges.py:141 CMP_BOUND -- killed by tests/features_model.py: a premium of 1e-9 or less is none
pinned   custom_components/heatpump_optimizer/duty_legs.py:392 GUARD_OFF -- killed by tests/plan_view.py: - next_slot_start does not follow the plan's own first slot: {('opens', True): '2026-01-15T00:15:00', ('opens', False): '2026-01-15T00:15:00
pinned   custom_components/heatpump_optimizer/duty_switch.py:801 GUARD_OFF -- killed by tests/features_actuation.py: a sweep pass on a tank below its start temperature serves hot water at once, past a 10-minute minimum hot-water leg the plan keeps for 0 min
pinned   custom_components/heatpump_optimizer/external_heat.py:295 GUARD_OFF -- killed by tests/features_inputs.py: D6-s1-88: joined tanks credit the pump's heat over a cycle five seconds past its interval at every interval, so it is no longer booked as fi
pinned   custom_components/heatpump_optimizer/fabric_learning.py:344 CMP_BOUND -- killed by tests/features_model.py: ... 191 samples are too few and 192 are enough, 1.99 K^2 within the hours too little and 2.0 enough
pinned   custom_components/heatpump_optimizer/fabric_learning.py:406 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/open_meteo.py:327 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/sysid.py:1191 GUARD_OFF -- killed by tests/features_model.py: a ramp that explains the whole path widens the interval by its 0.1; one whose fit has no finite cost adds nothing
pinned   custom_components/heatpump_optimizer/sysid.py:2785 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/thermal_model.py:870 BOOLOP -- killed by tests/block_duty.py: precondition: with no hysteresis the plan begins a charge on a tank at or above 51 degC; with a 4 K hysteresis no planned charge after step 
OPEN custom_components/heatpump_optimizer/dhw_planner.py:1455 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 26 
OPEN custom_components/heatpump_optimizer/fd_gradient.py:36 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 23 
OPEN custom_components/heatpump_optimizer/optimizer.py:747 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/zone_learning.py:62 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 28 

still running: custom_components/heatpump_optimizer/zone_learning.py:62 CMP_BOUND tests/features_model.py for 1 min; custom_components/heatpump_optimizer/fd_gradient.py:36 GUARD_OFF tests/validate.py for 0 min; custom_components/heatpump_optimizer/fd_gradient.py:36 GUARD_OFF tests/edge.py for 0 min; custom_components/heatpump_optimizer/fd_gradient.py:36 GUARD_OFF tests/backtest.py for 0 min
VERDICT: INCOMPLETE
