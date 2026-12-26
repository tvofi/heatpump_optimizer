# RESULT: pinfast-g-03d37f3a-s1

head=03d37f3ab22a3f7335032cec130ba3bd633485ab
main=9cd84063b9e1374a75d9b33ff33722224c736f11
shard=1/1
state=partial
written=8
survivors=0

13 site(s): 9 killed, 4 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 48 min on 4 workers.

pinned   custom_components/heatpump_optimizer/coordinator.py:8738 BOOLOP -- killed by tests/features.py: the setup census's preconditions: every store built is read at startup, every read lands a previous run's payload, and the loads assign stat
pinned   custom_components/heatpump_optimizer/coordinator.py:8810 GUARD_OFF -- killed by tests/features.py: the derate still counts the duty from the interval that defrosted
pinned   custom_components/heatpump_optimizer/coordinator.py:8953 CLAMP_DROP -- killed by tests/guard_pins.py: R11-MUTPIN-coordinator 278a1cc1 the next-room read floors the step at 1 min; R11-MUTPIN-coordinator 30397d3b a short trajectory reads its la
pinned   custom_components/heatpump_optimizer/fabric_learning.py:247 GUARD_OFF -- killed by tests/features_surface.py: fabric: each buffer gate refuses past its edge and folds on it
pinned   custom_components/heatpump_optimizer/ledger.py:385 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/sysid.py:440 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/sysid.py:1433 CMP_BOUND -- killed by tests/features_actuation.py: [CE] 2: an unconverged house whose pump's top is unlearned arms the probe first, with the reason; only unlearned, capable and clock-allowed 
pinned   custom_components/heatpump_optimizer/sysid.py:1498 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/sysid.py:1945 GUARD_OFF -- killed by tests/features_model.py: every cause arm_refusal answers is reached from real inputs, and is the key the census names (precondition: the census drives each of ARM_RE
OPEN custom_components/heatpump_optimizer/coordinator.py:8736 GUARD_OFF -- table's own verdict: killed by tests/features.py; crash: {'tests/features.py': 'ZeroDivisionError: division by zero'}; time limit: none; cannot judge: ['tests/entities.py']; not run: 25 
OPEN custom_components/heatpump_optimizer/coordinator.py:8953 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/sysid.py:1470 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/sysid.py:1496 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 

still running: custom_components/heatpump_optimizer/coordinator.py:8953 CLAMP_DROP tests/features.py for 20 min; custom_components/heatpump_optimizer/sysid.py:1470 GUARD_OFF tests/features.py for 5 min; custom_components/heatpump_optimizer/coordinator.py:8736 GUARD_OFF tests/features_actuation.py for 2 min; custom_components/heatpump_optimizer/sysid.py:1496 CMP_BOUND tests/features.py for 0 min
VERDICT: INCOMPLETE
