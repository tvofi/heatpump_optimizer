# RESULT: pinfast-b-dbf2bd90-t9

head=dbf2bd908aeb5ab9f3774f41d580150909cf2c86
main=4230235afbe0edc4e69dd97d00a50e8d09b10683
shard=9/12
state=partial
written=7
survivors=0

16 site(s): 7 killed, 9 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 2 min on 4 workers.

pinned   custom_components/heatpump_optimizer/config_flow.py:906 BOOLOP -- killed by tests/typing_ruler.py: errors did not grow; by_code[arg-type] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/config_flow.py:3360 GUARD_OFF -- killed by tests/typing_ruler.py: errors did not grow; by_code[name-defined] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/coordinator.py:10323 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/inputs.py:944 RETURN_DEL -- killed by tests/debug_collect.py: _forecast_arrays captures raw pre-transform weather and grid_fee on rules/entity, omits grid_fee on none, and accepts 3-tuple _price_series 
pinned   custom_components/heatpump_optimizer/pump_arbiter.py:1892 GUARD_OFF -- killed by tests/features_actuation.py: pump_duty_mode observe and off: a releasing room source writes nothing, as the no-source install; control writes the step's mode either way;
pinned   custom_components/heatpump_optimizer/services.py:501 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/solve_gate.py:251 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
OPEN custom_components/heatpump_optimizer/freq_control.py:95 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 34 
OPEN custom_components/heatpump_optimizer/scenario_offer.py:371 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 29 
OPEN custom_components/heatpump_optimizer/zone_groups.py:146 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 34 
OPEN custom_components/heatpump_optimizer/zone_groups.py:160 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 34 
OPEN custom_components/heatpump_optimizer/zone_groups.py:208 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 34 
OPEN custom_components/heatpump_optimizer/zone_groups.py:230 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 35 
OPEN custom_components/heatpump_optimizer/zone_groups.py:260 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 35 
OPEN custom_components/heatpump_optimizer/zone_groups.py:260 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 35 
OPEN custom_components/heatpump_optimizer/zone_groups.py:300 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 35 

still running: base tests/features.py for 2 min; custom_components/heatpump_optimizer/zone_groups.py:230 GUARD_OFF tests/typing_ruler.py for 0 min; custom_components/heatpump_optimizer/zone_groups.py:260 CMP_BOUND tests/typing_ruler.py for 0 min; custom_components/heatpump_optimizer/zone_groups.py:260 CMP_BOUND tests/typing_ruler.py for 0 min
VERDICT: INCOMPLETE
