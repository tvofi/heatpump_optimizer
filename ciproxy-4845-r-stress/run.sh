#!/bin/bash
# run.sh: ciproxy-4845-0437a8e4-r-stress. One part of the whole cloud test of 0437a8e4 (#4845).
# Checks out the PR head detached, merges main at v11.0.7 (744e9a77), runs the
# stress script as nightly.yml runs it, and publishes RESULT.md to the result ref.
# Every command is recorded as `name rc=<n>`; a step not reached stays NOT RUN.
# The record holds exactly one VERDICT line, written last. Never PASS from the trap.
set -u

REPO=/home/user/heatpump_optimizer
HEAD_SHA=0437a8e4b41f43930f3579ec0a1f9dbbdd0ef058
MAIN_SHA=744e9a7735ba788ef6ce750e2d32f242361a0a5b
RESULT_REF=refs/heads/ciproxy/4845-0437a8e4-r-stress
OUT=$HOME/ciproxy-4845-result
LOGS=$OUT/logs
STEPS="checkout install-merge-driver merge-main setup-pip stress"
PUBLISHED=0
RUNLOG=$OUT/rc.txt

mkdir -p "$LOGS"
cp "$0" "$OUT/run.sh"
: > "$RUNLOG"
declare -A RC
for s in $STEPS; do RC[$s]=NOT_RUN; done

record() { RC[$1]=$2; echo "$1 rc=$2" >> "$RUNLOG"; }

# sanitize: no path of this box may reach the record
clean() {
  sed -E "s#$REPO#.#g; s#/tmp/[^ :'\"]*#<tmp>#g; s#/home/[^ :'\"]*#<home>#g; s#/root/[^ :'\"]*#<root>#g; s#/Users/[^ :'\"]*#<home>#g"
}

write_record() {
  local verdict=$1
  local f=$OUT/RESULT.md
  {
    echo "# ciproxy-4845-0437a8e4-r-stress"
    echo
    echo "head=$HEAD_SHA"
    echo "target=$HEAD_SHA"
    echo "main=$MAIN_SHA"
    echo "tree=${TREE:-NOT RECORDED}"
    echo
    echo "Planned commands, each with its rc or NOT RUN:"
    for s in $STEPS; do echo "$s rc=${RC[$s]#NOT_RUN}" | sed -E 's/rc=$/rc=NOT RUN/'; done
    echo
    echo "Setup note: setup-pip is the hash-pinned install of tests/requirements-ci.txt, as ci.yml sets up the test lane. It is not a verdict step; its rc is recorded above."
    echo
    for s in $STEPS; do
      if [ "${RC[$s]}" != 0 ] && [ "${RC[$s]}" != NOT_RUN ]; then
        echo "## FAIL detail: $s rc=${RC[$s]}"
        echo "### FAIL lines with 3 after"
        grep -n -A3 '^ *FAIL' "$LOGS/$s.log" 2>/dev/null | clean | head -400
        echo "### last 40 lines of log"
        tail -40 "$LOGS/$s.log" 2>/dev/null | clean
        echo
      fi
    done
    local nr=0
    for s in $STEPS; do [ "${RC[$s]}" = NOT_RUN ] && nr=1; done
    if [ "$nr" = 1 ]; then echo "NOT RUN steps: $(for s in $STEPS; do [ "${RC[$s]}" = NOT_RUN ] && printf '%s ' "$s"; done)"; echo; fi
    echo "VERDICT: $verdict"
  } | clean > "$f"
}

publish() {
  [ "$PUBLISHED" = 1 ] && return 0
  PUBLISHED=1
  cd "$REPO" || return 1
  # the result ref holds only the record, on top of the head; nothing of the merged tree
  export GIT_INDEX_FILE=$OUT/index.tmp
  rm -f "$GIT_INDEX_FILE"
  git read-tree --empty
  local prefix=ciproxy-4845-r-stress
  for f in $OUT/RESULT.md $OUT/run.sh $OUT/rc.txt $LOGS/*.log; do
    [ -f "$f" ] || continue
    local rel=${f#$OUT/}
    local blob; blob=$(git hash-object -w "$f")
    git update-index --add --cacheinfo "100644,$blob,$prefix/$rel"
  done
  local tree; tree=$(git write-tree)
  unset GIT_INDEX_FILE
  local commit; commit=$(git commit-tree "$tree" -p "$HEAD_SHA" -m "ciproxy 4845 r-stress record for 0437a8e4")
  echo "publish commit=$commit tree=$tree" >> "$RUNLOG"
  local n
  for n in 1 2 3 4 5; do
    git push -q origin "$commit:$RESULT_REF" && { echo "pushed $RESULT_REF" >> "$RUNLOG"; return 0; }
    sleep $((n * 10))
  done
  echo "PUSH FAILED" >> "$RUNLOG"
  return 1
}

final() {
  # $1: verdict text; written once, then published
  if [ "$PUBLISHED" = 1 ]; then return 0; fi
  local any_nr=0
  for s in $STEPS; do [ "${RC[$s]}" = NOT_RUN ] && any_nr=1; done
  local v=$1
  if [ "$any_nr" = 1 ]; then v="NOT RUN"; fi
  write_record "$v"
  publish
  touch "$HOME/done-ciproxy-4845-r-stress"
}

on_exit() {
  # interrupted or unexpected exit: publish what ran, never PASS
  final "NOT RUN"
}
trap on_exit EXIT
trap 'final "NOT RUN"; exit 143' TERM INT

export PYTHONPATH=tests/hastub
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1

cd "$REPO" || exit 1
git config user.name hpo-fixer
git config user.email 70032254+tvofi@users.noreply.github.com

# checkout: detached, exactly the full head sha
git checkout -q --detach "$HEAD_SHA" > "$LOGS/checkout.log" 2>&1
record checkout $?
if [ "${RC[checkout]}" != 0 ]; then
  for s in $STEPS; do [ "$s" != checkout ] && RC[$s]=NOT_RUN; done
  final "NOT RUN"; exit 1
fi

# merge main by its full sha; a conflict is recorded and stops the run
python3 tests/env_drift.py --install-merge-driver > "$LOGS/install-merge-driver.log" 2>&1
record install-merge-driver $?

git merge --no-edit "$MAIN_SHA" > "$LOGS/merge-main.log" 2>&1
record merge-main $?
if [ "${RC[merge-main]}" != 0 ]; then
  echo "MERGE CONFLICT: see merge-main.log" >> "$LOGS/merge-main.log"
  for s in setup-pip stress; do RC[$s]=NOT_RUN; done
  TREE=$(git rev-parse 'HEAD^{tree}' 2>/dev/null)
  final "NOT RUN"; exit 1
fi
TREE=$(git rev-parse 'HEAD^{tree}')

# setup as ci.yml does: hash-pinned test dependencies (recorded, not a verdict step)
pip install --require-hashes --build-constraint tests/requirements-build.txt -r tests/requirements-ci.txt > "$LOGS/setup-pip.log" 2>&1
record setup-pip $?

# the stress script as nightly.yml runs it, alone
python3 tests/stress.py > "$LOGS/stress.log" 2>&1
record stress $?

ALL0=1
for s in $STEPS; do [ "${RC[$s]}" = 0 ] || ALL0=0; done
if [ "$ALL0" = 1 ]; then
  final "PART-PASS stress"
else
  final "PART-FAIL stress"
fi
