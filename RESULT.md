VERDICT: INCOMPLETE

# ciproxy/nzone-schema result
head=9f4fa043ef2479bdf117be9265ed451635d18163
target=9f4fa043ef2479bdf117be9265ed451635d18163
main=9f4fa043ef2479bdf117be9265ed451635d18163
tree=e15dea6af8f836019a4e9d27c3608d87e5f10fe4
merged=9f4fa043ef2479bdf117be9265ed451635d18163
state: terminated: running commands

## Planned commands (rc or NOT RUN)
- env_drift --claims-only origin/main: rc=0
- run.sh GATE_SCOPE=auto GOLDEN_MODE=drift vs origin/main: NOT RUN
- tests/stress.py: NOT RUN
- tests/structure.py: NOT RUN
- tests/class_ratchet.py: NOT RUN
- policy_lint.mjs: NOT RUN
- brief_lint.mjs: NOT RUN
- closure.py no-copies: NOT RUN
- mutation_table.py --base main --max 0: NOT RUN
- finite_boundary.py last: NOT RUN

## FAIL lines

VERDICT: NOT RUN
