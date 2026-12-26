# RESULT: pinfast-g-03d37f3a-s2

head=03d37f3ab22a3f7335032cec130ba3bd633485ab
main=9cd84063b9e1374a75d9b33ff33722224c736f11
shard=1/1
state=partial
written=10
survivors=0

12 site(s): 11 killed, 1 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 32 min on 4 workers.

pinned   custom_components/heatpump_optimizer/coordinator.py:8738 GUARD_OFF -- killed by tests/features.py: a hot-water dwell under a space plan folds no running-draw sample; an all-space dwell and an unobserved interval fold one each (nulls)
pinned   custom_components/heatpump_optimizer/coordinator.py:8799 GUARD_OFF -- killed by tests/features_inputs.py: the settled interval of a pump that rests at every read holds the cycle's mean draw, not the one reading; the settled interval of a pump tha
pinned   custom_components/heatpump_optimizer/coordinator.py:8943 GUARD_OFF -- killed by tests/features.py: a stale plan trajectory is not offered as a prediction in boost mode
pinned   custom_components/heatpump_optimizer/fabric_learning.py:247 CMP_BOUND -- killed by tests/features_surface.py: fabric: each buffer gate refuses past its edge and folds on it
pinned   custom_components/heatpump_optimizer/fabric_learning.py:247 CMP_BOUND -- killed by tests/features_surface.py: fabric: each buffer gate refuses past its edge and folds on it
pinned   custom_components/heatpump_optimizer/ledger.py:383 GUARD_OFF -- killed by tests/features.py: the setup census's preconditions: every store built is read at startup, every read lands a previous run's payload, and the loads assign stat
pinned   custom_components/heatpump_optimizer/sysid.py:436 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/sysid.py:1433 GUARD_OFF -- killed by tests/features_actuation.py: no press but the sweep button's arms a sweep: over 16 arms without its levels the kind is the fit, the probe or none; with them it is the sw
pinned   custom_components/heatpump_optimizer/sysid.py:1496 GUARD_OFF -- killed by tests/guard_pins.py: R11-D3-PINS-sysid b4f7503c one-state UA half-width main path (D3-wave-b4f7503c6959449d); R11-D3-PINS-sysid f6016f6a one-state UA half-width 
pinned   custom_components/heatpump_optimizer/sysid.py:1955 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/sysid.py:2726 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
OPEN custom_components/heatpump_optimizer/sysid.py:1430 CLAMP_DROP -- table's own verdict: killed by tests/features_actuation.py; crash: {'tests/features_actuation.py': 'ValueError AT THE MUTATED LINE, to be read: ValueError: year must be in 1..9999, not -3166904'}; time limit: none; cannot judge: ['tests/entities.py']; not run: 25 

still running: custom_components/heatpump_optimizer/sysid.py:1430 CLAMP_DROP tests/features_plan.py for 6 min; base tests/features_plan.py for 6 min; null tests/features_plan.py for 5 min; custom_components/heatpump_optimizer/sysid.py:1430 CLAMP_DROP tests/boost_drift_replay.py for 2 min
VERDICT: INCOMPLETE
