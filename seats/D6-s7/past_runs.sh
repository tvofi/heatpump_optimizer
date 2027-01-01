#!/usr/bin/env bash
# Runs a past commit's own suite or instrument and prints the figure a brief or the plan record quotes (seat D6-s7, part 2).
#
# Metric: the figure named per arm; PAST_RUNS.tsv holds the values this seat read, which claimcheck.py's rows cite.
# Command: REPO=<git clone with origin/main and tags> PY=<python with the suite's packages> \
#            bash dev/audit/rounds/round13/D6/s7/past_runs.sh entities|matrix|record|brief|sysid|polish|d8|matrix659|record601|tidy [--perturb]
#          PYC=<python with coverage and the packages> ... past_runs.sh coverage <sha> [<script to leave out>...]
# Expected: PAST_RUNS.tsv, exact for counts; polish +-0.01 % (BLAS).   Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
# Machine: linux x86_64 container, 4 CPUs, Python 3.14.7, numpy 2.5.5, scipy 1.18.1
# Hooks: each commit's tests/entities.py, policy_lint.mjs:checkRecord and checkProvenance, brief_lint.mjs,
#        sysid.py:_sizing_model, optimizer.py:_multi_start_minimize, config_flow.py, coordinator.py.
# Perturbation: --perturb on matrix and record disables the check named: 13 held -> 11, rc 0 -> 1; on brief
#        it restores the deleted sentence: errors 1 -> 0; on d8 it adds the runtime-derived id: blocks 1 -> 0.
set -eu
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
W=$(mktemp -d); trap 'rm -rf "$W"' EXIT
at() { git clone -q --no-checkout --shared "$REPO" "$W/$2"; git -C "$W/$2" checkout -q --detach "$1"; cd "$W/$2"; export PYTHONPATH=$PWD/tests/hastub; }
L=.claude/workflows
case "$1" in
entities) for s in 'bcba123^' bcba123; do ( at "$s" "e${#s}"; echo "RESULT entity_checks[$s]=$($PY tests/entities.py | grep -oE 'ALL [0-9]+' | tr -dc 0-9) checks" ); done ;;
matrix) at e4f34c7fe1 m; git fetch -q "$REPO" '+refs/tags/*:refs/tags/*'; git checkout -q -b m; git update-ref refs/remotes/origin/main e4f34c7fe1
  if [ "${2:-}" = --perturb ]; then sed -i "s/{ allowFail: true }).trim() === 'true'/{ allowFail: true }).trim() === 'never'/" $L/policy_lint.mjs; git -c user.name=x -c user.email=x@x commit -qam p; fi
  mkdir "$W/o"; node $L/policy_lint_envmatrix.mjs "$PWD" "$W/o" HEAD | grep -E 'FAIL|held' | sed -E 's/^([0-9]+) declared outcome\(s\) held, ([0-9]+).*/RESULT held=\1 rows\nRESULT not_held=\2 rows/' ;;
record) at 31bcabac1e r; git fetch -q "$REPO" '+refs/tags/*:refs/tags/*'; git update-ref refs/remotes/origin/main 31bcabac1e
  [ "${2:-}" != --perturb ] || sed -i '/^function checkRecord(/,/^}/s/^  return out$/  return []/' $L/policy_lint.mjs
  for s in policy_lint policy_lint_mutants; do rc=0; node $L/$s.mjs >"$W/o" 2>&1 || rc=$?; echo "RESULT rc[$s]=$rc exit"; grep -m1 "FIXTURE VACUOUS: check 'record'" "$W/o" || true; done ;;
brief) at '5a62b96^' b
  if [ "${2:-}" = --perturb ]; then git show 3580cc8161 | grep '^-' | grep -m1 configuration_url | cut -c2- >>docs/HANDOVER.md; git add -A; fi
  node $L/brief_lint.mjs | sed -nE 's/^TOTAL: ([0-9]+) error.*/RESULT brief_errors=\1 errors/p' ;;
