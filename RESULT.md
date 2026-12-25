# RESULT: pinfast-c-5ea352d5-f6

head=5ea352d5243b89cec7eb167b090b9b2e8453c80e
main=459a8346896673f7eb0c73476d1fce1da76ff1b0
shard=6/7
state=partial
written=16
survivors=0

21 site(s): 18 killed, 3 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 14 min on 4 workers.

pinned   custom_components/heatpump_optimizer/coordinator.py:1097 CMP_BOUND -- killed by tests/features_model.py: ... a span of no length replays nothing; null control, a minute does
pinned   custom_components/heatpump_optimizer/coordinator.py:1289 GUARD_OFF -- killed by tests/features_model.py: the learner folds and saves on the tenth sample; no thermometer in the zone answers False and notes nothing; a frozen input is noted and fol
pinned   custom_components/heatpump_optimizer/coordinator.py:9327 CLAMP_DROP -- killed by tests/guard_pins.py: R11-MUTPIN-coordinator 278a1cc1 the next-room read floors the step at 1 min; R11-MUTPIN-coordinator 30397d3b a short trajectory reads its la
pinned   custom_components/heatpump_optimizer/coordinator.py:9327 CLAMP_DROP -- killed by tests/guard_pins.py: R11-MUTPIN-coordinator 278a1cc1 the next-room read floors the step at 1 min
pinned   custom_components/heatpump_optimizer/dhw_charges.py:161 CLAMP_DROP -- killed by tests/manual_plan.py: forcing hot water on adds a DHW run; forcing hot water off removes a run when safe; a safe forced-off step is not released
pinned   custom_components/heatpump_optimizer/duty_switch.py:760 GUARD_OFF -- killed by tests/features_actuation.py: a sweep pass on a tank below its start temperature serves hot water at once, past a 10-minute minimum hot-water leg the plan keeps for 0 min
pinned   custom_components/heatpump_optimizer/early_cutoff.py:213 CLAMP_DROP -- killed by tests/features_actuation.py: a clock set back 60 minutes after a cut keeps the pump off for MIN_OFF from then, not for 70 minutes (D1-s2-10's sibling); null: on a steady
pinned   custom_components/heatpump_optimizer/fabric_learning.py:96 CONST -- killed by tests/features_model.py: two floors with a lower thermometer learn the ratio and the count they learned before the move
pinned   custom_components/heatpump_optimizer/fabric_learning.py:109 CMP_BOUND -- killed by tests/features_model.py: a zone colder than predicted loses more than configured and a warmer one less, one sample each; a residual past 1 K or not a number teaches 
pinned   custom_components/heatpump_optimizer/fabric_learning.py:351 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/flow_lift.py:193 CMP_BOUND -- killed by tests/features_model.py: D14-s2-07: a charging lead over 75 K or under 0 is no sample, so the twenty beside it survive a restart; null control, the bounds themselves
pinned   custom_components/heatpump_optimizer/flow_lift.py:193 CMP_BOUND -- killed by tests/features_model.py: D14-s2-07: a charging lead over 75 K or under 0 is no sample, so the twenty beside it survive a restart; null control, the bounds themselves
pinned   custom_components/heatpump_optimizer/optimizer.py:4333 BOOLOP -- killed by tests/guard_pins.py: R11-D3-PINS-solver 3652dbb5 space at headroom tolerance edge is pinned
pinned   custom_components/heatpump_optimizer/published_plan.py:309 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/sysid.py:1641 CMP_BOUND -- killed by tests/features_actuation.py: the sweep's start gate: two levels must fit the cheap night hours left once the settle and the cycle after it are over (02:30 starts, 03:00 
pinned   custom_components/heatpump_optimizer/sysid.py:1686 CMP_BOUND -- killed by tests/features_model.py: ... a probe with exactly two cheap cycles left runs both
pinned   custom_components/heatpump_optimizer/thermal_model.py:2543 RETURN_DEL -- killed by tests/guard_pins.py: R11-D3-PINS-solver 7da9151a off-pinned lead window bought ahead; R11-D3-PINS-solver 936bcb2d unreachable breach skipped, later one repaired;
pinned   custom_components/heatpump_optimizer/zone_learning.py:62 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
OPEN custom_components/heatpump_optimizer/config_flow.py:785 GUARD_OFF -- table's own verdict: killed by tests/config_flow_steps.py; crash: {'tests/config_flow_steps.py': "TypeError: unsupported operand type(s) for /: 'float' and 'NoneType'", 'tests/assistant.py': "TypeError: unsupported operand type(s) for /: 'float' and 'NoneType'", 'tests/features_surface.py': "TypeError: unsupported operand type(s) for /: 'float' and 'NoneType'"}; time limit: none; cannot judge: ['tests/entities.py']; not run: 18 
OPEN custom_components/heatpump_optimizer/dhw_charges.py:128 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 23 
OPEN custom_components/heatpump_optimizer/duty_legs.py:415 CONST -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 18 

still running: custom_components/heatpump_optimizer/duty_legs.py:415 CONST tests/finite_boundary.py for 2 min; custom_components/heatpump_optimizer/duty_legs.py:415 CONST tests/validate.py for 0 min; custom_components/heatpump_optimizer/duty_legs.py:415 CONST tests/edge.py for 0 min; custom_components/heatpump_optimizer/duty_legs.py:415 CONST tests/backtest.py for 0 min
VERDICT: INCOMPLETE
