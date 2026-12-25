# RESULT: pinfast-d-553583e7-zz1

head=553583e71d003bddf1037d011f6f9ae34596063e
main=4c8394524d74a8aa1228baface554ea3921ca99e
shard=1/2
state=partial
written=4
survivors=0

23 site(s): 4 killed, 19 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 16 min on 4 workers.

pinned   custom_components/heatpump_optimizer/sysid.py:293 GUARD_OFF -- killed by tests/features_model.py: the state an experiment starts from stands still under its own hold heat, for 1 to 8 uneven groups, with and without a valve
pinned   custom_components/heatpump_optimizer/sysid.py:455 BOOLOP -- killed by tests/features_model.py: ... and a house of one group is sized as the one zone it is
pinned   custom_components/heatpump_optimizer/sysid.py:1971 BOOLOP -- killed by tests/features_model.py: the fit is refused by name on several groups; a probe is not, and one group is fitted as one zone
pinned   custom_components/heatpump_optimizer/zone_solver.py:418 GUARD_OFF -- killed by tests/features_model.py: the terminal cost prices less unstored heat once room heat lowers its settlement caps
OPEN custom_components/heatpump_optimizer/lockstep.py:32 CONST -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 17 
OPEN custom_components/heatpump_optimizer/thermal_model.py:695 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/zone_solver.py:90 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/zone_solver.py:93 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/zone_solver.py:125 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/zone_solver.py:132 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/zone_solver.py:134 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/zone_solver.py:139 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/zone_solver.py:164 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/zone_solver.py:170 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/zone_solver.py:220 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/zone_solver.py:239 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/zone_solver.py:241 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/zone_solver.py:304 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/zone_solver.py:455 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/zone_solver.py:485 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 25 
OPEN custom_components/heatpump_optimizer/zone_solver.py:485 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 25 
OPEN custom_components/heatpump_optimizer/zone_solver.py:503 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 25 
OPEN custom_components/heatpump_optimizer/zone_solver.py:519 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 33 

still running: custom_components/heatpump_optimizer/thermal_model.py:695 BOOLOP tests/features_model.py for 1 min; custom_components/heatpump_optimizer/lockstep.py:32 CONST tests/validate.py for 0 min; custom_components/heatpump_optimizer/zone_solver.py:455 GUARD_OFF tests/features_model.py for 0 min; custom_components/heatpump_optimizer/zone_solver.py:485 CLAMP_DROP tests/features_model.py for 0 min
VERDICT: INCOMPLETE
