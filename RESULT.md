# RESULT: pinfast-e-d3cb0804-s1

head=d3cb080479f2160a16a0ce7a7cdfcaa0eff27a13
main=84146f56781945bdeee9616d78bf26a05749903f
shard=1/1
state=partial
written=39
survivors=0

46 site(s): 41 killed, 5 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 67 min on 4 workers.

pinned   custom_components/heatpump_optimizer/dhw_start.py:80 CMP_BOUND -- killed by tests/features_actuation.py: a planned hot-water run opens on a tank under its start temperature, on either of those unread, or on a charge the pump, its climate or its 
pinned   custom_components/heatpump_optimizer/dhw_start.py:80 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/dhw_start.py:84 CONST -- killed by tests/features_actuation.py: the tank is evidence of a charge from under its start temperature to the set-point or a fall of 1 K; a stopped or switched-off pump and a mo
pinned   custom_components/heatpump_optimizer/dhw_start.py:91 GUARD_OFF -- killed by tests/features.py: D16-s1-02: a space step with no Heating option writes the tank set-point at tank 20 + hysteresis 5 = 25, below the gate value
pinned   custom_components/heatpump_optimizer/dhw_start.py:93 BOOLOP -- killed by tests/features_actuation.py: #3529 (ssss): a reload ends with the select on the plan's mode, never Heating + DHW, and the row armed for the first plan; null control: wit
pinned   custom_components/heatpump_optimizer/dhw_start.py:93 CMP_BOUND -- killed by tests/features_actuation.py: the tank is evidence of a charge from under its start temperature to the set-point or a fall of 1 K; a stopped or switched-off pump and a mo
pinned   custom_components/heatpump_optimizer/dhw_start.py:93 GUARD_OFF -- killed by tests/features_actuation.py: the tank is evidence of a charge from under its start temperature to the set-point or a fall of 1 K; a stopped or switched-off pump and a mo
pinned   custom_components/heatpump_optimizer/dhw_start.py:95 BOOLOP -- killed by tests/features_actuation.py: #3529 (ssss): a reload ends with the select on the plan's mode, never Heating + DHW, and the row armed for the first plan; null control: wit
pinned   custom_components/heatpump_optimizer/dhw_start.py:95 CLAMP_DROP -- killed by tests/features_actuation.py: the tank is evidence of a charge from under its start temperature to the set-point or a fall of 1 K; a stopped or switched-off pump and a mo
pinned   custom_components/heatpump_optimizer/dhw_start.py:95 CMP_BOUND -- killed by tests/features_actuation.py: the tank is evidence of a charge from under its start temperature to the set-point or a fall of 1 K; a stopped or switched-off pump and a mo
pinned   custom_components/heatpump_optimizer/dhw_start.py:95 CMP_BOUND -- killed by tests/features_actuation.py: the tank is evidence of a charge from under its start temperature to the set-point or a fall of 1 K; a stopped or switched-off pump and a mo
pinned   custom_components/heatpump_optimizer/dhw_start.py:95 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/dhw_start.py:101 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/duty_switch.py:854 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/duty_switch.py:863 BOOLOP -- killed by tests/features_actuation.py: a planned hot-water run opens on a tank under its start temperature, on either of those unread, or on a charge the pump, its climate or its 
pinned   custom_components/heatpump_optimizer/duty_switch.py:863 GUARD_OFF -- killed by tests/features_actuation.py: an open run carries to the next step only: after a gap with no pass, or on a clock set back, the run is judged afresh; the tank is evidence 
pinned   custom_components/heatpump_optimizer/duty_switch.py:865 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/duty_switch.py:870 GUARD_OFF -- killed by tests/features_actuation.py: a pass with duty Off or Observe forgets a run latched under Control; a pass outside Control forgets the run and the charge; one under it doe
pinned   custom_components/heatpump_optimizer/duty_switch.py:880 CMP_BOUND -- killed by tests/features_actuation.py: a run is judged at its step's first read and that answer holds for the step, at any hot-water level; a step with no hot water forgets it
pinned   custom_components/heatpump_optimizer/duty_switch.py:880 GUARD_OFF -- killed by tests/features_actuation.py: a run is judged at its step's first read and that answer holds for the step, at any hot-water level; a step with no hot water forgets it
pinned   custom_components/heatpump_optimizer/duty_switch.py:882 RETURN_DEL -- killed by tests/features_actuation.py: a run is judged at its step's first read and that answer holds for the step, at any hot-water level; a step with no hot water forgets it
pinned   custom_components/heatpump_optimizer/duty_switch.py:883 GUARD_OFF -- killed by tests/features_cycle.py: #4398 (D16-k1-1): a cycle failing in its reads under the update-failure hold, the plan stale, returns the supply switch to on and the freque
pinned   custom_components/heatpump_optimizer/duty_switch.py:885 BOOLOP -- killed by tests/features_actuation.py: a planned hot-water run opens on a tank under its start temperature, on either of those unread, or on a charge the pump, its climate or its 
pinned   custom_components/heatpump_optimizer/duty_switch.py:885 CMP_BOUND -- killed by tests/features_actuation.py: a run open on one step stays open on the next as the tank warms; one judged closed opens once the tank is under its start temperature; an op
pinned   custom_components/heatpump_optimizer/duty_switch.py:887 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/duty_switch.py:892 BOOLOP -- killed by tests/features_cycle.py: #4398: a cycle runs the hand-back exactly once, from its actuation where that ran and from the finally where the plan overlay raised before 
pinned   custom_components/heatpump_optimizer/duty_switch.py:904 BOOLOP -- killed by tests/features_actuation.py: the solve's charge flag on an open run nothing reads as charging is True only on a running class in a mode that serves hot water, so the pla
pinned   custom_components/heatpump_optimizer/duty_switch.py:905 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/duty_switch.py:923 BOOLOP -- killed by tests/debug_collect.py: one committed solve records exactly one issued forecast with its source, step, staleness, length and the raw pre-transform weather; with no 
pinned   custom_components/heatpump_optimizer/duty_switch.py:924 BOOLOP -- killed by tests/block_duty.py: a stop pending in a hot-water leg is no charge under way, though the start count keeps the planned draw; a start pending in a hot-water leg 
pinned   custom_components/heatpump_optimizer/duty_switch.py:924 GUARD_OFF -- killed by tests/features_actuation.py: a run the arbiter does not serve draws nothing in the solve's start count; one it serves does
pinned   custom_components/heatpump_optimizer/duty_switch.py:930 BOOLOP -- killed by tests/block_duty.py: a start pending in a hot-water leg is a charge under way; with no running signal a hot-water leg keeps the planned draw's charge under way
pinned   custom_components/heatpump_optimizer/duty_switch.py:930 GUARD_OFF -- killed by tests/features_actuation.py: the solve's charge flag on an open run nothing reads as charging is True only on a running class in a mode that serves hot water, so the pla
pinned   custom_components/heatpump_optimizer/pump_arbiter.py:1130 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/pump_arbiter.py:1135 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/pump_arbiter.py:1468 RETURN_DEL -- killed by tests/block_duty.py: pump_arbiter.supply_on, _observed[silent] and _pump_off agree with inputs.parse_bool (#4704)
pinned   custom_components/heatpump_optimizer/pump_arbiter.py:1923 GUARD_OFF -- killed by tests/features_cycle.py: #4398: a cycle runs the hand-back exactly once, from its actuation where that ran and from the finally where the plan overlay raised before 
pinned   custom_components/heatpump_optimizer/pump_arbiter.py:1925 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[arg-type] did not grow; by_code[index] did not grow
pinned   custom_components/heatpump_optimizer/pump_arbiter.py:1926 GUARD_OFF -- killed by tests/block_duty.py: R11-OUTSIDE-DUTY-LEDGER-KEPT: the step's mode write is noted step and the off restore's release
pinned   custom_components/heatpump_optimizer/pump_arbiter.py:1930 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/pump_arbiter.py:1938 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
OPEN custom_components/heatpump_optimizer/dhw_start.py:100 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/duty_switch.py:885 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 25 
OPEN custom_components/heatpump_optimizer/freq_control.py:277 GUARD_OFF -- table's own verdict: killed by tests/features_actuation.py; crash: {'tests/features_actuation.py': "TypeError: 'NoneType' object is not subscriptable", 'tests/features.py': "TypeError: 'NoneType' object is not subscriptable", 'tests/features_plan.py': "TypeError: 'NoneType' object is not subscriptable"}; time limit: none; cannot judge: ['tests/entities.py']; not run: 31 
OPEN custom_components/heatpump_optimizer/freq_control.py:280 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/pump_arbiter.py:1923 CMP_BOUND -- table's own verdict: killed by tests/features_actuation.py; crash: {'tests/features_actuation.py': 'IndexError: list index out of range'}; time limit: none; cannot judge: ['tests/entities.py']; not run: 23 

still running: custom_components/heatpump_optimizer/dhw_start.py:100 CMP_BOUND tests/features_plan.py for 6 min; custom_components/heatpump_optimizer/freq_control.py:280 RETURN_DEL tests/features.py for 3 min; custom_components/heatpump_optimizer/duty_switch.py:885 CMP_BOUND tests/features_plan.py for 2 min; custom_components/heatpump_optimizer/freq_control.py:277 GUARD_OFF tests/boost_drift_replay.py for 0 min
VERDICT: INCOMPLETE
