# RESULT: pinfast-d-08b1aaa7-o2

head=08b1aaa7bb02231ebb80d170d7d24c2d55de8c42
main=4c8394524d74a8aa1228baface554ea3921ca99e
shard=2/6
state=partial
written=12
survivors=0

23 site(s): 12 killed, 11 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 22 min on 4 workers.

pinned   custom_components/heatpump_optimizer/optimizer.py:414 RETURN_DEL -- killed by tests/features_model.py: the combi flux a published plan is scored on is derated at space + hot water, one and two zones; at derate 0 the level is not read
pinned   custom_components/heatpump_optimizer/optimizer.py:1109 BOOLOP -- killed by tests/guard_pins.py: R11-MUTPIN-optimizer d9b2b8a5 hold candidate 1e-9 better is not adopted
pinned   custom_components/heatpump_optimizer/optimizer.py:1336 GUARD_OFF -- killed by tests/features_model.py: the reference thermostat buys a buffer's loss above its room only: half a kelvin up costs 0.5 UA, below it nothing
pinned   custom_components/heatpump_optimizer/optimizer.py:1835 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/optimizer.py:2050 GUARD_OFF -- killed by tests/features_model.py: the combi flux a published plan is scored on is derated at space + hot water, one and two zones; at derate 0 the level is not read
pinned   custom_components/heatpump_optimizer/optimizer.py:2078 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/optimizer.py:3422 BOOLOP -- killed by tests/features_model.py: the horizon's room heat is padded with zero rows to the horizon, cut to it, however many its columns; None when all-zero or not a table
pinned   custom_components/heatpump_optimizer/optimizer.py:3587 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/optimizer.py:3697 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/optimizer.py:5598 GUARD_OFF -- killed by tests/guard_pins.py: R11-D3-PINS-solver 68ef00f4 manual plan repaired at most three rounds; R11-D3-PINS-solver both solve paths commit every end; R11-D3-PINS-sol
pinned   custom_components/heatpump_optimizer/optimizer.py:5773 CMP_BOUND -- killed by tests/guard_pins.py: R11-MUTPIN-optimizer 45535842 1e-6 kW surplus publishes no series
pinned   custom_components/heatpump_optimizer/published_plan.py:101 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
OPEN custom_components/heatpump_optimizer/optimizer.py:397 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 23 
OPEN custom_components/heatpump_optimizer/optimizer.py:994 GUARD_OFF -- table's own verdict: killed by tests/features_model.py; crash: {'tests/features_model.py': "KeyError: 'lower_floor_temperature'", 'tests/features_actuation.py': "KeyError: 'lower_floor_temperature'", 'tests/validate.py': "KeyError: 'lower_floor_temperature'", 'tests/features_dhw.py': "KeyError: 'lower_floor_temperature'"}; time limit: none; cannot judge: ['tests/entities.py']; not run: 22 
OPEN custom_components/heatpump_optimizer/optimizer.py:1353 CONST -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 24 
OPEN custom_components/heatpump_optimizer/optimizer.py:1966 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 30 
OPEN custom_components/heatpump_optimizer/optimizer.py:2193 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/optimizer.py:3712 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 31 
OPEN custom_components/heatpump_optimizer/optimizer.py:3857 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 31 
OPEN custom_components/heatpump_optimizer/optimizer.py:5890 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/optimizer.py:6184 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 31 
OPEN custom_components/heatpump_optimizer/optimizer.py:6421 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 31 
OPEN custom_components/heatpump_optimizer/published_plan.py:127 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 28 

still running: custom_components/heatpump_optimizer/optimizer.py:1353 CONST tests/features_dhw.py for 1 min; custom_components/heatpump_optimizer/optimizer.py:3712 GUARD_OFF tests/features_model.py for 1 min; custom_components/heatpump_optimizer/optimizer.py:3857 BOOLOP tests/features_model.py for 0 min; custom_components/heatpump_optimizer/optimizer.py:994 GUARD_OFF tests/edge.py for 0 min
VERDICT: INCOMPLETE
