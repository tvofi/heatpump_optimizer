# RESULT: d2-1a1ffae6-gate-2of4

head=1a1ffae66528975692628821187f5be7e50d9f2c
target=1a1ffae66528975692628821187f5be7e50d9f2c
main=659aa761a9d82437857193287e2270798c9fe431
tree=bbab5654b6d7020ab63e604602055de208552c0e

GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_inputs.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_dhw.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/doc_claims.py: NOT RUN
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
