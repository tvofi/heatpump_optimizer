# ciproxy-4872-f0120c09: cloud test of #4872 head

head=f0120c095dea2917121b03e7d61af60ac6f88adf
target=f0120c095dea2917121b03e7d61af60ac6f88adf
main=d46b45d398089621ed95b75472d37d67034498f9
tree=c8a515a0dc974fadc7da842683811a7c5e62212b
merged=f205d8d4bcfa3fa51622ed433809fd63529b4091
setup: checked out f0120c095dea2917121b03e7d61af60ac6f88adf, merged origin/main ok

Commands (rc; NOT RUN = did not finish):
(1) python3 tests/env_drift.py --claims-only origin/main: rc=0
(2) GATE_SCOPE=auto GATE_SCOPE_BASE=origin/main GOLDEN_MODE=drift ./tests/run.sh: NOT RUN
(3) python3 tests/stress.py: NOT RUN
(4) python3 tests/structure.py: NOT RUN
(5) python3 tests/class_ratchet.py: NOT RUN
(6) node tools/policy/policy_lint.mjs: NOT RUN
(7) node tools/policy/brief_lint.mjs: NOT RUN
(8) python3 tests/closure.py no-copies: NOT RUN
(9) python3 tests/mutation_table.py --base origin/main --max 0: NOT RUN
(10) closures derive as ci.yml closures job (closure.py changed/affected, derive_closures.sh, closure.py check, no-copies): NOT RUN
(11) coverage as ci.yml coverage job (coverage_tree.sh fast, closure.py coverage-summary; no base reuse): NOT RUN
(12) instrument self-tests the diff selects (selftest_scope.py select; each selected step's run block): NOT RUN
(13) python3 tests/finite_boundary.py: NOT RUN

FAIL lines:

NOT RUN steps: (2) (3) (4) (5) (6) (7) (8) (9) (10) (11) (12) (13)
VERDICT: NOT RUN
