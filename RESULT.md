# RESULT: pinfast-c-5ea352d5-f5

head=5ea352d5243b89cec7eb167b090b9b2e8453c80e
main=459a8346896673f7eb0c73476d1fce1da76ff1b0
shard=5/7
state=partial
written=14
survivors=0

22 site(s): 16 killed, 6 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 8 min on 4 workers.

pinned   custom_components/heatpump_optimizer/config_flow.py:785 CMP_BOUND -- killed by tests/config_flow_steps.py: a step-0 field widens to exactly the value; float noise below a grid point widens to that point (D14-s1-01)
pinned   custom_components/heatpump_optimizer/coordinator.py:1181 CMP_BOUND -- killed by tests/features_model.py: ... nine minutes and 1.5 h themselves are samples, a zero-length gap replays nothing
pinned   custom_components/heatpump_optimizer/coordinator.py:1181 CMP_BOUND -- killed by tests/features_model.py: ... nine minutes and 1.5 h themselves are samples, a zero-length gap replays nothing
pinned   custom_components/heatpump_optimizer/coordinator.py:1269 GUARD_OFF -- killed by tests/features_model.py: R11-D12-no-indoor-lower-floor: two zones and a lower-floor sensor learn the ratio with an indoor entity, a list or not, and freeze not_confi
pinned   custom_components/heatpump_optimizer/dhw_charges.py:99 GUARD_OFF -- killed by tests/guard_pins.py: R11-D3-PINS-solver b25e80c5 off-pinned DHW energy re-bought; R11-D3-PINS-solver cd7bc939 off-pin block reaches the planners; R11-D3-PINS-sol
pinned   custom_components/heatpump_optimizer/dhw_charges.py:141 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/dhw_planner.py:1456 CMP_BOUND -- killed by tests/guard_pins.py: R11-D3-PINS-solver b1074e70 refill window is local; R11-D3-PINS-solver a1bf87cc refill window spans 6 h; R11-D3-PINS-solver ddf46025 demand 
pinned   custom_components/heatpump_optimizer/duty_legs.py:400 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/duty_switch.py:734 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/fabric_learning.py:308 CONST -- killed by tests/features_model.py: ... in calm weather (2 K spread) too, on 0.1 degC readings and on 0.1 degC white noise, within the accepted 0.15 and under 0.05 (+0.58 for t
pinned   custom_components/heatpump_optimizer/fabric_learning.py:314 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/fabric_learning.py:348 GUARD_OFF -- killed by tests/features_model.py: ... 191 samples are too few and 192 are enough, 1.99 K^2 within the hours too little and 2.0 enough
pinned   custom_components/heatpump_optimizer/fd_gradient.py:43 RETURN_DEL -- killed by tests/guard_pins.py: R11-D3-PINS-solver the cheapest end with its starts priced ships; R11-D3-PINS-solver both solve paths commit every end
pinned   custom_components/heatpump_optimizer/open_meteo.py:203 CMP_BOUND -- killed by tests/open_meteo.py: parses an hourly block; times are timezone aware UTC
pinned   custom_components/heatpump_optimizer/open_meteo.py:203 CMP_BOUND -- killed by tests/open_meteo.py: a boolean sample is no irradiance (D1-s3-84); null: numeric text and numbers are kept, a null and NaN are not, and the plausible maximum is 
pinned   custom_components/heatpump_optimizer/sysid.py:1732 CLAMP_DROP -- killed by tests/features_actuation.py: a sweep's level index is clamped at both ends of its run: a pass at or minutes into the step, before the first boundary, holds the first lev
OPEN custom_components/heatpump_optimizer/coordinator.py:8192 GUARD_OFF -- table's own verdict: killed by tests/features_model.py; crash: {'tests/features_model.py': "NameError: name 'reading' is not defined"}; time limit: none; cannot judge: ['tests/entities.py']; not run: 28 
OPEN custom_components/heatpump_optimizer/published_plan.py:27 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 15 
OPEN custom_components/heatpump_optimizer/sysid.py:1691 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 28 
OPEN custom_components/heatpump_optimizer/thermal_model.py:2542 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/thermal_model.py:2542 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/zone_learning.py:60 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 28 

still running: custom_components/heatpump_optimizer/published_plan.py:27 GUARD_OFF tests/features_model.py for 2 min; custom_components/heatpump_optimizer/sysid.py:1691 CLAMP_DROP tests/features_model.py for 1 min; custom_components/heatpump_optimizer/thermal_model.py:2542 CLAMP_DROP tests/features_model.py for 0 min; custom_components/heatpump_optimizer/thermal_model.py:2542 CLAMP_DROP tests/features_model.py for 0 min
VERDICT: INCOMPLETE
