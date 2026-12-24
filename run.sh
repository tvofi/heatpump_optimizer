#!/usr/bin/env bash
# Gate part of the whole cloud test of 0437a8e4 (#4845). Read-only except the
# result ref. Every planned step writes `name rc=<n>`; the trap publishes
# RESULT.md on every exit path and never writes PASS on its own.
set -u

REPO=<home>
HEAD_SHA=0437a8e4b41f43930f3579ec0a1f9dbbdd0ef058
MAIN_SHA=744e9a7735ba788ef6ce750e2d32f242361a0a5b
SCR=<tmp>
LOG=$SCR/logs
RT=$SCR/runner_temp
RESULT_REF=ciproxy/4845-0437a8e4-r-gate
TOPIC=ciproxy-4845-0437a8e4-r-gate
RES=$SCR/RESULT.md
STEPS=$SCR/steps.txt        # "name rc=<n>" lines, in run order
PLAN=$SCR/plan.txt          # every planned step name, in order
WAVE=$SCR/wave              # worktree for the wave-script job steps
DERIVE_DIR=$SCR/closures
mkdir -p "$LOG" "$RT" "$DERIVE_DIR"
: > "$STEPS"
cat > "$PLAN" <<'EOF'
merge
env_drift_install
run.sh
derive_closures
closure-check
closure no-copies
structure
class_ratchet
features
features_actuation
features_cycle
features_dhw
features_inputs
features_model
features_plan
features_surface
entities
guard_pins
policy_lint
wave: restore check source
wave: check-wave-script
wave: agreement_py
wave: agreement self-test
wave: fold_ledger
EOF
export PYTHONPATH=tests/hastub
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
PUBLISHED=0
FINISHED=0
MERGE_STATE=

rec() { echo "$1 rc=$2" >> "$STEPS"; }

# step NAME LOGFILE -- CMD...   runs CMD in $REPO, logs to LOG, records rc
step() {
  local name="$1"; shift; local lf="$LOG/$(echo "$name" | tr ' :/' '___').log"
  ( cd "$REPO" && "$@" ) > "$lf" 2>&1
  local rc=$?
  rec "$name" "$rc"
  return 0
}

sanitize() {
  # No box paths in anything published: repository-relative or placeholders.
  sed -e "s#$REPO#.#g" -e "s#$SCR#<scratch>#g" -e "s#<tmp> ]*#<tmp>#g" -e "s#<home> ]*#<home>#g" "$@"
}

