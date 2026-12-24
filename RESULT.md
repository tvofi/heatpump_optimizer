VERDICT: INCOMPLETE

head=a80c29303fbabb30bfe6126d49ff932e263b72a4
target=a80c29303fbabb30bfe6126d49ff932e263b72a4
merge=0229f25f21aec19f23d2c3fb34aef4ac7c9f4bb6 (origin/main merged into head, no conflicts)
main=c9c5b96f4fc1dfcf5918245b6e50f6ba1caebd75
tree=27825319d2b89171199fc54226080fe74737e25c
scope: GATE_SCOPE=auto GOLDEN_MODE=drift; PYTHONPATH=tests/hastub:custom_components:tests

Planned commands (rc or NOT RUN):
- claims_only: `python3 tests/env_drift.py --claims-only origin/main` rc=0
- features_model: `python3 tests/features_model.py` rc=0
- gate: `./tests/run.sh` rc=1
- policy_lint: `node tools/policy/policy_lint.mjs` rc=0
- brief_lint: `node tools/policy/brief_lint.mjs` rc=0
- closure_no_copies: `python3 tests/closure.py no-copies` rc=0
- finite_boundary_last: `python3 tests/finite_boundary.py last` rc=0

FAIL lines:
- gate:   [04:21:26] FAILED python3 tests/features.py (1621s)
- gate:   [05:07:40] FAILED python3 tests/entities.py (1430s)
- gate:   [05:25:18] FAILED python3 tests/layout.py (9s)
- gate:   ok   layout_errors names a legacy recorded table, an unsorted list and unsorted keys
- gate:   ok   layout_errors refuses a legacy recorded table and passes it removed (null control)
- gate:     raise RuntimeError(
- gate: RuntimeError: solver returned a failed plan: failed (injected L-BFGS-B blow-up)
- gate: Error fetching heatpump_optimizer data: injected
- gate: Error fetching heatpump_optimizer data: injected
- gate:   ok   a store loaded at a newer major version with no migration raises NotImplementedError
- gate:   ok   a store saved at a newer major version than the code's raises UnsupportedStorageVersionError, with or without a migration
- gate: AttributeError: '_BlockFloorCoord' object has no attribute 'entry'
- gate:   ok   the mean absolute error is reported
- gate:   ok   the cost error is signed and in percent
- gate:   ok   trust falls as the error grows
- gate:   ok   an unreadable spec keeps its original error, and empty is no problem
- gate:         best_x, rooms, dts, error, slab_mass, slab_transfer, told_error
- gate:     profile_halfwidth = _slab_ua_profile_halfwidth(best_x, path_error, int(rooms.size), prior_g, width)
- gate:   File "/opt/hpo/venv-ci/lib/python3.14/site-packages/numpy/linalg/_linalg.py", line 144, in _raise_linalgerror_singular
- gate:     raise LinAlgError("Singular matrix")

VERDICT: INCOMPLETE
