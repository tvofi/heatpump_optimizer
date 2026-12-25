# ciproxy-batchc-56c57cc7-light

head=56c57cc794465176f84a8135b9567afb3fb6c244
main=0e6d4a5b3dc46736cc1c44fd2aa97953acb7012c
merged-tree=ed4a793edf3ef5ab8a82fd1d75dd71ef2c3288eb
merge-commit=2f4633a1924858bb2d4cad2c8015951e35c307a2 (main was not already contained in head)
environment: venv-ci (python 3.14), pip install --require-hashes with tests/requirements-build.txt constraint and tests/requirements-ci.txt, PYTHONPATH=tests/hastub, homeassistant not installed
pip: rc=0

| script | rc | seconds |
|---|---|---|
| tests/block_duty.py | 0 | 17 |
| tests/features_actuation.py | 0 | 83 |
| tests/features_dhw.py | 0 | 7 |
| tests/features_inputs.py | 0 | 43 |

FAIL lines: none.
Closing lines:
- block_duty: ALL 285 BLOCK DUTY CHECKS PASSED
- features_actuation: ALL 325 FEATURE CHECKS (ACTUATION SEAM) PASSED
- features_dhw: ALL 60 FEATURE CHECKS (DHW SEAM) PASSED
- features_inputs: ALL 255 FEATURE CHECKS (inputs) PASSED

Full logs: logs/ (host paths replaced with placeholders).

VERDICT: PASS
