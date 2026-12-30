# RESULT: ciproxy-g2g1-a5b49561-gate2

head=a5b4956115a9a399e00bf0a157b2f22779569653
target=a5b4956115a9a399e00bf0a157b2f22779569653
main=5f85c2f1743fcf3e5db7ce83e10010721040c5d1
tree=b811721390a188de171cc045ac4ceb5e776e0a92

GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/class_ratchet.py rc=0 (74 s, logs/000.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_inputs.py rc=0 (73 s, logs/001.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_dhw.py rc=0 (297 s, logs/002.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/boost_duration.py rc=0 (0 s, logs/003.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/config_flow_steps.py rc=0 (47 s, logs/004.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/typing_ruler.py rc=0 (24 s, logs/005.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/solar_alignment.py rc=0 (0 s, logs/006.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/arch_score.py rc=0 (912 s, logs/007.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/backtest.py rc=0 (63 s, logs/008.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/frontend.py rc=0 (0 s, logs/009.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/closure.py selftest rc=0 (3 s, logs/010.log)
instrument self-tests rc=0 (1 of 1 steps)

NOTE the plan names no closures, no coverage, no stress, no mutation: ask another record or GitHub for these
VERDICT: PART-PASS ciproxy-g2g1-a5b49561-gate2, the plan lacks run.sh, structure, policy_lint, no-copies, fold_ledger, @wave, @selftests