sysid) at '51c2d2c^' s; $PY tools/audit/round4/D7/sysid_plant_r4.py | grep -E 'RESULT (grid_cells|comfort_breach_cells|peak_ratio_m..)=' ;;
polish) at 008ad15bbb p; $PY "$(git ls-files | grep r10_solver_winner_polish.py)" | grep RESULT ;;
d8) at 9b111749abb d; git show 621c813755:tools/audit/round5/D8/seat-b/naming_splits.py >"$W/h.py"
  [ "${2:-}" != --perturb ] || sed -i 's/^CARD_KEYS = _card_keys()/CARD_KEYS = _card_keys() | {"plan_monthly_savings"}/' "$W/h.py"
  $PY "$W/h.py" | grep -E 'RESULT split_(blocks|interlopers)_entity_id' ;;
matrix659) at 'e7a5433^1' n; git fetch -q "$REPO" '+refs/tags/*:refs/tags/*'; git update-ref refs/remotes/origin/main HEAD; M=$L/policy_lint_envmatrix.mjs; mkdir "$W/o"
  [ "${2:-}" = --perturb ] || node $M "$PWD" "$W/o" HEAD >/dev/null   # --perturb: no stale work directory
  sed -i '/^\/\/ ---- shape 5/,/^\/\/ ---- report/{/^\/\/ ---- report/!d}' $M
  rc=0; node $M "$PWD" "$W/o" HEAD >"$W/out" || rc=$?; tail -1 "$W/out"; echo "RESULT rc=$rc exit" ;;
record601) at 'd5419fe^1' q; git fetch -q "$REPO" '+refs/tags/*:refs/tags/*'; git update-ref refs/remotes/origin/main HEAD; git show 31bcabac1e:$L/policy_lint.mjs >$L/new.mjs
  node $L/new.mjs --record --since v6.3.18 | sed -nE 's/^RECORD: ([0-9]+) .*; ([0-9]+) without.*/RESULT merges=\1 merges\nRESULT without_disposition=\2 merges/p' || true ;;
tidy) for s in v6.3.16 137b6d5; do ( at "$s" "t$s"; $PY - "$s" <<'PY'
import sys; sys.path[:0] = ["tests/hastub", "custom_components"]
from heatpump_optimizer import services as s
S = s.SERVICE_SCHEMA_APPLY_TOPOLOGY
layout = list([v for k, v in S.schema.items() if str(k) == "layout"][0].container)[0]
try: S({"layout": layout, "positions": {"outdoor": [1, 2]}}); ok = 1
except Exception: ok = 0
print(f"RESULT outdoor_accepted[{sys.argv[1]}]={ok} calls")
PY
  ); done ;;
coverage) at "$2" c; shift 2; out=" $* "; export GOLDEN_MODE=strict HPO_PLANDATA=$W/pd; mkdir -p "$W/pd" "$W/d"
  for s in $(grep -oE 'run "\$PYTHON" tests/[a-z_]+\.py' tests/run.sh | sed 's/.*tests\///;s/\.py//' | sort -u | grep -vE '^(env_drift|rolling|stress)$'); do
    case "$out" in *" $s "*) continue;; esac
    COVERAGE_FILE=$W/d/c.$s $PYC -m coverage run --source=custom_components/heatpump_optimizer "tests/$s.py" >/dev/null 2>&1 || true; done
  COVERAGE_FILE=$W/a $PYC -m coverage combine -q "$W"/d/c.*; COVERAGE_FILE=$W/a $PYC -m coverage report -i --precision=2 | grep -E '/(coordinator|config_flow)\.py|TOTAL' ;;
*) echo "unknown arm $1" >&2; exit 2 ;;
esac
echo "RESULT thread_factor=1.00"; echo "RESULT load1=$(cut -d' ' -f1 /proc/loadavg)"; echo "RESULT swapins=$(awk '/^pswpin/{print $2}' /proc/vmstat)"
