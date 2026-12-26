# RESULT: pinfast-dz-87b3510e-s3

head=87b3510eb6927ec748bb46a817869c41e98189b0
main=ab7f45c2ad693af71ac60614e56cfc76a5e91581
shard=3/6
state=partial
written=3
survivors=0

16 site(s): 3 killed, 13 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 30 min on 4 workers.

pinned   custom_components/heatpump_optimizer/coordinator.py:7879 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_solver.py:59 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_solver.py:433 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
OPEN custom_components/heatpump_optimizer/zone_solver.py:33 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/features_plan.py']; not run: 20 
OPEN custom_components/heatpump_optimizer/zone_solver.py:91 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/features_plan.py']; not run: 31 
OPEN custom_components/heatpump_optimizer/zone_solver.py:121 GUARD_OFF -- table's own verdict: killed by tests/features_cycle.py; crash: {'tests/features_cycle.py': "TypeError: unsupported operand type(s) for -: 'NoneType' and 'float'"}; time limit: none; cannot judge: ['tests/entities.py', 'tests/features_plan.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/zone_solver.py:134 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/features_plan.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/zone_solver.py:150 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/features_plan.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/zone_solver.py:186 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/features_plan.py']; not run: 31 
OPEN custom_components/heatpump_optimizer/zone_solver.py:186 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/features_plan.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/zone_solver.py:220 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/features_plan.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/zone_solver.py:239 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/features_plan.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/zone_solver.py:304 RETURN_DEL -- table's own verdict: killed by tests/features_model.py; crash: {'tests/features_model.py': 'IndexError: list index out of range'}; time limit: none; cannot judge: ['tests/entities.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/zone_solver.py:377 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/features_plan.py']; not run: 26 
OPEN custom_components/heatpump_optimizer/zone_solver.py:418 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/features_plan.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/zone_solver.py:454 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/features_plan.py']; not run: 33 
UNCHANGED RUN RED tests/features_dhw.py: small radiators that need 47.8 C water keep the rooms as warm under a hot-water limit of 40, 45 or 50 C as without one, to 0.1 kelvin-hours a day under the minimum of the same day solved without it an
UNCHANGED RUN RED tests/features_plan.py: a valve the plan may write holds a combi store for the peak where that is cheaper, no hot water missed either way  [([(283.1532126081919, 0.0), (251.4579927642852, 521598.30869574123)], False)]; nor i

still running: null tests/features_actuation.py for 1 min; custom_components/heatpump_optimizer/zone_solver.py:186 CLAMP_DROP tests/features_actuation.py for 1 min; custom_components/heatpump_optimizer/zone_solver.py:134 BOOLOP tests/features_actuation.py for 1 min; custom_components/heatpump_optimizer/zone_solver.py:150 GUARD_OFF tests/features_actuation.py for 0 min
VERDICT: INCOMPLETE
