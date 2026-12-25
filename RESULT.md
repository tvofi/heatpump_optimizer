# RESULT: pinfast-d-86a1a305-z3

head=86a1a3054b96dc21b381faa8eed9b2cb17489507
main=4c8394524d74a8aa1228baface554ea3921ca99e
shard=3/7
state=partial
written=2
survivors=0

21 site(s): 2 killed, 19 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 8 min on 4 workers.

pinned   custom_components/heatpump_optimizer/zone_solver.py:387 GUARD_OFF -- killed by tests/debug_collect.py: one committed solve records exactly one issued forecast with its source, step, staleness, length and the raw pre-transform weather; with no 
pinned   custom_components/heatpump_optimizer/zone_solver.py:525 GUARD_OFF -- killed by tests/debug_collect.py: one committed solve records exactly one issued forecast with its source, step, staleness, length and the raw pre-transform weather; with no 
OPEN custom_components/heatpump_optimizer/dhw_charges.py:372 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/dhw_charges.py:394 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/dhw_charges.py:430 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/lockstep.py:83 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/lockstep.py:193 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/lockstep.py:213 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/sysid.py:410 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/sysid.py:455 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/thermal_model.py:697 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/zone_solver.py:33 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 31 
OPEN custom_components/heatpump_optimizer/zone_solver.py:59 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/zone_solver.py:93 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/zone_solver.py:139 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/zone_solver.py:226 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/zone_solver.py:306 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/zone_solver.py:325 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/zone_solver.py:382 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/zone_solver.py:421 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/zone_solver.py:540 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
UNCHANGED RUN RED tests/features_inputs.py: combi recount (solve): the published fraction is heat_energy's rule over the space flux the last hot-water build was handed, the settled one, bitwise -- and that day's first round and its sign-flipped
UNCHANGED RUN RED tests/features_model.py: D2-s2-04 null: with no outlet entered the tank passes 55 C, bit for bit the walk of one it never reaches

still running: custom_components/heatpump_optimizer/dhw_charges.py:372 CLAMP_DROP tests/manual_plan.py for 0 min; custom_components/heatpump_optimizer/lockstep.py:83 GUARD_OFF tests/guard_pins.py for 0 min; custom_components/heatpump_optimizer/lockstep.py:193 GUARD_OFF tests/guard_pins.py for 0 min; custom_components/heatpump_optimizer/sysid.py:410 CLAMP_DROP tests/guard_pins.py for 0 min
VERDICT: INCOMPLETE
