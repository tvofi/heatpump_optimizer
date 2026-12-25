# RESULT: pinfast-d-08b1aaa7-o4

head=08b1aaa7bb02231ebb80d170d7d24c2d55de8c42
main=4c8394524d74a8aa1228baface554ea3921ca99e
shard=4/6
state=partial
written=11
survivors=0

23 site(s): 11 killed, 12 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 44 min on 4 workers.

pinned   custom_components/heatpump_optimizer/optimizer.py:899 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/optimizer.py:1139 GUARD_OFF -- killed by tests/guard_pins.py: R11-MUTPIN-optimizer d9b2b8a5 hold candidate 1e-9 better is not adopted
pinned   custom_components/heatpump_optimizer/optimizer.py:1303 GUARD_OFF -- killed by tests/features_model.py: two-floor held state: steady where one circuit is capped or idle
pinned   custom_components/heatpump_optimizer/optimizer.py:1748 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/optimizer.py:3422 CMP_BOUND -- killed by tests/features_model.py: the horizon's room heat is padded with zero rows to the horizon, cut to it, however many its columns; None when all-zero or not a table
pinned   custom_components/heatpump_optimizer/optimizer.py:3638 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/optimizer.py:3859 GUARD_OFF -- killed by tests/features_model.py: flat-price 2z unvalved: a warmer start still held at the end is not debited
pinned   custom_components/heatpump_optimizer/optimizer.py:5023 GUARD_OFF -- killed by tests/guard_pins.py: R11-D3-PINS-solver 68ef00f4 manual plan repaired at most three rounds; R11-D3-PINS-solver c40e66fc charge ceiling floored at the flow refere
pinned   custom_components/heatpump_optimizer/optimizer.py:5384 CMP_BOUND -- killed by tests/guard_pins.py: R11-MUTPIN-optimizer 60d71c27 short floors hold their last
pinned   custom_components/heatpump_optimizer/published_plan.py:137 GUARD_OFF -- killed by tests/features_model.py: hybrid sensor and plan chart price a step's pump heat at one COP, so they name the same cheaper source on a step where the derate flips it (
pinned   custom_components/heatpump_optimizer/published_plan.py:164 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
OPEN custom_components/heatpump_optimizer/optimizer.py:312 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 23 
OPEN custom_components/heatpump_optimizer/optimizer.py:996 BOOLOP -- table's own verdict: killed by tests/features_model.py; crash: {'tests/features_model.py': "TypeError AT THE MUTATED LINE, to be read: TypeError: object of type 'NoneType' has no len()"}; time limit: none; cannot judge: ['tests/entities.py']; not run: 20 
OPEN custom_components/heatpump_optimizer/optimizer.py:1109 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 20 
OPEN custom_components/heatpump_optimizer/optimizer.py:1119 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 20 
OPEN custom_components/heatpump_optimizer/optimizer.py:1905 CONST -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 14 
OPEN custom_components/heatpump_optimizer/optimizer.py:1967 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 30 
OPEN custom_components/heatpump_optimizer/optimizer.py:2065 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 23 
OPEN custom_components/heatpump_optimizer/optimizer.py:2181 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 30 
OPEN custom_components/heatpump_optimizer/optimizer.py:5881 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 28 
OPEN custom_components/heatpump_optimizer/optimizer.py:6188 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 30 
OPEN custom_components/heatpump_optimizer/optimizer.py:6427 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 31 
OPEN custom_components/heatpump_optimizer/published_plan.py:195 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 27 

still running: custom_components/heatpump_optimizer/optimizer.py:6427 GUARD_OFF tests/features_model.py for 2 min; custom_components/heatpump_optimizer/optimizer.py:6188 GUARD_OFF tests/features_surface.py for 1 min; custom_components/heatpump_optimizer/published_plan.py:195 CLAMP_DROP tests/features_model.py for 0 min; custom_components/heatpump_optimizer/optimizer.py:5881 GUARD_OFF tests/validate.py for 0 min
VERDICT: INCOMPLETE
