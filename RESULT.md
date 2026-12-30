# RESULT: ciproxy-g2g1-897ad684-gate2

head=897ad68493c99734f24491af63b52992f74ad281
target=897ad68493c99734f24491af63b52992f74ad281
main=5f85c2f1743fcf3e5db7ce83e10010721040c5d1
tree=bef81bb8320a515bdfadb35f3eab9a93bae0e1c7

GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/env_drift.py --claims-only "$PINNED" rc=0 (0 s, logs/000.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_inputs.py rc=0 (81 s, logs/001.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_cycle.py rc=0 (5 s, logs/002.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/block_duty.py rc=0 (13 s, logs/003.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" node tests/md_tables.mjs rc=0 (0 s, logs/004.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/assistant.py rc=0 (9 s, logs/005.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/typing_ruler.py rc=0 (22 s, logs/006.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/open_meteo.py rc=0 (0 s, logs/007.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/debug_collect.py rc=0 (1 s, logs/008.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/layout.py rc=0 (6 s, logs/009.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/arch_score_head.py rc=0 (109 s, logs/010.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/backtest.py rc=0 (68 s, logs/011.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/rolling.py rc=0 (262 s, logs/012.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" node tests/card.mjs rc=1 (0 s, logs/013.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/harness_headers.py rc=0 (175 s, logs/014.log)

    FAIL: plan payload /tmp/plandata-456ec4289a59.json not found — run tests/plan_view.py first
    the last lines:
    | FAIL: plan payload /tmp/plandata-456ec4289a59.json not found — run tests/plan_view.py first
NOTE the plan names no closures, no coverage, no stress, no mutation: ask another record or GitHub for these
REASON: GOLDEN_MODE=drift GOLDEN_REF="$PINNED" node tests/card.mjs rc=1: FAIL: plan payload /tmp/plandata-456ec4289a59.json not found — run tests/plan_view.py first
VERDICT: INCOMPLETE
