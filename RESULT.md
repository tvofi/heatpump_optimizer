# RESULT: ciproxy-g2g1-897ad684-gate1

head=897ad68493c99734f24491af63b52992f74ad281
target=897ad68493c99734f24491af63b52992f74ad281
main=5f85c2f1743fcf3e5db7ce83e10010721040c5d1
tree=bef81bb8320a515bdfadb35f3eab9a93bae0e1c7

GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/structure.py rc=0 (69 s, logs/000.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/class_ratchet.py rc=0 (114 s, logs/001.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_surface.py: NOT RUN to its end yet: running for 3 min, last line: ok   a row's direction is its own cost's sign, however small its share beside the others; only a cost of 0.00 points neither way
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_actuation.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/setup_check.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/doc_claims.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/config_flow_steps.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/manual_plan.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/guard_pins.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/env_drift.py --all "$PINNED": NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/edge.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/optimality.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/frontend.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" node tests/card_drift.mjs "$PINNED": NOT RUN

NOTE the plan names no closures, no coverage, no stress, no mutation: ask another record or GitHub for these
VERDICT: INCOMPLETE
