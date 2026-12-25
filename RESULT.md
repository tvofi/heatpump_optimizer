# RESULT: 4924-33c99700-rest-a

head=33c99700d5764e059b58e93a7dda4eccb2647d99
target=33c99700d5764e059b58e93a7dda4eccb2647d99
main=659aa761a9d82437857193287e2270798c9fe431
tree=3e9a65a09ee81cd9faec487215b4c78c65cb9784

GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/arch_score_head.py rc=0 (121 s, logs/000.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/validate.py rc=0 (38 s, logs/001.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/edge.py rc=0 (51 s, logs/002.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/backtest.py rc=0 (112 s, logs/003.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/boost_drift_replay.py rc=0 (290 s, logs/004.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/optimality.py rc=0 (266 s, logs/005.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/rolling.py rc=0 (361 s, logs/006.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/plan_view.py rc=0 (2 s, logs/007.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/frontend.py rc=0 (0 s, logs/008.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/harness_headers.py rc=0 (249 s, logs/009.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" node tests/card.mjs rc=0 (237 s, logs/010.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" node tests/setup_qa_render.mjs rc=0 (0 s, logs/011.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" node tests/card_drift.mjs "$PINNED" rc=0 (4 s, logs/012.log)

NOTE the plan names no closures, no coverage, no stress, no mutation: ask another record or GitHub for these
VERDICT: PART-PASS 4924-33c99700-rest-a, the plan lacks run.sh, structure, class_ratchet, policy_lint, no-copies, fold_ledger, @wave, @selftests
