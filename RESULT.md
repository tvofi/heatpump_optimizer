# RESULT: pinfast-d-553583e7-zz3

head=553583e71d003bddf1037d011f6f9ae34596063e
main=4c8394524d74a8aa1228baface554ea3921ca99e
shard=1/1
state=partial
written=9
survivors=0

19 site(s): 10 killed, 9 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 19 min on 4 workers.

pinned   custom_components/heatpump_optimizer/lockstep.py:123 GUARD_OFF -- killed by tests/guard_pins.py: R11-D3-PINS-solver 1e3d6835 GIL yield between starts
pinned   custom_components/heatpump_optimizer/lockstep.py:162 GUARD_OFF -- killed by tests/guard_pins.py: R11-D3-PINS-solver runs side by side leave no thread behind
pinned   custom_components/heatpump_optimizer/lockstep.py:180 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/thermal_model.py:632 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/thermal_model.py:705 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_solver.py:165 GUARD_OFF -- killed by tests/features_actuation.py: a house without groups and one with three each have a floor for every heated zone, a standing loss and a cut-off threshold
pinned   custom_components/heatpump_optimizer/zone_solver.py:312 GUARD_OFF -- killed by tests/features_model.py: two zones: upper-only room heat leaves the slab settlement cap where None leaves it; lower or both lower it
pinned   custom_components/heatpump_optimizer/zone_solver.py:420 CLAMP_DROP -- killed by tests/features_inputs.py: combi recount (solve): the published fraction is heat_energy's rule over the space flux the shipped plan's last hot-water build was handed, 
pinned   custom_components/heatpump_optimizer/zone_solver.py:500 CLAMP_DROP -- killed by tests/features_model.py: flat-price 1z unvalved (winter): savings ≈ 0 and accounting closes
pinned   custom_components/heatpump_optimizer/zone_solver.py:520 RETURN_DEL -- killed by tests/debug_collect.py: one committed solve records exactly one issued forecast with its source, step, staleness, length and the raw pre-transform weather; with no 
OPEN custom_components/heatpump_optimizer/sysid.py:232 GUARD_OFF -- table's own verdict: killed by tests/features_model.py; crash: {'tests/features_model.py': "TypeError: 'NoneType' object is not iterable"}; time limit: none; cannot judge: ['tests/entities.py']; not run: 26 
OPEN custom_components/heatpump_optimizer/zone_solver.py:133 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/zone_solver.py:134 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/zone_solver.py:152 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/zone_solver.py:186 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/zone_solver.py:186 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/zone_solver.py:239 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/zone_solver.py:420 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 23 
OPEN custom_components/heatpump_optimizer/zone_solver.py:458 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 32 

still running: custom_components/heatpump_optimizer/zone_solver.py:458 CLAMP_DROP tests/features_model.py for 2 min; custom_components/heatpump_optimizer/zone_solver.py:458 CLAMP_DROP tests/features_dhw.py for 1 min; custom_components/heatpump_optimizer/zone_solver.py:420 CLAMP_DROP tests/finite_boundary.py for 1 min; custom_components/heatpump_optimizer/zone_solver.py:420 CLAMP_DROP tests/features_dhw.py for 0 min
VERDICT: INCOMPLETE
