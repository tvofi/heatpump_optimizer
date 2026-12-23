head=47d1ccda4ec6353cfe235dab2b845db5c85165de
tree=3157bcefcefd055293f19d272eeca6281e9fa2de
main=47d1ccda4ec6353cfe235dab2b845db5c85165de
Part a = quarter 1 of 4 of GATE_SCOPE=full ./tests/run.sh, serial order, 11 of 45 steps (stress.py and harness_headers.py are in part g). Split by step count, not measured duration.
Commands and rc:
rc=0 tests/env_drift.py --claims-only origin/main
rc=0 tests/closure.py selftest
rc=1 tests/features.py
FAIL tests/features.py rc=1
rc=1 tests/features_plan.py
FAIL tests/features_plan.py rc=1
rc=1 tests/features_surface.py
FAIL tests/features_surface.py rc=1
rc=1 tests/features_inputs.py
FAIL tests/features_inputs.py rc=1
rc=1 tests/features_model.py
FAIL tests/features_model.py rc=1
rc=1 tests/features_actuation.py
FAIL tests/features_actuation.py rc=1
rc=1 tests/features_cycle.py
FAIL tests/features_cycle.py rc=1
rc=1 tests/features_dhw.py
FAIL tests/features_dhw.py rc=1
rc=1 tests/entities.py
FAIL tests/entities.py rc=1
FAIL tests/features.py rc=1
FAIL tests/features_plan.py rc=1
FAIL tests/features_surface.py rc=1
FAIL tests/features_inputs.py rc=1
FAIL tests/features_model.py rc=1
FAIL tests/features_actuation.py rc=1
FAIL tests/features_cycle.py rc=1
FAIL tests/features_dhw.py rc=1
FAIL tests/entities.py rc=1
VERDICT: RUNNING quarter1 tests/entities.py
