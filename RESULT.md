# RESULT: pinfast-d-08b1aaa7-o1

head=08b1aaa7bb02231ebb80d170d7d24c2d55de8c42
main=4c8394524d74a8aa1228baface554ea3921ca99e
shard=1/6
state=partial
written=11
survivors=0

23 site(s): 11 killed, 12 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 24 min on 4 workers.

pinned   custom_components/heatpump_optimizer/optimizer.py:411 GUARD_OFF -- killed by tests/guard_pins.py: R11-D3-PINS-solver 68ef00f4 manual plan repaired at most three rounds; R11-D3-PINS-solver both solve paths commit every end; R11-D3-PINS-sol
pinned   custom_components/heatpump_optimizer/optimizer.py:1126 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/optimizer.py:1842 GUARD_OFF -- killed by tests/guard_pins.py: R11-D3-PINS-solver 92e6a72a all solves failed raises
pinned   custom_components/heatpump_optimizer/optimizer.py:1956 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/optimizer.py:2197 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/optimizer.py:2212 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/optimizer.py:2898 GUARD_OFF -- killed by tests/features_model.py: R11-D12-no-indoor-learners row 11: at rooms partial no room lead promise is filed; an indoor install, a no-list install and a whole list fil
pinned   custom_components/heatpump_optimizer/optimizer.py:3683 RETURN_DEL -- killed by tests/guard_pins.py: R11-MUTPIN-optimizer a8295e2d zero buffer COP priced finitely
pinned   custom_components/heatpump_optimizer/optimizer.py:5128 CLAMP_DROP -- killed by tests/guard_pins.py: R11-D3-mutant-survivors dd84d80c an empty floor-bound set breaches by 0
pinned   custom_components/heatpump_optimizer/published_plan.py:100 BOOLOP -- killed by tests/guard_pins.py: R11-SEAM-cycle-reporting-p2 4498461f valve hold schedule in the space plan
pinned   custom_components/heatpump_optimizer/published_plan.py:191 CMP_BOUND -- killed by tests/guard_pins.py: R11-D3-PINS-solver 4e5a67b9 0.1 kW steps not planned heating hours; R11-D3-PINS-solver ed5e3ec5 0.1 kW steps count no pre-heat; R11-MUTPIN-o
OPEN custom_components/heatpump_optimizer/optimizer.py:999 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 20 
OPEN custom_components/heatpump_optimizer/optimizer.py:1355 CONST -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 14 
OPEN custom_components/heatpump_optimizer/optimizer.py:1986 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/optimizer.py:2050 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 30 
OPEN custom_components/heatpump_optimizer/optimizer.py:2188 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 30 
OPEN custom_components/heatpump_optimizer/optimizer.py:3584 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 27 
OPEN custom_components/heatpump_optimizer/optimizer.py:3695 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 30 
OPEN custom_components/heatpump_optimizer/optimizer.py:4133 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 30 
OPEN custom_components/heatpump_optimizer/optimizer.py:4181 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 30 
OPEN custom_components/heatpump_optimizer/optimizer.py:5268 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/optimizer.py:6197 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/optimizer.py:6332 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 31 

still running: custom_components/heatpump_optimizer/optimizer.py:4133 GUARD_OFF tests/features_surface.py for 2 min; custom_components/heatpump_optimizer/optimizer.py:4181 GUARD_OFF tests/features_surface.py for 1 min; custom_components/heatpump_optimizer/optimizer.py:6197 GUARD_OFF tests/features_model.py for 0 min; custom_components/heatpump_optimizer/optimizer.py:3584 GUARD_OFF tests/features_inputs.py for 0 min
VERDICT: INCOMPLETE
