# RESULT: pinfast-d-553583e7-zz2

head=553583e71d003bddf1037d011f6f9ae34596063e
main=4c8394524d74a8aa1228baface554ea3921ca99e
shard=2/2
state=partial
written=4
survivors=0

23 site(s): 4 killed, 19 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 28 min on 4 workers.

pinned   custom_components/heatpump_optimizer/sysid.py:455 GUARD_OFF -- killed by tests/features_model.py: a step is bounded by the hottest group: a light second group moves the peak though the first is heavy; null control, even groups
pinned   custom_components/heatpump_optimizer/sysid.py:1971 GUARD_OFF -- killed by tests/features_model.py: the fit is refused by name on several groups; a probe is not, and one group is fitted as one zone
pinned   custom_components/heatpump_optimizer/zone_solver.py:378 GUARD_OFF -- killed by tests/features_model.py: flat-price 1z valved (carnot=True): stored heat is credited near the COP it was charged at
pinned   custom_components/heatpump_optimizer/zone_solver.py:419 CLAMP_DROP -- killed by tests/features_model.py: the terminal cost prices less unstored heat once room heat lowers its settlement caps
OPEN custom_components/heatpump_optimizer/lockstep.py:71 GUARD_OFF -- table's own verdict: SKIP-TIMED-OUT; crash: none; time limit: ['tests/guard_pins.py']; cannot judge: ['tests/entities.py']; not run: 20 
OPEN custom_components/heatpump_optimizer/thermal_model.py:704 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/zone_solver.py:33 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 14 
OPEN custom_components/heatpump_optimizer/zone_solver.py:91 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/zone_solver.py:92 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/zone_solver.py:116 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/zone_solver.py:116 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/zone_solver.py:127 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/zone_solver.py:128 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/zone_solver.py:137 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/zone_solver.py:150 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 31 
OPEN custom_components/heatpump_optimizer/zone_solver.py:169 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/zone_solver.py:226 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/zone_solver.py:240 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/zone_solver.py:276 GUARD_OFF -- table's own verdict: killed by tests/features_inputs.py; crash: {'tests/features_inputs.py': 'homeassistant.exceptions.ConfigEntryNotReady: Error updating data; technical detail: tuple index out of range'}; time limit: none; cannot judge: ['tests/entities.py']; not run: 20 
OPEN custom_components/heatpump_optimizer/zone_solver.py:302 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 21 
OPEN custom_components/heatpump_optimizer/zone_solver.py:392 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/zone_solver.py:414 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 24 
OPEN custom_components/heatpump_optimizer/zone_solver.py:515 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 25 

still running: custom_components/heatpump_optimizer/zone_solver.py:414 GUARD_OFF tests/features_model.py for 2 min; custom_components/heatpump_optimizer/zone_solver.py:302 GUARD_OFF tests/backtest.py for 1 min; custom_components/heatpump_optimizer/zone_solver.py:276 GUARD_OFF tests/edge.py for 0 min; custom_components/heatpump_optimizer/zone_solver.py:515 GUARD_OFF tests/features_model.py for 0 min
VERDICT: INCOMPLETE
