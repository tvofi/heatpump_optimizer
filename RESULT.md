# RESULT: ciproxy-g2g1-897ad684-gate1

head=897ad68493c99734f24491af63b52992f74ad281
target=897ad68493c99734f24491af63b52992f74ad281
main=5f85c2f1743fcf3e5db7ce83e10010721040c5d1
tree=bef81bb8320a515bdfadb35f3eab9a93bae0e1c7

GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/structure.py rc=0 (69 s, logs/000.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/class_ratchet.py rc=0 (114 s, logs/001.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_surface.py rc=0 (185 s, logs/002.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_actuation.py rc=0 (263 s, logs/003.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/setup_check.py rc=0 (43 s, logs/004.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/doc_claims.py rc=0 (397 s, logs/005.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/config_flow_steps.py rc=0 (69 s, logs/006.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/manual_plan.py rc=0 (19 s, logs/007.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/guard_pins.py rc=0 (18 s, logs/008.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/env_drift.py --all "$PINNED" rc=0 (521 s, logs/009.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/edge.py rc=0 (52 s, logs/010.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/optimality.py rc=0 (256 s, logs/011.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/frontend.py rc=0 (0 s, logs/012.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" node tests/card_drift.mjs "$PINNED" rc=1 (0 s, logs/013.log)

    FAIL: plan payload /tmp/plandata-456ec4289a59.json not found -- run tests/plan_view.py first
    the last lines:
    | FAIL: plan payload /tmp/plandata-456ec4289a59.json not found -- run tests/plan_view.py first
NOTE the plan names no closures, no coverage, no stress, no mutation: ask another record or GitHub for these
REASON: GOLDEN_MODE=drift GOLDEN_REF="$PINNED" node tests/card_drift.mjs "$PINNED" rc=1: FAIL: plan payload /tmp/plandata-456ec4289a59.json not found -- run tests/plan_view.py first
VERDICT: INCOMPLETE
