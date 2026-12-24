# RESULT: pinfast-b-dbf2bd90-t10

head=dbf2bd908aeb5ab9f3774f41d580150909cf2c86
main=4230235afbe0edc4e69dd97d00a50e8d09b10683
shard=10/12
state=partial
written=15
survivors=0

15 site(s): 15 killed, 0 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 16 min on 4 workers.

pinned   custom_components/heatpump_optimizer/config_flow.py:906 GUARD_OFF -- killed by tests/config_flow_steps.py: a holiday above the ceiling is refused, and its section renders expanded with the code on it; a holiday night above day is refused, and its 
pinned   custom_components/heatpump_optimizer/config_flow.py:2783 GUARD_OFF -- killed by tests/typing_ruler.py: errors did not grow; by_code[assignment] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/coordinator.py:9388 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/freq_control.py:95 GUARD_OFF -- killed by tests/features_actuation.py: the frequency rules answer with a stage and with an empty refusal: nothing to observe, a sensor alone observes under control, a stood-down c
pinned   custom_components/heatpump_optimizer/issues.py:100 GUARD_OFF -- killed by tests/guard_pins.py: the disinfection write-failed notice is raised once and cleared once; R10-DISINFECTION-STEP-NOTICE the off-step notice shows, not the unreac
pinned   custom_components/heatpump_optimizer/quick_setup.py:192 GUARD_OFF -- killed by tests/config_flow_steps.py: the answers are written as the model's own keys; wood tank yes, no probe, close: stored, and read back as answered; wood tank yes, no probe,
pinned   custom_components/heatpump_optimizer/scenario_offer.py:199 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/setpoint_check.py:229 CMP_BOUND -- killed by tests/features_surface.py: D6-s6-07: the maximum's notice is silent without hot water, and is judged on the entity's own step and unit
pinned   custom_components/heatpump_optimizer/solve_gate.py:242 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_groups.py:143 CMP_BOUND -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule
pinned   custom_components/heatpump_optimizer/zone_groups.py:158 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule; null control: the same payloads on the rules' own edges are admitt
pinned   custom_components/heatpump_optimizer/zone_groups.py:212 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_groups.py:241 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_groups.py:251 CMP_BOUND -- killed by tests/features_inputs.py: null control: the same payloads on the rules' own edges are admitted
pinned   custom_components/heatpump_optimizer/zone_groups.py:302 GUARD_OFF -- killed by tests/features_inputs.py: a save refuses a room that is no configured thermometer, naming it

still running: base tests/features.py for 16 min
VERDICT: INCOMPLETE
