# RESULT: d2-ca2af75a-gate-1of4

head=ca2af75a9dacc7068d1746f81383be35eba31db9
target=ca2af75a9dacc7068d1746f81383be35eba31db9
main=fa4cebecc866c65898c444af7b823637e8886d04
tree=80bf72c898b369f328c2f02fb1845118466c6876

GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/env_drift.py --claims-only "$PINNED" rc=0 (0 s, logs/000.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/class_ratchet.py rc=0 (64 s, logs/001.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_surface.py rc=0 (63 s, logs/002.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_cycle.py rc=0 (0 s, logs/003.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/boost_duration.py rc=0 (0 s, logs/004.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/config_flow_steps.py rc=0 (30 s, logs/005.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/typing_ruler.py rc=0 (20 s, logs/006.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/solar_alignment.py rc=0 (0 s, logs/007.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/arch_score.py: NOT RUN to its end yet: running for 12 min, last line: === architecture score calibration (R9-EG-A1) ===
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/backtest.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/frontend.py: NOT RUN

NOTE the plan names no closures, no coverage, no stress, no mutation: ask another record or GitHub for these
VERDICT: INCOMPLETE
