#!/bin/bash
# ciproxy-4914-3fc2b8a5-r-gate: the gate part of the actuation-step cloud test.
# Read-only except the single result ref. Publishes RESULT.md from an EXIT trap.
REPO=<repo>
OUT=${RGATE_OUT:?set RGATE_OUT}
HEAD_SHA=3fc2b8a5ddc7066781cf9c03592201ec33379dec
RES=$OUT/RESULT.md
LOG=$OUT/logs; mkdir -p "$LOG"
cd "$REPO" || exit 1
MB=$(git rev-parse origin/main)
TREE=$(git rev-parse HEAD^{tree})
export PYTHONPATH=tests/hastub
export HPO_GATE_LOCK_LABEL=ciproxy-4914-r-gate
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
STEPS=(); STATUS=()
PLANNED=(run.sh derive_closures closure-check "closure no-copies" structure class_ratchet features features_plan features_surface features_inputs features_model features_actuation features_cycle features_dhw entities guard_pins policy_lint wave-script:restore wave-script:check-wave-script wave-script:agreement-lane wave-script:agreement-self-test wave-script:fold_ledger fold_ledger-merged-tree)

publish() {
  local verdict="$1"
  {
    echo "VERDICT: INCOMPLETE (header; the last line carries the verdict)"
    echo "head=$HEAD_SHA"; echo "target=$HEAD_SHA"; echo "main=$MB"; echo "tree=$TREE"
    echo "planned:"; for p in "${PLANNED[@]}"; do echo "  $p"; done
    echo "rc lines:"
    for i in "${!STEPS[@]}"; do echo "${STEPS[$i]} rc=${STATUS[$i]}"; done
    for p in "${PLANNED[@]}"; do
      found=0
      for s in "${STEPS[@]}"; do [ "$s" = "$p" ] && found=1; done
      [ $found = 1 ] || echo "$p NOT RUN"
    done
    echo "FAIL lines (first 3 lines after each):"
    grep -h -A3 '^ *FAIL' "$LOG"/*.log 2>/dev/null | head -400
    echo "$verdict"
  } > "$RES.tmp"
  sed -i -e "s#$REPO#<repo>#g" -e "s#$OUT#<out>#g" -e 's#/tmp/claude-[^ :]*#<tmp>#g' -e 's#/home/user/[^ :]*#<home>#g' -e 's#/root/[^ :]*#<home>#g' "$RES.tmp" "$LOG"/*.log 2>/dev/null
  mv "$RES.tmp" "$RES"
  echo "record written: $RES"
}

trap 'publish "VERDICT: PART-FAIL gate (script ended before every planned step ran)"; touch "$OUT/done-rgate"' EXIT TERM

run() { # name, command...
  local name="$1"; shift
  echo "== $name"
  "$@" > "$LOG/$(echo "$name" | tr ' :/' '___').log" 2>&1
  local rc=$?
  STEPS+=("$name"); STATUS+=("$rc")
  echo "$name rc=$rc"
}

# 1. the scoped suite
run run.sh env GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF="$MB" ./tests/run.sh
# 2. full closure re-derive on Linux, record-only, into the scratch dir
run derive_closures env GOLDEN_REF="$MB" ./tests/derive_closures.sh --out-dir "$OUT/closures" --record-only
run closure-check python3 tests/closure.py check --in-dir "$OUT/closures"
run "closure no-copies" python3 tests/closure.py no-copies
run structure python3 tests/structure.py
run class_ratchet python3 tests/class_ratchet.py
run features env TZ=Asia/Kolkata HASTUB_TZ=Asia/Kolkata python3 tests/features.py
for f in plan surface inputs model actuation cycle dhw; do
  run "features_$f" env TZ=Asia/Kolkata HASTUB_TZ=Asia/Kolkata python3 "tests/features_$f.py"
done
run entities python3 tests/entities.py
run guard_pins python3 tests/guard_pins.py
run policy_lint node tools/policy/policy_lint.mjs

# wave-script job steps, in a separate worktree so the restore cannot touch this tree
WT=$OUT/wt
git worktree add -q --detach "$WT" HEAD
export RUNNER_TEMP=$OUT/runner_temp; mkdir -p "$RUNNER_TEMP"
export PINNED="$MB"
cd "$WT"
run wave-script:restore bash -c '
set -euo pipefail
git cat-file -e "$PINNED^{commit}" 2>/dev/null || git fetch -q --no-tags --depth=1 origin "$PINNED"
rm -rf .claude/workflows/vendor
git diff --name-only -z "$(git hash-object -t tree /dev/null)" "$PINNED" -- \
  ".claude/workflows/*.mjs" ".claude/workflows/*.py" ".claude/workflows/vendor" "tools/audit/*.sh" "tools/audit/record-predicate" "tools/audit/round6/D11/fix/codeowners_gap.py" "tests/coverage_ratchet.py" "tests/delivery_status.py" "tests/entities.py" "tests/gate_lock.py" "tests/issue996_count.py" "tests/nightly_ha.py" "tests/replay.py" "tests/structure.py" "tests/throwaway_git.py" "tools/audit/round4/D11/d11lib.py" "tools/audit/round4/D11/governance_cost.py" "tools/audit/seat/gh_read.py" "tools/audit/seat/ledger.py" "tools/audit/seat/proof_watch.py" "tools/audit/seat/ci_pause.py" "tools/audit/seat/ci_priority.py" "tools/audit/seat/ci_rerun.py" "tools/audit/seat/head_ready.py" "tools/audit/seat/churn_guard.py" "tools/audit/seat/churn_guard_selftest.py" "tools/audit/seat/merge_train.py" "tools/audit/seat/review_carry.py" "tools/audit/seat/queue_pre_flight.py" "tools/audit/seat/ref_privacy.py" "tools/audit/seat/record_row.py" "tools/audit/seat/roster_lib.py" "tools/audit/seat/topic_grammar.py" "tools/audit/seat/seat_gen.py" "tools/audit/seat/seat_gen_selftest.py" "tools/audit/seat/tmp_paths.py" "tools/policy/*.mjs" "tools/policy/*.py" "tools/pr/*.py" "tools/policy/vendor" "tools/pr/*.sh" "tools/seat/*.sh" "tools/coverage/*.sh" "tools/release/stamp.py" "dev/audit/*.sh" "tools/policy/record-predicate" "dev/audit/rounds/round6/D11/fix/codeowners_gap.py" "tests/layout.py" "dev/audit/rounds/round4/D11/d11lib.py" "dev/audit/rounds/round4/D11/governance_cost.py" > "$RUNNER_TEMP/pinned.list"
test -s "$RUNNER_TEMP/pinned.list"
git checkout "$PINNED" --pathspec-from-file="$RUNNER_TEMP/pinned.list" --pathspec-file-nul
test -f .claude/workflows/policy_lint.mjs || test -f tools/policy/policy_lint.mjs
'
run wave-script:check-wave-script bash -c 'if test -f .claude/workflows/check-wave-script.mjs; then node .claude/workflows/check-wave-script.mjs; else node tools/policy/check-wave-script.mjs; fi'
run wave-script:agreement-lane bash -c '
set -euo pipefail
if ! git cat-file -e "$PINNED:tools/policy/agreement.mjs" 2>/dev/null && ! git cat-file -e "$PINNED:.claude/workflows/agreement.mjs" 2>/dev/null; then
  echo "agreement lane: base does not carry it; skipped"
else
  if test -f .claude/workflows/agreement_py.py; then python3 -I .claude/workflows/agreement_py.py --out "$RUNNER_TEMP/agreement.json"; else python3 -I tools/policy/agreement_py.py --out "$RUNNER_TEMP/agreement.json"; fi
  if test -f .claude/workflows/agreement.mjs; then node .claude/workflows/agreement.mjs --py-json "$RUNNER_TEMP/agreement.json"; else node tools/policy/agreement.mjs --py-json "$RUNNER_TEMP/agreement.json"; fi
fi
'
run wave-script:agreement-self-test bash -c 'if test -f .claude/workflows/agreement.mjs; then node .claude/workflows/agreement.mjs --self-test; else node tools/policy/agreement.mjs --self-test; fi'
run wave-script:fold_ledger bash -c 'set -euo pipefail; python3 -I tools/audit/fold_ledger.py --self-test; python3 -I tools/audit/fold_ledger.py check'
cd "$REPO"
git worktree remove --force "$WT" 2>/dev/null
# besides the job's own steps: fold_ledger check on the merged tree as it is
run fold_ledger-merged-tree python3 -I tools/audit/fold_ledger.py check

rc_all=0
for i in "${!STATUS[@]}"; do [ "${STATUS[$i]}" = 0 ] || rc_all=1; done
for p in "${PLANNED[@]}"; do
  found=0; for s in "${STEPS[@]}"; do [ "$s" = "$p" ] && found=1; done
  [ $found = 1 ] || rc_all=1
done
if [ $rc_all = 0 ]; then V="VERDICT: PART-PASS gate"; else V="VERDICT: PART-FAIL gate"; fi
trap - EXIT TERM
publish "$V"
touch "$OUT/done-rgate"
