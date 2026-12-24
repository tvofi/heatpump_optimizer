VERDICT: INCOMPLETE

# ciproxy/nzone-schema result
head=ca6960e5ec2e94eb214b86d15866045b3ddac130
target=ca6960e5ec2e94eb214b86d15866045b3ddac130
main=9f4fa043ef2479bdf117be9265ed451635d18163
tree=4ec8a1334279c410ec3a604f26372b5ef2d5ba1f
merged=a0c3d1c0f624b72e3e6f79bfdcad2eca7cf155bb

## Planned commands (rc or NOT RUN)
- env_drift --claims-only origin/main: rc=0
- run.sh GATE_SCOPE=auto GOLDEN_MODE=drift vs origin/main: rc=1
- tests/stress.py: rc=0
- tests/structure.py: rc=0
- tests/class_ratchet.py: rc=0
- policy_lint.mjs: rc=0
- brief_lint.mjs: rc=0
- closure.py no-copies: rc=1
- mutation_table.py --base main --max 0: rc=1
- finite_boundary.py last: rc=0

## FAIL lines
FAIL run.sh GATE_SCOPE=auto GOLDEN_MODE=drift vs origin/main rc=1:   Run everything here and now with: GATE_SCOPE=full ./tests/run.sh  2 TEST SCRIPT(S) FAILED 
FAIL closure.py no-copies rc=1: it: an assertion against a copy fails when the copy changes, not when production does. See tests/README.md -- 'import the real thing'. 
FAIL mutation_table.py --base main --max 0 rc=1:     custom_components/heatpump_optimizer/away.py:40 GUARD_OFF: if TYPE_CHECKING:     custom_components/heatpump_optimizer/away.py:61 CONST: RECOVERY_MARGIN_HOURS = 1.0     custom_components/heatpump_optimizer/away.py:64 CONST: MAX_RECOVERY_HOURS = 24.0 

VERDICT: FAIL
