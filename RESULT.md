# RESULT: d2-ca2af75a-gate-4of4

head=ca2af75a9dacc7068d1746f81383be35eba31db9
target=ca2af75a9dacc7068d1746f81383be35eba31db9
main=fa4cebecc866c65898c444af7b823637e8886d04
tree=80bf72c898b369f328c2f02fb1845118466c6876

GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/structure.py rc=0 (53 s, logs/000.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_plan.py rc=0 (1158 s, logs/001.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_actuation.py rc=0 (102 s, logs/002.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/block_duty.py rc=0 (20 s, logs/003.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/wood_advisor.py rc=0 (1 s, logs/004.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/open_meteo.py rc=0 (0 s, logs/005.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/env_drift.py --all "$PINNED" rc=0 (413 s, logs/006.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/edge.py rc=0 (48 s, logs/007.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/rolling.py rc=0 (401 s, logs/008.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/harness_headers.py: NOT RUN to its end yet: running for 3 min, last line: ok   dev/audit/rounds/round4/D7/sysid_estimator_frontier.py header names at least one EXPECTED RESULT
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/plan_view.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" node tests/card.mjs: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" node tests/setup_qa_render.mjs: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" node tests/card_drift.mjs "$PINNED": NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/finite_boundary.py: NOT RUN

NOTE the plan names no closures, no coverage, no stress, no mutation: ask another record or GitHub for these
VERDICT: INCOMPLETE
