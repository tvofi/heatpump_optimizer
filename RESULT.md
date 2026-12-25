# RESULT: pinfast-d-08b1aaa7-o6

head=08b1aaa7bb02231ebb80d170d7d24c2d55de8c42
main=4c8394524d74a8aa1228baface554ea3921ca99e
shard=6/6
state=partial
written=13
survivors=0

22 site(s): 13 killed, 9 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 34 min on 4 workers.

pinned   custom_components/heatpump_optimizer/optimizer.py:405 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/optimizer.py:413 CLAMP_DROP -- killed by tests/features_model.py: the combi flux a published plan is scored on is derated at space + hot water, one and two zones; at derate 0 the level is not read
pinned   custom_components/heatpump_optimizer/optimizer.py:1112 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/optimizer.py:1772 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/optimizer.py:1986 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/optimizer.py:3674 GUARD_OFF -- killed by tests/guard_pins.py: R11-MUTPIN-optimizer a8295e2d zero buffer COP priced finitely
pinned   custom_components/heatpump_optimizer/optimizer.py:3695 CMP_BOUND -- killed by tests/guard_pins.py: R11-D3-PINS-solver ce686724 forced-on step at floor releases nothing; R11-D3-PINS-solver 8fd14c24 forced-off step near floor released; R11-D
pinned   custom_components/heatpump_optimizer/optimizer.py:5054 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/optimizer.py:5193 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/optimizer.py:5268 CMP_BOUND -- killed by tests/guard_pins.py: R11-D3-PINS-solver 00298af0 no hold step, no hold schedule; R11-D3-PINS-solver ad01ae06 flat prices, no hold schedule; R11-MUTPIN-optimizer 
pinned   custom_components/heatpump_optimizer/optimizer.py:5318 CMP_BOUND -- killed by tests/guard_pins.py: R11-D3-PINS-solver bbcded8a tightened-step count logged
pinned   custom_components/heatpump_optimizer/optimizer.py:6195 BOOLOP -- killed by tests/features_model.py: flat-price 1z valved: the settlement credits no fixed tank charge more than it cost (-10, 0, 7 C; 1, 2, 4 steps)
pinned   custom_components/heatpump_optimizer/published_plan.py:139 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
OPEN custom_components/heatpump_optimizer/optimizer.py:996 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 20 
OPEN custom_components/heatpump_optimizer/optimizer.py:1072 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 20 
OPEN custom_components/heatpump_optimizer/optimizer.py:1095 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 20 
OPEN custom_components/heatpump_optimizer/optimizer.py:2050 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 30 
OPEN custom_components/heatpump_optimizer/optimizer.py:2190 GUARD_OFF -- table's own verdict: killed by tests/features_model.py; crash: {'tests/features_model.py': 'IndexError: list index out of range', 'tests/features_inputs.py': 'IndexError: list index out of range', 'tests/features_dhw.py': 'IndexError: list index out of range'}; time limit: none; cannot judge: ['tests/entities.py']; not run: 30 
OPEN custom_components/heatpump_optimizer/optimizer.py:2208 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/optimizer.py:2909 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/optimizer.py:5902 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 31 
OPEN custom_components/heatpump_optimizer/published_plan.py:195 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 27 

still running: custom_components/heatpump_optimizer/optimizer.py:2909 GUARD_OFF tests/features_surface.py for 2 min; custom_components/heatpump_optimizer/optimizer.py:5902 GUARD_OFF tests/features_model.py for 1 min; custom_components/heatpump_optimizer/published_plan.py:195 CMP_BOUND tests/features_model.py for 0 min; custom_components/heatpump_optimizer/optimizer.py:2208 CMP_BOUND tests/features_inputs.py for 0 min
VERDICT: INCOMPLETE
