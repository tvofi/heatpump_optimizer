#!/bin/bash
# ciproxy-4914 gate run: one part of the whole cloud test of actuation-step.
# Writes rc lines to $W/rc.txt and publishes RESULT.md from a trap.
REPO=/home/user/heatpump_optimizer
W=$HOME/r12-gate
LOG=$W/logs
HEADSHA=7174152c91334652c911d252f147dd339f95e85b
REF=refs/heads/ciproxy/4914-7174152c-r-gate
cd "$REPO" || exit 1
export PYTHONPATH=tests/hastub
export PYTHONDONTWRITEBYTECODE=1
: > "$W/rc.txt"
: > "$W/fails.txt"
MAINSHA=$(git rev-parse origin/main)
HEADTREE=$(git rev-parse HEAD^{tree})
MERGED=$(git rev-parse HEAD)
SINCE=$(git describe --tags --abbrev=0 --match 'v*' 2>/dev/null || git rev-list --max-parents=0 HEAD | tail -1)
# The planned commands, in order. Each is "name|command".
PLAN=(
  "run.sh|env GATE_SCOPE=auto GOLDEN_MODE=drift ./tests/run.sh"
  "derive_closures|./tests/derive_closures.sh --record-only"
  "closure-check|python3 tests/closure.py check"
  "closure no-copies|python3 tests/closure.py no-copies"
  "structure|python3 tests/structure.py"
  "class_ratchet|python3 tests/class_ratchet.py"
  "features|python3 tests/features.py"
  "features_actuation|python3 tests/features_actuation.py"
  "features_cycle|python3 tests/features_cycle.py"
  "features_dhw|python3 tests/features_dhw.py"
  "features_inputs|python3 tests/features_inputs.py"
  "features_model|python3 tests/features_model.py"
  "features_plan|python3 tests/features_plan.py"
  "features_surface|python3 tests/features_surface.py"
  "entities|python3 tests/entities.py"
  "guard_pins|python3 tests/guard_pins.py"
  "policy_lint|node tools/policy/policy_lint.mjs"
  "check-wave-script|node tools/policy/check-wave-script.mjs"
  "agreement-self-test|node tools/policy/agreement.mjs --self-test"
  "fold_ledger-self-test|python3 -I tools/audit/fold_ledger.py --self-test"
  "fold_ledger-check|python3 -I tools/audit/fold_ledger.py check"
  "friction_issues-self-test|node tools/policy/friction_issues.mjs --self-test"
  "policy_lint-stats|node tools/policy/policy_lint.mjs --stats --since SINCE_PLACEHOLDER"
  "policy_lint-sunset|node tools/policy/policy_lint.mjs --sunset --since SINCE_PLACEHOLDER"
  "policy_lint-record|node tools/policy/policy_lint.mjs --record --since SINCE_PLACEHOLDER"
)

for i in "${!PLAN[@]}"; do PLAN[$i]=${PLAN[$i]//SINCE_PLACEHOLDER/$SINCE}; done

publish() {
  trap - EXIT TERM
  local ran=0 bad=0 notrun=0 line name cmd rc
  local pub="$W/pub"
  rm -rf "$pub"; mkdir -p "$pub/logs"
  {
    echo "# RESULT ciproxy-4914-7174152c-r-gate"
    echo
    echo "head=$HEADSHA"
    echo "target=$HEADSHA"
    echo "main=$MAINSHA"
    echo "tree=$HEADTREE"
    echo "merged=$MERGED"
    echo
    echo "## Planned commands (rc or NOT RUN)"
    for line in "${PLAN[@]}"; do
      name=${line%%|*}
      if grep -q "^$name rc=" "$W/rc.txt"; then
        grep "^$name rc=" "$W/rc.txt" | tail -1
      else
        echo "$name NOT RUN"
      fi
    done
    echo
    echo "## rc lines"
    cat "$W/rc.txt"
    echo
    if [ -s "$W/fails.txt" ]; then
      echo "## FAIL detail"
      cat "$W/fails.txt"
      echo
    fi
    while IFS= read -r line; do
      name=${line%%|*}
      if grep -q "^$name rc=" "$W/rc.txt"; then
        ran=$((ran+1))
        rc=$(grep "^$name rc=" "$W/rc.txt" | tail -1 | sed 's/.*rc=//')
        [ "$rc" != "0" ] && bad=$((bad+1))
      else
        notrun=$((notrun+1))
      fi
    done < <(printf '%s\n' "${PLAN[@]}")
    if [ "$notrun" -gt 0 ]; then
      echo "VERDICT: NOT RUN"
    elif [ "$bad" -gt 0 ]; then
      echo "VERDICT: PART-FAIL gate"
    else
      echo "VERDICT: PART-PASS gate"
    fi
  } > "$pub/RESULT.md"
  cp "$W/run.sh" "$pub/run.sh"
  for f in "$LOG"/*.log; do
    [ -e "$f" ] || continue
    sed -e "s#$REPO#<repo>#g" -e "s#$HOME#<home>#g" -e 's#/tmp/[A-Za-z0-9._-]*/[A-Za-z0-9._/-]*#<tmp>#g' "$f" > "$pub/logs/$(basename "$f")"
  done
  # Publish with a private index so the working tree is not touched.
  export GIT_INDEX_FILE="$W/pub.idx"; rm -f "$GIT_INDEX_FILE"
  ( cd "$pub" && git --git-dir="$REPO/.git" --work-tree="$pub" add -A . )
  local tree commit
  tree=$(git write-tree) || { echo "PUBLISH write-tree failed"; return; }
  commit=$(git commit-tree "$tree" -p "$HEADSHA" -m "ciproxy 4914 gate result for ${HEADSHA:0:10}") || return
  unset GIT_INDEX_FILE
  for i in 1 2 3 4; do
    git push -q origin "$commit:$REF" && { echo "PUBLISHED $commit"; break; }
    sleep $((i*5))
  done
  echo "PUBLISHED-COMMIT $commit" >> "$W/pub-status.txt"
  echo "publish done commit=$commit ran=$ran bad=$bad notrun=$notrun"
}
trap publish EXIT TERM

step() {
  local name=$1; shift
  local cmd="$*"
  local logf="$LOG/$(echo "$name" | tr ' |' '__').log"
  bash -c "$cmd" > "$logf" 2>&1
  local rc=$?
  if [ $rc -ne 0 ] && grep -q "No module named 'homeassistant'" "$logf"; then
    echo "re-run after homeassistant ModuleNotFoundError" >> "$logf"
    bash -c "$cmd" >> "$logf" 2>&1; rc=$?
  fi
  echo "$name rc=$rc" >> "$W/rc.txt"
  if [ $rc -ne 0 ]; then
    {
      echo "### $name rc=$rc"
      grep -n -A3 '^ *FAIL' "$logf" | head -60
      echo "--- last 40 lines:"
      tail -40 "$logf"
      echo
    } >> "$W/fails.txt"
  fi
}

for line in "${PLAN[@]}"; do
  name=${line%%|*}; cmd=${line#*|}
  step "$name" "$cmd"
done
touch "$HOME/done-ciproxy-4914-gate"
