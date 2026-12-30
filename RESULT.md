# RESULT: ciproxy-brc-820242c6-arch-score

head=820242c65bb0f6e8631a0d9b985768e3d2442776
target=820242c65bb0f6e8631a0d9b985768e3d2442776
main=5f85c2f1743fcf3e5db7ce83e10010721040c5d1
tree=541474eda5339147295584fd79615d2a54bb2380

GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/arch_score.py rc=0 (1694 s, logs/000.log)

NOTE the plan names no closures, no coverage, no stress, no mutation: ask another record or GitHub for these
VERDICT: PART-PASS ciproxy-brc-820242c6-arch-score, the plan lacks run.sh, structure, class_ratchet, policy_lint, no-copies, fold_ledger, @wave, @selftests
