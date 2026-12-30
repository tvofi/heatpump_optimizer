# RESULT: ciproxy-brc-820242c6-gate1

head=820242c65bb0f6e8631a0d9b985768e3d2442776
target=820242c65bb0f6e8631a0d9b985768e3d2442776
main=5f85c2f1743fcf3e5db7ce83e10010721040c5d1
tree=541474eda5339147295584fd79615d2a54bb2380

GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/structure.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/class_ratchet.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_surface.py: NOT RUN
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
