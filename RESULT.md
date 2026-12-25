# RESULT: pinfast-c-5ea352d5-f3

head=5ea352d5243b89cec7eb167b090b9b2e8453c80e
main=459a8346896673f7eb0c73476d1fce1da76ff1b0
shard=3/7
state=partial
written=14
survivors=0

22 site(s): 16 killed, 6 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 8 min on 4 workers.

pinned   custom_components/heatpump_optimizer/away.py:466 CLAMP_DROP -- killed by tests/features_actuation.py: a return the plan cannot see, or that has passed, keeps one band; hot water returns with recovery
pinned   custom_components/heatpump_optimizer/coordinator.py:1296 GUARD_OFF -- killed by tests/features_model.py: R11-D12-no-indoor-lower-floor: two zones and a lower-floor sensor learn the ratio with an indoor entity, a list or not, and freeze not_confi
pinned   custom_components/heatpump_optimizer/coordinator.py:2687 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/dhw_charges.py:129 CMP_BOUND -- killed by tests/guard_pins.py: R11-D3-PINS-solver ddf46025 demand 1e-6 under the ceiling is not spare
pinned   custom_components/heatpump_optimizer/dhw_charges.py:192 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/dhw_planner.py:1597 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/duty_legs.py:85 RETURN_DEL -- killed by tests/block_duty.py: precondition: with no hysteresis the plan begins a charge on a tank at or above 51 degC; with a 4 K hysteresis no planned charge after step 
pinned   custom_components/heatpump_optimizer/duty_switch.py:799 GUARD_OFF -- killed by tests/features_actuation.py: a sweep night on a tank below its start temperature serves hot water on every pass: no level is held and no row kept, the passes are still t
pinned   custom_components/heatpump_optimizer/external_heat.py:295 CMP_BOUND -- killed by tests/features_inputs.py: wood provenance: account_provenance credits the coupling over an interval within one hour, the hour itself inside; an anchor at the same ins
pinned   custom_components/heatpump_optimizer/external_heat.py:295 CMP_BOUND -- killed by tests/features_inputs.py: wood provenance: account_provenance credits the coupling over an interval within one hour, the hour itself inside; an anchor at the same ins
pinned   custom_components/heatpump_optimizer/fd_gradient.py:32 GUARD_OFF -- killed by tests/guard_pins.py: R11-D3-PINS-solver 1e3d6835 GIL yield between starts; R11-D3-PINS-solver b53efc64 first-ranked start wins a tie; R11-D3-PINS-solver 92e6a72a
pinned   custom_components/heatpump_optimizer/open_meteo.py:327 CMP_BOUND -- killed by tests/open_meteo.py: an attempt stamped ahead of the clock refreshes at once; null: age 0 waits, until the minimum interval
pinned   custom_components/heatpump_optimizer/open_meteo.py:327 CMP_BOUND -- killed by tests/open_meteo.py: an attempt stamped ahead of the clock refreshes at once; null: age 0 waits, until the minimum interval
pinned   custom_components/heatpump_optimizer/sysid.py:139 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/sysid.py:1746 RETURN_DEL -- killed by tests/features_actuation.py: [CE] 2's precondition: a probe-first arm that cannot learn the top hands the next press to the fit -- on a flat price the armed probe stands
pinned   custom_components/heatpump_optimizer/sysid.py:2784 BOOLOP -- killed by tests/guard_pins.py: R11-D3-PINS-fabric 104db258 mean price 1e-6 is not quiet; R11-D3-PINS-fabric 8daaf4fc 15 % spread is quiet; R11-D3-PINS-fabric 3cfe3977 1.0 
OPEN custom_components/heatpump_optimizer/coordinator.py:5247 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 25 
OPEN custom_components/heatpump_optimizer/coordinator.py:5247 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 25 
OPEN custom_components/heatpump_optimizer/fabric_learning.py:346 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/fabric_learning.py:396 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/optimizer.py:745 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/zone_learning.py:79 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 

still running: base tests/features_model.py for 3 min; custom_components/heatpump_optimizer/coordinator.py:5247 CMP_BOUND tests/features_model.py for 2 min; custom_components/heatpump_optimizer/coordinator.py:5247 CMP_BOUND tests/features_model.py for 2 min; custom_components/heatpump_optimizer/fabric_learning.py:396 GUARD_OFF tests/features_model.py for 0 min
VERDICT: INCOMPLETE
