VERDICT: INCOMPLETE

head=a80c29303fbabb30bfe6126d49ff932e263b72a4
target=a80c29303fbabb30bfe6126d49ff932e263b72a4
merge=0229f25f21aec19f23d2c3fb34aef4ac7c9f4bb6 (origin/main merged into head, no conflicts)
main=c9c5b96f4fc1dfcf5918245b6e50f6ba1caebd75
tree=27825319d2b89171199fc54226080fe74737e25c
scope: GATE_SCOPE=auto GOLDEN_MODE=drift; PYTHONPATH=tests/hastub:custom_components:tests

Planned commands (rc or NOT RUN):
- claims_only: `python3 tests/env_drift.py --claims-only origin/main` NOT RUN
- features_model: `python3 tests/features_model.py` NOT RUN
- gate: `./tests/run.sh` NOT RUN
- policy_lint: `node tools/policy/policy_lint.mjs` NOT RUN
- brief_lint: `node tools/policy/brief_lint.mjs` NOT RUN
- closure_no_copies: `python3 tests/closure.py no-copies` NOT RUN
- finite_boundary_last: `python3 tests/finite_boundary.py last` NOT RUN

FAIL lines:

VERDICT: INCOMPLETE
