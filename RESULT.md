# RESULT: ciproxy-g2g1-897ad684-gate3

head=897ad68493c99734f24491af63b52992f74ad281
target=897ad68493c99734f24491af63b52992f74ad281
main=5f85c2f1743fcf3e5db7ce83e10010721040c5d1
tree=bef81bb8320a515bdfadb35f3eab9a93bae0e1c7

GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_model.py rc=0 (421 s, logs/000.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_dhw.py rc=0 (377 s, logs/001.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/boost_duration.py rc=0 (0 s, logs/002.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/wood_advisor.py rc=0 (0 s, logs/003.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/cycle_lane.py rc=0 (163 s, logs/004.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/ha_contract.py rc=0 (0 s, logs/005.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/solar_alignment.py rc=0 (0 s, logs/006.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/deployment_shape.py rc=0 (3 s, logs/007.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/validate.py rc=0 (34 s, logs/008.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/boost_drift_replay.py rc=0 (314 s, logs/009.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/plan_view.py rc=0 (3 s, logs/010.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" node tests/setup_qa_render.mjs rc=0 (0 s, logs/011.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/closure.py selftest rc=0 (5 s, logs/012.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/finite_boundary.py rc=0 (192 s, logs/013.log)
instrument self-tests rc=0 (1 of 1 steps)

NOTE the plan names no closures, no coverage, no stress, no mutation: ask another record or GitHub for these
VERDICT: PART-PASS ciproxy-g2g1-897ad684-gate3, the plan lacks run.sh, structure, class_ratchet, policy_lint, no-copies, fold_ledger, @wave, @selftests
