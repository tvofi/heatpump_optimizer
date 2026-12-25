# RESULT: batchf-ac02a021-gate-2of4

head=ac02a02138f9dacc3f7915d7f51e02ffccebf64b
target=ac02a02138f9dacc3f7915d7f51e02ffccebf64b
main=659aa761a9d82437857193287e2270798c9fe431
tree=3afc6195f3151bb2d5e44afb2eaffe55e3cafb2c

GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_inputs.py rc=0 (65 s, logs/000.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_dhw.py rc=0 (6 s, logs/001.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/doc_claims.py: NOT RUN to its end yet: running for 3 min, last line: No weather forecast available — using current conditions. Predictive optimization will be limited.
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/assistant.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/ha_contract.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/guard_pins.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/layout.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/arch_score_head.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/boost_drift_replay.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/stress.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/closure.py selftest: NOT RUN

NOTE the plan names no closures, no coverage, no mutation: ask another record or GitHub for these
VERDICT: INCOMPLETE
