# main-47d1ccda-c2 result

head=47d1ccda4ec6353cfe235dab2b845db5c85165de
tree=3157bcefcefd055293f19d272eeca6281e9fa2de
main=0bd38e01a5251f362eaae2743c6cb3df727f6787

## commands
- install-merge-driver rc=0
- `python3 tests/finite_boundary.py` rc=0
- `python3 tests/class_ratchet.py` rc=0
- `python3 tests/layout.py` rc=0
- `python3 tests/deployment_shape.py` rc=0
- `python3 tests/env_drift.py --all origin/main` rc=0

## FAIL lines
CONTROL N-leaf-imports-solver refuse --broken: rc=1 (want non-zero, 'FAIL import_errors=1: store')

## scripts finished
 finite_boundary class_ratchet layout deployment_shape env_drift
## scripts not run
none

VERDICT: PASS
