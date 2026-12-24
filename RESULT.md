# ciproxy-4897-517410fc-a1 RESULT

head=517410fc8fe15f92ed50c49b35715d6ae8eb7867
target=517410fc8fe15f92ed50c49b35715d6ae8eb7867
main=0bd38e01a5251f362eaae2743c6cb3df727f6787
tree=b129f8237f2bd0cee219221c50339edc27540611
merge=90d1b8a56120f04a82204b1241a704329af7267e

## Setup
- git fetch --unshallow --tags origin: rc=0
- git fetch origin main refs/pull/4897/head: rc=0
- git checkout --detach 517410fc8fe15f92ed50c49b35715d6ae8eb7867: rc=0
- python3 tests/env_drift.py --install-merge-driver: MERGE-CLAIM already-installed
- git merge --no-edit origin/main: rc=0 (no conflict)
- python3 tests/closure.py select --diff origin/main: rc=0, MODE: SCOPED, 34 run, 10 scoped out

## Features scripts run (GATE_SCOPE=auto selection, PYTHONPATH=tests/hastub, GOLDEN_MODE=strict, GOLDEN_REF=origin/main)
- python3 tests/features.py rc=0
- python3 tests/features_actuation.py rc=0
- python3 tests/features_cycle.py rc=0
- python3 tests/features_dhw.py rc=0
- python3 tests/features_inputs.py rc=0
- python3 tests/features_model.py rc=0
- python3 tests/features_plan.py rc=0
- python3 tests/features_surface.py rc=0

## Summary lines
- features: ALL 6487 FEATURE CHECKS PASSED
- features_actuation: ALL 210 FEATURE CHECKS (ACTUATION SEAM) PASSED
- features_cycle: ALL 3 FEATURE CHECKS (CYCLE SEAM) PASSED
- features_dhw: ALL 29 FEATURE CHECKS (DHW SEAM) PASSED
- features_inputs: ALL 186 FEATURE CHECKS (inputs) PASSED
- features_model: ALL 353 FEATURE CHECKS (MODEL SEAM) PASSED
- features_plan: ALL 364 FEATURE CHECKS (PLAN SEAM) PASSED
- features_surface: ALL 868 FEATURE CHECKS (surface) PASSED

## Not run
- tests/finite_boundary.py and tests/stress.py (per brief)

## FAIL lines
- none (all 8 rc=0; XFAIL lines in the output are known defects, not failures)

VERDICT: PASS
