# ciproxy-4897-517410fc-a1x

head=517410fc8fe15f92ed50c49b35715d6ae8eb7867
target=517410fc8fe15f92ed50c49b35715d6ae8eb7867
main=0bd38e01a5251f362eaae2743c6cb3df727f6787
tree=b129f8237f2bd0cee219221c50339edc27540611
selected by GATE_SCOPE=auto against origin/main (8, sorted): tests/features.py tests/features_actuation.py tests/features_cycle.py tests/features_dhw.py tests/features_inputs.py tests/features_model.py tests/features_plan.py tests/features_surface.py
this half (4, run as tests/run.sh invokes them, PYTHONPATH=tests/hastub:custom_components:tests): tests/features.py tests/features_actuation.py tests/features_cycle.py tests/features_dhw.py
names run: none
not run:  tests/features.py tests/features_actuation.py tests/features_cycle.py tests/features_dhw.py

## commands
python3 tests/env_drift.py --install-merge-driver -> rc=0

## FAIL lines
none

VERDICT: FAIL (run did not complete)
