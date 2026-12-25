# RESULT: 4924-33c99700-rest-a

head=33c99700d5764e059b58e93a7dda4eccb2647d99
target=33c99700d5764e059b58e93a7dda4eccb2647d99
main=659aa761a9d82437857193287e2270798c9fe431
tree=3e9a65a09ee81cd9faec487215b4c78c65cb9784

GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/arch_score_head.py rc=0 (121 s, logs/000.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/validate.py rc=0 (38 s, logs/001.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/edge.py rc=0 (51 s, logs/002.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/backtest.py rc=0 (112 s, logs/003.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/boost_drift_replay.py: NOT RUN to its end yet: running for 3 min, last line: heatpump_optimizer_test_entry_slab_state: stored instant 2026-01-10T06:00:00+00:00 is ahead of the clock; bounded to 2026-01-05T00:00:00+00:00
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/optimality.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/rolling.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/plan_view.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/frontend.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/harness_headers.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" node tests/card.mjs: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" node tests/setup_qa_render.mjs: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" node tests/card_drift.mjs "$PINNED": NOT RUN

NOTE the plan names no closures, no coverage, no stress, no mutation: ask another record or GitHub for these
VERDICT: INCOMPLETE
