head=47d1ccda4ec6353cfe235dab2b845db5c85165de
tree=3157bcefcefd055293f19d272eeca6281e9fa2de
main=47d1ccda4ec6353cfe235dab2b845db5c85165de
Part a = quarter 1 of 4 of GATE_SCOPE=full ./tests/run.sh, serial order, 11 of 45 steps (stress.py and harness_headers.py are in part g). Split by step count, not measured duration.
Commands and rc:
rc=0 tests/env_drift.py --claims-only origin/main
rc=0 tests/closure.py selftest
rc=0 tests/features.py
rc=0 tests/features_plan.py
rc=0 tests/features_surface.py
rc=0 tests/features_inputs.py
rc=0 tests/features_model.py
rc=0 tests/features_actuation.py
rc=0 tests/features_cycle.py
rc=0 tests/features_dhw.py
rc=0 tests/entities.py
VERDICT: RUNNING quarter1 tests/entities.py
