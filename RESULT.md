# RESULT: batchf-ac02a021-gate-2of4

head=ac02a02138f9dacc3f7915d7f51e02ffccebf64b
target=ac02a02138f9dacc3f7915d7f51e02ffccebf64b
main=659aa761a9d82437857193287e2270798c9fe431
tree=3afc6195f3151bb2d5e44afb2eaffe55e3cafb2c

GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_inputs.py rc=0 (65 s, logs/000.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_dhw.py rc=0 (6 s, logs/001.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/doc_claims.py rc=0 (315 s, logs/002.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/assistant.py rc=0 (3 s, logs/003.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/ha_contract.py rc=0 (0 s, logs/004.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/guard_pins.py rc=0 (10 s, logs/005.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/layout.py rc=0 (10 s, logs/006.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/arch_score_head.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/boost_drift_replay.py rc=0 (226 s, logs/008.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/stress.py: NOT RUN to its end yet: running for 6 min, last line: ok   the sweep's solves did not get slower per unit of counted work, median over the covered scenarios (R10 D9-s3-01)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/closure.py selftest: NOT RUN

NOTE the plan names no closures, no coverage, no mutation: ask another record or GitHub for these
BOX: missing memory (a command was killed with signal 9)
VERDICT: INCOMPLETE