publish() {
  [ "$PUBLISHED" = 1 ] && return
  PUBLISHED=1
  local verdict
  # Build the rc table in plan order, NOT RUN for anything without a record.
  local table="$SCR/table.txt"; : > "$table"
  local anyfail=0 anynotrun=0
  while IFS= read -r name; do
    local line
    line=$(grep -F -- "$name rc=" "$STEPS" | tail -1)
    if [ -z "$line" ]; then
      echo "$name NOT RUN" >> "$table"; anynotrun=1
    else
      echo "$line" >> "$table"
      case "$line" in *" rc=0") ;; *) anyfail=1 ;; esac
    fi
  done < "$PLAN"
  if [ "$FINISHED" = 1 ] && [ "$anynotrun" = 0 ] && [ "$anyfail" = 0 ]; then
    verdict="VERDICT: PART-PASS gate"
  elif [ "$FINISHED" = 1 ] && [ "$anynotrun" = 0 ]; then
    verdict="VERDICT: PART-FAIL gate"
  else
    verdict="VERDICT: NOT RUN"
  fi
  {
    echo "# RESULT: ciproxy-4845-0437a8e4-r-gate"
    echo
    echo "head=$HEAD_SHA"
    echo "target=$HEAD_SHA"
    echo "main=$MAIN_SHA"
    echo "tree=$(cd "$REPO" && git rev-parse 'HEAD^{tree}' 2>/dev/null)"
    echo "merge=$MERGE_STATE"
    echo
    echo "## Planned steps, in order"
    echo '```'
    cat "$table"
    echo '```'
    echo
    echo "## Failing steps: the failing check's line and the log's last 40 lines"
    while IFS= read -r line; do
      case "$line" in *" rc=0") continue ;; esac
      local nm="${line% rc=*}"
      local lf="$LOG/$(echo "$nm" | tr ' :/' '___').log"
      echo "### $line"
      if [ -f "$lf" ]; then
        echo '```'
        grep -n -A3 '^ *FAIL' "$lf" | head -200
        echo '--- last 40 lines ---'
        tail -40 "$lf"
        echo '```'
      else
        echo "(no log)"
      fi
    done < "$STEPS"
    echo
    echo "$verdict"
  } > "$RES.tmp"
  # One VERDICT line only: the final verdict, last.
  sanitize "$RES.tmp" > "$RES"; rm -f "$RES.tmp"
  # Publish: RESULT.md, run.sh and the logs, as a root commit on the result ref.
  local pub="$SCR/pub"; rm -rf "$pub"; mkdir -p "$pub/logs"
  cp "$RES" "$pub/RESULT.md"
  cp "$SCR/run.sh" "$pub/run.sh"
  for f in "$LOG"/*.log; do [ -f "$f" ] && sanitize "$f" > "$pub/logs/$(basename "$f")"; done
  ( cd "$pub" && git init -q && git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com \
    && git add -A && git commit -qm "Gate part of the cloud test of 0437a8e4 (#4845): rc table, logs and runner" \
    && git push -q "$(git -C "$REPO" remote get-url origin)" "HEAD:refs/heads/$RESULT_REF" ) > "$SCR/publish.log" 2>&1
  echo "publish rc=$?" >> "$SCR/publish.log"
  echo "published to $RESULT_REF: $verdict" >> "$SCR/publish.log"
}

on_exit() {
  publish
  touch "$HOME/done-r-gate" 2>/dev/null
}
trap on_exit EXIT
trap 'exit 143' TERM

# 1. Set up and merge main, as the brief asks.
cd "$REPO" || exit 1
git fetch -q --unshallow --tags origin 2>/dev/null || true
git fetch -q origin main pull/4845/head
git checkout -q --detach "$HEAD_SHA"
if git merge --no-edit "$MAIN_SHA" > "$LOG/merge.log" 2>&1; then
  MERGE_STATE="clean ($(git rev-parse --short HEAD))"
  rec merge 0
else
  MERGE_STATE="CONFLICT, stopped"
  git merge --abort 2>/dev/null
  rec merge 1
  FINISHED=1
  exit 1
fi
MERGED=$(git rev-parse HEAD)

# Set up as ci.yml and governance.yml do: the merge driver.
step env_drift_install python3 tests/env_drift.py --install-merge-driver

# 2. The gate. Scoped run against main, as CI runs it.
step run.sh env GATE_SCOPE=auto GOLDEN_MODE=drift PYTHONPATH=tests/hastub ./tests/run.sh

# Closures: derive as tests.yml does (HEAD^1 of the merge is the PR head, so
# the golden reference is main, the base the gate measures against).
step derive_closures env GOLDEN_REF="$MAIN_SHA" ./tests/derive_closures.sh --out-dir "$DERIVE_DIR" --record-only
step closure-check env PYTHONPATH=tests/hastub python3 -u tests/closure.py check --in-dir "$DERIVE_DIR"
step "closure no-copies" env PYTHONPATH=tests/hastub python3 tests/closure.py no-copies
step structure env PYTHONPATH=tests/hastub python3 tests/structure.py
step class_ratchet python3 tests/class_ratchet.py
step features env PYTHONPATH=tests/hastub python3 tests/features.py
step features_actuation env PYTHONPATH=tests/hastub python3 tests/features_actuation.py
step features_cycle env PYTHONPATH=tests/hastub python3 tests/features_cycle.py
step features_dhw env PYTHONPATH=tests/hastub python3 tests/features_dhw.py
step features_inputs env PYTHONPATH=tests/hastub python3 tests/features_inputs.py
step features_model env PYTHONPATH=tests/hastub python3 tests/features_model.py
step features_plan env PYTHONPATH=tests/hastub python3 tests/features_plan.py
step features_surface env PYTHONPATH=tests/hastub python3 tests/features_surface.py
step entities env PYTHONPATH=tests/hastub python3 tests/entities.py
step guard_pins env PYTHONPATH=tests/hastub python3 tests/guard_pins.py
step policy_lint node tools/policy/policy_lint.mjs

# 3. Every run step of the wave-script job, in a worktree of the merge so the
# job's own restore from the base does not touch the tree the gate measured.
git worktree add -q --detach "$WAVE" "$MERGED" > "$LOG/wave-worktree.log" 2>&1
if [ ! -d "$WAVE" ]; then
  for n in "wave: restore check source" "wave: check-wave-script" "wave: agreement_py" "wave: agreement self-test" "wave: fold_ledger"; do rec "$n" 1; done
  echo "worktree failed" >> "$LOG/wave-worktree.log"
else
  # Extract the wave-script job's run steps in order, with their env.
  python3 -I - "$WAVE/.github/workflows/governance.yml" "$RT/wave_steps.tsv" <<'PY'
import sys, yaml, json
doc = yaml.safe_load(open(sys.argv[1]))
steps = doc["jobs"]["wave-script"]["steps"]
out = open(sys.argv[2], "w")
for s in steps:
    if "run" not in s:
        continue
    name = s.get("name", "(unnamed)")
    out.write(json.dumps({"name": name, "run": s["run"], "env": s.get("env", {})}) + "\n")
PY
  n=0
  while IFS= read -r line; do
    n=$((n+1))
    name=$(printf '%s' "$line" | python3 -I -c 'import json,sys; print(json.loads(sys.stdin.read())["name"])')
    body=$(printf '%s' "$line" | python3 -I -c 'import json,sys; print(json.loads(sys.stdin.read())["run"])')
    lf="$LOG/wave_$n.log"
    ( cd "$WAVE" && \
      PINNED="$MAIN_SHA" RUNNER_TEMP="$RT" PYTHONPATH=tests/hastub \
      bash -e -c "$body" ) > "$lf" 2>&1
    rc=$?
    # Record under the planned name where it matches, else under its own name.
    case "$name" in
      *"Restore the check source"*) pn="wave: restore check source" ;;
      *"Drive the wave script"*) pn="wave: check-wave-script" ;;
      *"Refuse two readers"*) pn="wave: agreement_py" ;;
      *"Show the agreement lane"*) pn="wave: agreement self-test" ;;
      *"bug-class register"*) pn="wave: fold_ledger" ;;
      *) pn="wave step: $name" ;;
    esac
    rec "$pn" "$rc"
    echo "wave step $n [$name] rc=$rc -> $lf" >> "$LOG/wave-steps.log"
  done < "$RT/wave_steps.tsv"
fi

git worktree remove --force "$WAVE" 2>/dev/null
FINISHED=1
exit 0
