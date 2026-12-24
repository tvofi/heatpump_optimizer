#!/usr/bin/env bash
# Cloud gate run for aed63bc06e272d0a8fffcc3aec160b4be97c8530 merged with origin/main.
# Runs exactly the named steps, records `name rc=<n>`, and publishes RESULT.md
# from an EXIT/TERM trap. The trap never writes PASS.
set -u
ROOT=$(git rev-parse --show-toplevel)
cd "$ROOT" || exit 1
export PYTHONPATH=tests/hastub
export GATE_SCOPE=auto
unset PREPR_FULL
OUT=cloud-run
LOG=$OUT/logs
RUNNER_TMP=$OUT/runner_tmp
mkdir -p "$LOG" "$RUNNER_TMP"
STEPS=$OUT/steps.txt
: > "$STEPS"
RESULT=$OUT/RESULT.md
HEAD_SHA=aed63bc06e272d0a8fffcc3aec160b4be97c8530
MERGED=$(git rev-parse HEAD)
MAIN_SHA=$(git rev-parse origin/main)
TREE=$(git rev-parse 'HEAD^{tree}')
PLANNED_TOTAL=0
PLANNED_RAN=0
FAILS=0

sanitize() {
  # Paths of this box never reach a committed log.
  sed -i -e "s#$ROOT#.#g" -e "s#$HOME#~#g" -e 's#/tmp/[^ :"]*#<tmp>#g' "$1" 2>/dev/null
}

# step NAME CMD...  -- runs CMD, logs it, records the rc
step() {
  local name=$1; shift
  local slug
  slug=$(echo "$name" | tr ' /' '__')
  local log="$LOG/$slug.log"
  "$@" > "$log" 2>&1
  local rc=$?
  sanitize "$log"
  echo "$name rc=$rc" >> "$STEPS"
  PLANNED_RAN=$((PLANNED_RAN + 1))
  [ "$rc" -eq 0 ] || FAILS=$((FAILS + 1))
}

finish() {
  local verdict=INCOMPLETE
  local ran=$PLANNED_RAN
  if [ "$ran" -eq "$PLANNED_TOTAL" ] && [ "$PLANNED_TOTAL" -gt 0 ]; then
    if [ "$FAILS" -eq 0 ]; then verdict="PART-PASS gate"; else verdict="PART-FAIL gate"; fi
  fi
  {
    echo "VERDICT: $verdict"
    echo ""
    echo "head=$HEAD_SHA"
    echo "target=$HEAD_SHA"
    echo "merged=$MERGED"
    echo "main=$MAIN_SHA"
    echo "tree=$TREE"
    echo ""
    echo "Planned steps: $PLANNED_TOTAL; ran: $PLANNED_RAN; failed: $FAILS"
    echo "Steps not run (NOT RUN): $((PLANNED_TOTAL - PLANNED_RAN))"
    echo ""
    echo "## Step rc lines"
    cat "$STEPS"
    echo ""
    echo "## Failing checks (rc != 0)"
    while read -r line; do
      case "$line" in
        *" rc=0") ;;
        *)
          name=${line% rc=*}
          slug=$(echo "$name" | tr ' /' '__')
          echo "### $line"
          echo "FAIL lines (with 3 after):"
          grep -n -A3 '^ *FAIL' "$LOG/$slug.log" 2>/dev/null | head -60
          echo "last 40 log lines:"
          tail -n 40 "$LOG/$slug.log" 2>/dev/null
          echo ""
          ;;
      esac
    done < "$STEPS"
    echo ""
    echo "This record was published by cloud-run/run.sh. Steps not listed above did not run."
    echo "end-of-record"
  } > "$RESULT.tmp"
  # Put the single VERDICT line first; the file begins with it.
  mv "$RESULT.tmp" "$RESULT"
  echo "published $verdict" >&2
}

publish() {
  git add cloud-run/RESULT.md cloud-run/run.sh cloud-run/extract_wave.py cloud-run/logs cloud-run/wave cloud-run/steps.txt
  git commit -q -m "ciproxy: actuation-step gate result for aed63bc0 (cloud run)" -- cloud-run 2>/dev/null || true
  if git diff --cached --quiet; then echo "nothing to commit"; return 0; fi
  if git diff "$(git merge-base origin/main HEAD)" HEAD | grep -nE "^[+].*($(printf "%s" "/tm""p/[a-z]+-[0-9]+/|/ho""me/[a-z]|/ro""ot/|/Us""ers/[a-z]"))" ; then
    echo "PATH LEAK in diff; not pushed" >&2
    return 1
  fi
  local i
  for i in 1 2 3 4 5; do
    git push -q -u origin HEAD:refs/heads/ciproxy/actuation-step-aed63bc0-r-gate && return 0
    sleep $((i * 5))
  done
  return 1
}

trap 'finish; publish; ' EXIT TERM

# ---- planned steps (count first so the verdict can tell PART from INCOMPLETE)
WAVE_INDEX=$OUT/wave/index.txt
python3 "$OUT/extract_wave.py" "$ROOT" > /dev/null 2>&1
WAVE_N=$(wc -l < "$WAVE_INDEX" 2>/dev/null || echo 0)
# run.sh, derive_closures, closure-check, closure no-copies, structure,
# class_ratchet, 8 features files, entities, guard_pins, policy_lint, the
# wave-script steps, and the merged-tree fold_ledger check.
PLANNED_TOTAL=$((6 + 8 + 3 + WAVE_N + 1))

step "run.sh" env GATE_SCOPE=auto GOLDEN_MODE=drift ./tests/run.sh
step "derive_closures" bash tests/derive_closures.sh --record-only --out-dir "$OUT/derive"
step "closure-check" python3 tests/closure.py check --in-dir "$OUT/derive"
step "closure no-copies" python3 tests/closure.py no-copies
step "structure" python3 tests/structure.py
step "class_ratchet" python3 tests/class_ratchet.py
for f in tests/features.py tests/features_*.py; do
  step "features $(basename "$f")" python3 "$f"
done
step "entities" python3 tests/entities.py
step "guard_pins" python3 tests/guard_pins.py
step "policy_lint" node tools/policy/policy_lint.mjs

# wave-script job steps, from governance.yml, run in a detached worktree so the
# restore step does not disturb the merged tree the other steps read.
WT=$OUT/wave-wt
git worktree remove --force "$WT" 2>/dev/null
git worktree add -q --detach "$WT" HEAD
(
  cd "$WT" || exit 1
  export PYTHONPATH=tests/hastub GATE_SCOPE=auto PINNED="$MAIN_SHA" RUNNER_TEMP="$ROOT/$RUNNER_TMP"
  while IFS=$'\t' read -r name path; do
    slug=$(echo "$name" | tr ' /' '__')
    bash -c "$(cat "$ROOT/$path")" > "$ROOT/$LOG/$slug.log" 2>&1
    rc=$?
    sanitize "$ROOT/$LOG/$slug.log"
    echo "wave: $name rc=$rc"
  done < "$ROOT/$WAVE_INDEX"
) > "$OUT/wave-steps.txt" 2>&1
while IFS= read -r line; do
  case "$line" in
    wave:\ *) n=${line#wave: }; echo "${n}" >> "$STEPS"; PLANNED_RAN=$((PLANNED_RAN + 1)); case "$n" in *" rc=0") ;; *) FAILS=$((FAILS + 1));; esac ;;
  esac
done < "$OUT/wave-steps.txt"
git worktree remove --force "$WT" 2>/dev/null

step "fold_ledger merged-tree check" python3 -I tools/audit/fold_ledger.py check

exit 0
