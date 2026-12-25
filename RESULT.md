# RESULT: pinfast-d-08b1aaa7-o5

head=08b1aaa7bb02231ebb80d170d7d24c2d55de8c42
main=4c8394524d74a8aa1228baface554ea3921ca99e
shard=5/6
state=partial
written=11
survivors=0

23 site(s): 12 killed, 11 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 28 min on 4 workers.

pinned   custom_components/heatpump_optimizer/optimizer.py:1109 GUARD_OFF -- killed by tests/features_inputs.py: combi recount (solve): the published fraction is heat_energy's rule over the space flux the shipped plan's last hot-water build was handed, 
pinned   custom_components/heatpump_optimizer/optimizer.py:1305 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/optimizer.py:2067 RETURN_DEL -- killed by tests/guard_pins.py: R11-D3-PINS-solver deb28126 0.1 kW steps not logged active; R11-D3-PINS-solver 4e5a67b9 0.1 kW steps not planned heating hours; R11-D3-PINS-
pinned   custom_components/heatpump_optimizer/optimizer.py:2211 CLAMP_DROP -- killed by tests/features_dhw.py: a combi store's plan that fills the store to its limit pays for no heat the full store refuses; the heat a full combi store refuses comes of
pinned   custom_components/heatpump_optimizer/optimizer.py:2211 CLAMP_DROP -- killed by tests/features_dhw.py: small radiators that need 47.8 C water keep the rooms as warm under a hot-water limit of 40, 45 or 50 C as without one (0.37, 0.26 and 0.10 
pinned   custom_components/heatpump_optimizer/optimizer.py:3682 CLAMP_DROP -- killed by tests/guard_pins.py: R11-MUTPIN-optimizer 1a5e5be6 zero house COP priced finitely
pinned   custom_components/heatpump_optimizer/optimizer.py:3857 GUARD_OFF -- killed by tests/features_model.py: flat-price 2z unvalved: a warmer start still held at the end is not debited
pinned   custom_components/heatpump_optimizer/optimizer.py:5025 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/optimizer.py:5044 GUARD_OFF -- killed by tests/guard_pins.py: R11-D3-PINS-solver 68ef00f4 manual plan repaired at most three rounds; R11-D3-PINS-solver both solve paths commit every end; R11-D3-PINS-sol
pinned   custom_components/heatpump_optimizer/optimizer.py:5305 CMP_BOUND -- killed by tests/guard_pins.py: R11-D3-PINS-solver 56de38e4 1e-9 kW refusal not tightened
pinned   custom_components/heatpump_optimizer/published_plan.py:96 GUARD_OFF -- killed by tests/guard_pins.py: R11-SEAM-cycle-reporting-p2 3304e65b zero-step result publishes empty plans
pinned   custom_components/heatpump_optimizer/published_plan.py:207 CLAMP_DROP -- killed by tests/guard_pins.py: R11-D3-PINS-solver a66e1077 required now is the ready level in a window; R11-MUTPIN-optimizer 8d062eb9 demand window requires the ready targ
OPEN custom_components/heatpump_optimizer/optimizer.py:314 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/optimizer.py:908 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 20 
OPEN custom_components/heatpump_optimizer/optimizer.py:996 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 20 
OPEN custom_components/heatpump_optimizer/optimizer.py:1122 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 20 
OPEN custom_components/heatpump_optimizer/optimizer.py:1764 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/optimizer.py:1969 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 30 
OPEN custom_components/heatpump_optimizer/optimizer.py:2196 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/optimizer.py:3422 GUARD_OFF -- table's own verdict: killed by tests/features_model.py; crash: {'tests/features_model.py': "AttributeError: 'NoneType' object has no attribute 'tolist'"}; time limit: none; cannot judge: ['tests/entities.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/optimizer.py:5507 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 31 
OPEN custom_components/heatpump_optimizer/optimizer.py:5888 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 31 
OPEN custom_components/heatpump_optimizer/optimizer.py:6195 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 31 

still running: custom_components/heatpump_optimizer/optimizer.py:5507 GUARD_OFF tests/features_model.py for 3 min; custom_components/heatpump_optimizer/optimizer.py:5888 GUARD_OFF tests/features_model.py for 2 min; custom_components/heatpump_optimizer/optimizer.py:6195 GUARD_OFF tests/features_model.py for 2 min; custom_components/heatpump_optimizer/optimizer.py:3422 GUARD_OFF tests/features_surface.py for 0 min
VERDICT: INCOMPLETE
