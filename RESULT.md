# ciproxy-4897-517410fc-a2: cloud test of #4897's live head, part a2

head=33d0c7fddd1997b45d3b271ffedd39cd5ab0a3a3
target=517410fc8fe15f92ed50c49b35715d6ae8eb7867
main=0bd38e01a5251f362eaae2743c6cb3df727f6787
tree=b129f8237f2bd0cee219221c50339edc27540611

Scope: GATE_SCOPE=auto, GATE_SCOPE_BASE=origin/main, GOLDEN_MODE=drift, GOLDEN_REF=origin/main, PYTHON=python3 (3.14.7, numpy 2.5.5). Selection (tests/closure.py select): MODE: SCOPED, 34 scripts run, 10 scoped out.
Merge: git merge --no-edit origin/main into the detached head: rc=0, no conflict.

## Commands and rc
CMD python3 tests/env_drift.py --claims-only origin/main
RC 0: python3 tests/env_drift.py --claims-only origin/main
CMD python3 tests/block_duty.py
RC 0: python3 tests/block_duty.py
CMD python3 tests/entities.py
RC 0: python3 tests/entities.py
CMD python3 tests/guard_pins.py
RC 0: python3 tests/guard_pins.py
CMD python3 tests/debug_collect.py
RC 0: python3 tests/debug_collect.py
CMD python3 tests/env_drift.py --all origin/main
RC 0: python3 tests/env_drift.py --all origin/main
SKIP tests/golden.py: run.sh skips it under GOLDEN_MODE=drift (env_drift --all covers the fixtures)

## FAIL lines
none

VERDICT: PASS
