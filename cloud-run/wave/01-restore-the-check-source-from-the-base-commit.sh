set -euo pipefail
git cat-file -e "$PINNED^{commit}" 2>/dev/null || git fetch -q --no-tags --depth=1 origin "$PINNED"
rm -rf .claude/workflows/vendor
# Each program at its path before and after the reorganisation (R9-RO-2):
# the diff lists what PINNED holds of them, skipping the half it lacks,
# which a checkout of a pathspec would refuse. R9-RO-9 drops the old half.
# The `tests/` and `tools/` entries this reader needs are DERIVED from
# its import closure, never carried:
# `python3 -I tools/policy/agreement_py.py --restore` names any
# closure file this list misses (the #2423 `divergent=2`), and the
# agreement lane below refuses to answer while one is missing.
git diff --name-only -z "$(git hash-object -t tree /dev/null)" "$PINNED" -- \
  '.claude/workflows/*.mjs' \
  '.claude/workflows/*.py' \
  '.claude/workflows/vendor' \
  'tools/audit/*.sh' \
  'tools/audit/record-predicate' \
  'tools/audit/round6/D11/fix/codeowners_gap.py' \
  'tests/coverage_ratchet.py' \
  'tests/delivery_status.py' \
  'tests/entities.py' \
  'tests/gate_lock.py' \
  'tests/issue996_count.py' \
  'tests/nightly_ha.py' \
  'tests/replay.py' \
  'tests/structure.py' \
  'tests/throwaway_git.py' \
  'tools/audit/round4/D11/d11lib.py' \
  'tools/audit/round4/D11/governance_cost.py' \
  'tools/audit/seat/gh_read.py' \
  'tools/audit/seat/ledger.py' \
  'tools/audit/seat/proof_watch.py' \
  'tools/audit/seat/ci_pause.py' \
  'tools/audit/seat/ci_priority.py' \
  'tools/audit/seat/ci_rerun.py' \
  'tools/audit/seat/head_ready.py' \
  'tools/audit/seat/churn_guard.py' \
  'tools/audit/seat/churn_guard_selftest.py' \
  'tools/audit/seat/merge_train.py' \
  'tools/audit/seat/review_carry.py' \
  'tools/audit/seat/queue_pre_flight.py' \
  'tools/audit/seat/ref_privacy.py' \
  'tools/audit/seat/record_row.py' \
  'tools/audit/seat/roster_lib.py' \
  'tools/audit/seat/topic_grammar.py' \
  'tools/audit/seat/seat_gen.py' \
  'tools/audit/seat/seat_gen_selftest.py' \
  'tools/audit/seat/tmp_paths.py' \
  'tools/policy/*.mjs' \
  'tools/policy/*.py' \
  'tools/pr/*.py' \
  'tools/policy/vendor' \
  'tools/pr/*.sh' \
  'tools/seat/*.sh' \
  'tools/coverage/*.sh' \
  'tools/release/stamp.py' \
  'dev/audit/*.sh' \
  'tools/policy/record-predicate' \
  'dev/audit/rounds/round6/D11/fix/codeowners_gap.py' \
  'tests/layout.py' \
  'dev/audit/rounds/round4/D11/d11lib.py' \
  'dev/audit/rounds/round4/D11/governance_cost.py' > "$RUNNER_TEMP/pinned.list"
test -s "$RUNNER_TEMP/pinned.list"
git checkout "$PINNED" --pathspec-from-file="$RUNNER_TEMP/pinned.list" --pathspec-file-nul
echo "check source restored from $PINNED: $(git diff --cached --no-renames --name-only | wc -l) file(s) differ from the pull request's copy"
test -f .claude/workflows/policy_lint.mjs || test -f tools/policy/policy_lint.mjs
