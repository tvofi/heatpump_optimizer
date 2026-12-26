# RESULT: pinfast-dz-87b3510e-s2

head=87b3510eb6927ec748bb46a817869c41e98189b0
main=ab7f45c2ad693af71ac60614e56cfc76a5e91581
shard=2/6
state=partial
written=11
survivors=0

16 site(s): 11 killed, 5 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 84 min on 4 workers.

pinned   custom_components/heatpump_optimizer/coordinator.py:2516 CMP_BOUND -- killed by tests/features_actuation.py: a what-if's coldest figure is the coldest of the heated groups, never the unheated store, and without groups of both floors and the room
pinned   custom_components/heatpump_optimizer/coordinator.py:7879 CMP_BOUND -- killed by tests/guard_pins.py: R11-D3-PINS-actuation fd1cc23d room at the floor is not below it
pinned   custom_components/heatpump_optimizer/zone_solver.py:83 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_solver.py:161 GUARD_OFF -- killed by tests/features_actuation.py: a house without groups and one with three each have a floor for every heated zone, a standing loss and a cut-off threshold; with three group
pinned   custom_components/heatpump_optimizer/zone_solver.py:196 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_solver.py:211 GUARD_OFF -- killed by tests/features_actuation.py: a house without groups and one with three each have a floor for every heated zone, a standing loss and a cut-off threshold
pinned   custom_components/heatpump_optimizer/zone_solver.py:242 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_solver.py:306 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_solver.py:358 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_solver.py:393 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_solver.py:457 CLAMP_DROP -- killed by tests/backtest.py: storage pays where the spread is wide, beyond any arm asymmetry
OPEN custom_components/heatpump_optimizer/zone_solver.py:116 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/features_plan.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/zone_solver.py:116 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/features_plan.py']; not run: 30 
OPEN custom_components/heatpump_optimizer/zone_solver.py:139 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/features_plan.py']; not run: 28 
OPEN custom_components/heatpump_optimizer/zone_solver.py:152 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/features_plan.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/zone_solver.py:518 RETURN_DEL -- table's own verdict: killed by tests/features_model.py; crash: {'tests/features_model.py': 'ValueError: The truth value of an array with more than one element is ambiguous. Use a.any() or a.all()'}; time limit: none; cannot judge: ['tests/entities.py']; not run: 32 
UNCHANGED RUN RED tests/features_dhw.py: small radiators that need 47.8 C water keep the rooms as warm under a hot-water limit of 40, 45 or 50 C as without one, to 0.1 kelvin-hours a day under the minimum of the same day solved without it an
UNCHANGED RUN RED tests/features_plan.py: a valve the plan may write holds a combi store for the peak where that is cheaper, no hot water missed either way  [([(283.1532126081919, 0.0), (251.4579927642852, 521598.30869574123)], False)]; nor i

still running: custom_components/heatpump_optimizer/zone_solver.py:139 GUARD_OFF tests/boost_drift_replay.py for 4 min; custom_components/heatpump_optimizer/zone_solver.py:116 CLAMP_DROP tests/boost_drift_replay.py for 4 min; custom_components/heatpump_optimizer/zone_solver.py:152 GUARD_OFF tests/boost_drift_replay.py for 3 min; custom_components/heatpump_optimizer/zone_solver.py:116 CLAMP_DROP tests/optimality.py for 2 min
VERDICT: INCOMPLETE
