# RESULT: d2-ca2af75a-gate-2of4

head=ca2af75a9dacc7068d1746f81383be35eba31db9
target=ca2af75a9dacc7068d1746f81383be35eba31db9
main=fa4cebecc866c65898c444af7b823637e8886d04
tree=80bf72c898b369f328c2f02fb1845118466c6876

GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_inputs.py rc=0 (40 s, logs/000.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_dhw.py rc=0 (166 s, logs/001.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/doc_claims.py: NOT RUN to its end yet: running for 3 min, last line: No weather forecast available — using current conditions. Predictive optimization will be limited.
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/assistant.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/ha_contract.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/guard_pins.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/layout.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/boost_drift_replay.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/stress.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/closure.py selftest: NOT RUN

NOTE the plan names no closures, no coverage, no mutation: ask another record or GitHub for these
VERDICT: INCOMPLETE
