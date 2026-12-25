# RESULT: pinfast-c-5ea352d5-f6

head=5ea352d5243b89cec7eb167b090b9b2e8453c80e
main=459a8346896673f7eb0c73476d1fce1da76ff1b0
shard=6/7
state=partial
written=2
survivors=0

21 site(s): 3 killed, 18 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 1 min on 4 workers.

pinned   custom_components/heatpump_optimizer/coordinator.py:9327 CLAMP_DROP -- killed by tests/guard_pins.py: R11-MUTPIN-coordinator 278a1cc1 the next-room read floors the step at 1 min; R11-MUTPIN-coordinator 30397d3b a short trajectory reads its la
pinned   custom_components/heatpump_optimizer/coordinator.py:9327 CLAMP_DROP -- killed by tests/guard_pins.py: R11-MUTPIN-coordinator 278a1cc1 the next-room read floors the step at 1 min
pinned   custom_components/heatpump_optimizer/optimizer.py:4333 BOOLOP -- killed by tests/guard_pins.py: R11-D3-PINS-solver 3652dbb5 space at headroom tolerance edge is pinned
OPEN custom_components/heatpump_optimizer/config_flow.py:785 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 21 
OPEN custom_components/heatpump_optimizer/coordinator.py:1097 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/coordinator.py:1289 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/dhw_charges.py:128 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/dhw_charges.py:161 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/duty_legs.py:415 CONST -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 26 
OPEN custom_components/heatpump_optimizer/duty_switch.py:760 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/early_cutoff.py:213 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/fabric_learning.py:96 CONST -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/fabric_learning.py:109 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/fabric_learning.py:351 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/flow_lift.py:193 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/flow_lift.py:193 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/published_plan.py:309 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/sysid.py:1641 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/sysid.py:1686 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/thermal_model.py:2543 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/zone_learning.py:62 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 

still running: custom_components/heatpump_optimizer/dhw_charges.py:128 CLAMP_DROP tests/manual_plan.py for 0 min; custom_components/heatpump_optimizer/dhw_charges.py:161 CLAMP_DROP tests/manual_plan.py for 0 min; custom_components/heatpump_optimizer/duty_legs.py:415 CONST tests/block_duty.py for 0 min; custom_components/heatpump_optimizer/fabric_learning.py:351 RETURN_DEL tests/typing_ruler.py for 0 min
VERDICT: INCOMPLETE
