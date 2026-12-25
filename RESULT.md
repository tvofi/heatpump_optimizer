# RESULT: pinfast-c-5ea352d5-f3

head=5ea352d5243b89cec7eb167b090b9b2e8453c80e
main=459a8346896673f7eb0c73476d1fce1da76ff1b0
shard=3/7
state=partial
written=8
survivors=0

22 site(s): 9 killed, 13 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 2 min on 4 workers.

pinned   custom_components/heatpump_optimizer/coordinator.py:2687 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/dhw_charges.py:129 CMP_BOUND -- killed by tests/guard_pins.py: R11-D3-PINS-solver ddf46025 demand 1e-6 under the ceiling is not spare
pinned   custom_components/heatpump_optimizer/dhw_charges.py:192 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/dhw_planner.py:1597 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/fd_gradient.py:32 GUARD_OFF -- killed by tests/guard_pins.py: R11-D3-PINS-solver 1e3d6835 GIL yield between starts; R11-D3-PINS-solver b53efc64 first-ranked start wins a tie; R11-D3-PINS-solver 92e6a72a
pinned   custom_components/heatpump_optimizer/open_meteo.py:327 CMP_BOUND -- killed by tests/open_meteo.py: an attempt stamped ahead of the clock refreshes at once; null: age 0 waits, until the minimum interval
pinned   custom_components/heatpump_optimizer/open_meteo.py:327 CMP_BOUND -- killed by tests/open_meteo.py: an attempt stamped ahead of the clock refreshes at once; null: age 0 waits, until the minimum interval
pinned   custom_components/heatpump_optimizer/sysid.py:139 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/sysid.py:2784 BOOLOP -- killed by tests/guard_pins.py: R11-D3-PINS-fabric 104db258 mean price 1e-6 is not quiet; R11-D3-PINS-fabric 8daaf4fc 15 % spread is quiet; R11-D3-PINS-fabric 3cfe3977 1.0 
OPEN custom_components/heatpump_optimizer/away.py:466 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/coordinator.py:1296 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/coordinator.py:5247 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 27 
OPEN custom_components/heatpump_optimizer/coordinator.py:5247 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 27 
OPEN custom_components/heatpump_optimizer/duty_legs.py:85 RETURN_DEL -- table's own verdict: killed by tests/plan_view.py; crash: {'tests/plan_view.py': "TypeError: unsupported operand type(s) for &: 'bool' and 'NoneType'", 'tests/guard_pins.py': "TypeError: unsupported operand type(s) for &: 'bool' and 'NoneType'"}; time limit: none; cannot judge: ['tests/entities.py']; not run: 30 
OPEN custom_components/heatpump_optimizer/duty_switch.py:799 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/external_heat.py:295 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/external_heat.py:295 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/fabric_learning.py:346 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/fabric_learning.py:396 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/optimizer.py:745 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/sysid.py:1746 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 28 
OPEN custom_components/heatpump_optimizer/zone_learning.py:79 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 

still running: custom_components/heatpump_optimizer/external_heat.py:295 CMP_BOUND tests/features_inputs.py for 0 min; base tests/block_duty.py for 0 min; custom_components/heatpump_optimizer/external_heat.py:295 CMP_BOUND tests/features_inputs.py for 0 min; custom_components/heatpump_optimizer/away.py:466 CLAMP_DROP tests/features_actuation.py for 0 min
VERDICT: INCOMPLETE
