# RESULT: pinfast-d-553583e7-zz3

head=553583e71d003bddf1037d011f6f9ae34596063e
main=4c8394524d74a8aa1228baface554ea3921ca99e
shard=1/1
state=partial
written=6
survivors=0

19 site(s): 6 killed, 13 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 8 min on 4 workers.

pinned   custom_components/heatpump_optimizer/lockstep.py:123 GUARD_OFF -- killed by tests/guard_pins.py: R11-D3-PINS-solver 1e3d6835 GIL yield between starts
pinned   custom_components/heatpump_optimizer/lockstep.py:162 GUARD_OFF -- killed by tests/guard_pins.py: R11-D3-PINS-solver runs side by side leave no thread behind
pinned   custom_components/heatpump_optimizer/lockstep.py:180 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/thermal_model.py:632 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/thermal_model.py:705 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_solver.py:520 RETURN_DEL -- killed by tests/debug_collect.py: one committed solve records exactly one issued forecast with its source, step, staleness, length and the raw pre-transform weather; with no 
OPEN custom_components/heatpump_optimizer/sysid.py:232 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 28 
OPEN custom_components/heatpump_optimizer/zone_solver.py:133 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/zone_solver.py:134 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/zone_solver.py:152 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/zone_solver.py:165 GUARD_OFF -- table's own verdict: killed by tests/features_cycle.py; crash: {'tests/features_cycle.py': "TypeError: unsupported operand type(s) for -: 'NoneType' and 'float'"}; time limit: none; cannot judge: ['tests/entities.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/zone_solver.py:186 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/zone_solver.py:186 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/zone_solver.py:239 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/zone_solver.py:312 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/zone_solver.py:420 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 27 
OPEN custom_components/heatpump_optimizer/zone_solver.py:420 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 27 
OPEN custom_components/heatpump_optimizer/zone_solver.py:458 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/zone_solver.py:500 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 

still running: custom_components/heatpump_optimizer/zone_solver.py:500 CLAMP_DROP tests/config_flow_steps.py for 0 min; custom_components/heatpump_optimizer/sysid.py:232 GUARD_OFF tests/features_actuation.py for 0 min; custom_components/heatpump_optimizer/zone_solver.py:134 GUARD_OFF tests/features_actuation.py for 0 min; custom_components/heatpump_optimizer/zone_solver.py:165 GUARD_OFF tests/features_actuation.py for 0 min
VERDICT: INCOMPLETE
