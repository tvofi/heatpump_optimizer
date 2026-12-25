# RESULT: batchf-0bb87ad2-gate-3of4

head=0bb87ad2d4b0f6d9bf26619873e17dd89f8e7f05
target=0bb87ad2d4b0f6d9bf26619873e17dd89f8e7f05
main=659aa761a9d82437857193287e2270798c9fe431
tree=e1f1190ec4e6c3d5f3765ee6df28afd206274698

GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features.py rc=0 (1633 s, logs/000.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_model.py rc=0 (193 s, logs/001.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/entities.py: NOT RUN to its end yet: running for 3 min, last line: gate_lock: waiting for the lease held by w, at the head of the queue (yours? export HPO_GATE_LOCK_LABEL with that label)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" node tests/md_tables.mjs: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/cycle_lane.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/manual_plan.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/debug_collect.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/deployment_shape.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/validate.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/optimality.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/stress.py: NOT RUN

NOTE the plan names no closures, no coverage, no mutation: ask another record or GitHub for these
VERDICT: INCOMPLETE
