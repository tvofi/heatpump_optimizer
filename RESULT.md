VERDICT: INCOMPLETE
NOTE: one or more commands returned nonzero; see rc and FAIL lines
head=e540d13d5d9fa5a1593565dce98add951037d180
target=e540d13d5d9fa5a1593565dce98add951037d180
main=d46b45d398089621ed95b75472d37d67034498f9
tree=d26c197cc42437396eb0a97aaf503444e4dde821
merged-head=895377234d460b9da3dd27df3a8d402376fb2821

Planned commands (rc or NOT RUN):
- env_drift --claims-only origin/main: rc=0
- tests/run.sh (GATE_SCOPE=auto GOLDEN_MODE=drift, GOLDEN_REF=origin/main): rc=1
- node tools/policy/policy_lint.mjs: rc=0
- node tools/policy/brief_lint.mjs: rc=0
- python3 tests/closure.py no-copies: rc=0
- python3 tests/finite_boundary.py last: rc=0

FAIL lines:
