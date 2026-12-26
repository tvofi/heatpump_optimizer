# RESULT: ciproxy-batchf2-2dffeb3f-moved

head=2dffeb3f1e5022e6c2fa3585d9fccf45140bed30
target=2dffeb3f1e5022e6c2fa3585d9fccf45140bed30
main=fa4cebecc866c65898c444af7b823637e8886d04
tree=800bbddbf6b0ec7063756ce062738a6fcf3dce7b

entities rc=0 (1381 s, logs/000.log)
python3 tests/features_cycle.py rc=0 (4 s, logs/001.log)
python3 tests/features.py rc=0 (969 s, logs/002.log)
python3 tests/features_inputs.py rc=0 (53 s, logs/003.log)
python3 tests/features_surface.py rc=0 (68 s, logs/004.log)
python3 tests/rolling.py rc=0 (260 s, logs/005.log)
python3 tests/harness_headers.py rc=0 (153 s, logs/006.log)
python3 tests/arch_score.py: NOT RUN to its end yet: running for 27 min, last line: === architecture score calibration (R9-EG-A1) ===
closure.py check: NOT RUN
python3 tests/finite_boundary.py: NOT RUN

NOTE the plan names no coverage, no stress, no mutation: ask another record or GitHub for these
VERDICT: INCOMPLETE
