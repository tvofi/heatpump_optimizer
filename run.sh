#!/usr/bin/env bash
# Round-12 cloud test seat: PR #4845, the `coverage` and `coverage-ratchet`
# steps as .github/workflows/tests.yml runs them with no restored base
# coverage (every script measured). Writes and pushes RESULT.md on every exit.
set -o pipefail
cd "$(git rev-parse --show-toplevel)" || exit 1
REPO_ABS=$(pwd -P)

REC=ciproxy/4845-0437a8e4-r-coverage
HEAD_SHA=0437a8e4b41f43930f3579ec0a1f9dbbdd0ef058
MAIN_SHA=29be5a78490e575a46c17cc2798f3d868a6f12c8
LOG=q12-logs
VENV=$HOME/q12-venv313
export PYTHONPATH=tests/hastub

RC_MERGE=NOT-RUN; RC_VENV=NOT-RUN; RC_DEPS=NOT-RUN; RC_PROBE=NOT-RUN
RC_TDEPS=NOT-RUN; RC_TRACER=NOT-RUN; RC_JSON=NOT-RUN; RC_COV=NOT-RUN
RC_HASH=NOT-RUN; RC_RATCHET=NOT-RUN
PLAN="merge main; venv py3.13; deps; host_probe; tracer deps; coverage_tree fast; coverage.json check (=coverage); ratchet grader pin check; coverage_ratchet.py (=coverage-ratchet)"
PUBLISHED=0
W5P_WORK=""

ck() { bash "$HOME/seat_comms.sh" ckpt "$1" >/dev/null 2>&1 || true; }

# Strip absolute paths of this box from anything published.
scrub() {
  sed -E \
    -e "s#${REPO_ABS}#<repo>#g" \
    -e "s#${HOME}#<home>#g" \
    -e 's#/home/[^[:space:]/"]+#<home>#g' \
    -e 's#/root(/|[[:space:]]|$)#<home>\1#g' \
    -e 's#/tmp/[^[:space:]"]*#<tmp>#g' \
    "$1"
}

fail_block() {
  # $1 = log file, $2 = title
  echo "### $2"
  if [ -s "$1" ]; then
    echo "FAIL lines with 3 lines after:"
    grep -n -A3 '^ *FAIL' "$1" | head -200 | scrub /dev/stdin
    echo "last 40 lines:"
    tail -n 40 "$1" | scrub /dev/stdin
  else
    echo "(no log)"
  fi
  echo
}

publish() {
  [ "$PUBLISHED" = 1 ] && return 0
  PUBLISHED=1
  trap - EXIT TERM

  local verdict
  if [ "$RC_COV" = 0 ] && [ "$RC_RATCHET" = 0 ]; then
    verdict="VERDICT: PART-PASS coverage"
  elif [ "$RC_COV" = NOT-RUN ] || [ "$RC_RATCHET" = NOT-RUN ]; then
    verdict="VERDICT: NOT RUN"
  else
    verdict="VERDICT: PART-FAIL coverage"
  fi

  mkdir -p "$LOG"
  {
    echo "# Round-12 cloud test seat, PR #4845: coverage and coverage-ratchet"
    echo
    echo "head=$HEAD_SHA (refs/pull/4845/head)"
    echo "main=$MAIN_SHA"
    echo "tree=$(git rev-parse --quiet --verify HEAD^{tree} 2>/dev/null || echo unknown)"
    echo "record-branch=$REC"
    echo
    echo "Planned commands (each with its rc, or NOT RUN):"
    echo "  1. git merge --no-edit $MAIN_SHA ........ rc=$RC_MERGE"
    echo "  2. venv python3.13 created ............... rc=$RC_VENV"
    echo "  3. pip install requirements-ci (hashes) .. rc=$RC_DEPS"
    echo "  4. tests/host_probe.py ................... rc=$RC_PROBE"
    echo "  5. pip install requirements-coverage ..... rc=$RC_TDEPS"
    echo "  6. coverage_tree.sh fast (tracer) ........ rc=$RC_TRACER (workflow ignores this rc; judged from JSON)"
    echo "  7. out/coverage.json present ............. rc=$RC_JSON"
    echo "  8. ratchet grader pinned to main, hash ... rc=$RC_HASH"
    echo "  9. coverage_ratchet.py -I -S ............. rc=$RC_RATCHET"
    echo
    echo "coverage rc=$RC_COV"
    echo "coverage-ratchet rc=$RC_RATCHET"
    echo
    echo "Notes:"
    echo "- Ran with no restored base coverage: every script measured (no W5P_SCOPE, no W5P_REUSE)."
    echo "- PYTHONPATH=tests/hastub only."
    echo "- Tracer rc is recorded, not decisive: the workflow treats coverage as passing when coverage.json exists, and tests/features.py heartbeat pair is expected to fail under the tracer."
    echo "- The brief's 'git checkout origin/main' is run as 'git checkout $MAIN_SHA', the main sha the brief names; origin/main had moved to 744e9a77 by the time of the run."
    echo
    fail_block "$LOG/tracer.log" "coverage: tracer (coverage_tree.sh fast) log"
    fail_block "$LOG/ratchet.log" "coverage-ratchet: coverage_ratchet.py log"
    echo "$verdict"
  } > RESULT.md
  # RESULT.md last line is the verdict, as the brief requires.

  git add -- RESULT.md run.sh "$LOG" 2>/dev/null
  git -c user.name=hpo-fixer -c user.email=70032254+tvofi@users.noreply.github.com \
    commit -q -m "Record round-12 coverage run for PR 4845 at ${HEAD_SHA:0:8}" \
    -- RESULT.md run.sh "$LOG" 2>/dev/null || echo "commit: nothing to commit or failed"

  local n
  for n in 1 2 3 4 5; do
    git push -q -u origin "$REC" && break
    echo "push attempt $n failed; backing off"
    sleep $((n * 20))
  done
  ck "published RESULT.md ($verdict)"
  echo "$verdict"
}

trap publish EXIT TERM

# ---- setup -----------------------------------------------------------------
git config user.name hpo-fixer
git config user.email 70032254+tvofi@users.noreply.github.com
mkdir -p "$LOG"

git fetch -q origin refs/pull/4845/head || echo "fetch of PR head failed"
git checkout -q -B "$REC" "$HEAD_SHA" > "$LOG/checkout.log" 2>&1 || { echo "checkout of head failed"; exit 1; }
ck "checked out PR head $HEAD_SHA"

# ---- merge main (the brief names this exact commit) ------------------------
git merge --no-edit "$MAIN_SHA" > "$LOG/merge.log" 2>&1
RC_MERGE=$?
if [ "$RC_MERGE" != 0 ]; then
  echo "MERGE CONFLICT or failure rc=$RC_MERGE; recording and stopping"
  git merge --abort 2>/dev/null
  exit 1
fi
ck "merged $MAIN_SHA"

# ---- environment -----------------------------------------------------------
python3.13 -m venv "$VENV" > "$LOG/venv.log" 2>&1; RC_VENV=$?
export PATH="$VENV/bin:$PATH"
ck "venv py3.13 ready (rc=$RC_VENV)"

pip install -q --require-hashes --build-constraint tests/requirements-build.txt \
  -r tests/requirements-ci.txt > "$LOG/deps-ci.log" 2>&1; RC_DEPS=$?
ck "deps ci installed (rc=$RC_DEPS)"

python3 tests/host_probe.py > "$LOG/host_probe.log" 2>&1; RC_PROBE=$?
ck "host probe (rc=$RC_PROBE)"

pip install -q --require-hashes --build-constraint tests/requirements-build.txt \
  -r tests/requirements-coverage.txt > "$LOG/deps-coverage.log" 2>&1; RC_TDEPS=$?
ck "tracer installed (rc=$RC_TDEPS)"

# ---- coverage --------------------------------------------------------------
export W5P_WORK
W5P_WORK=$(mktemp -d)
export HPO_CI_METRICS="$W5P_WORK/ci-metrics-coverage.tsv"
if test -f tools/audit/w5-partition/coverage_tree.sh; then
  TREE=tools/audit/w5-partition/coverage_tree.sh
else
  TREE=tools/coverage/coverage_tree.sh
fi
echo "using $TREE" > "$LOG/tree-choice.log"
"$TREE" fast > "$LOG/tracer.log" 2>&1; RC_TRACER=$?
ck "tracer finished (rc=$RC_TRACER)"

test -s "$W5P_WORK/out/coverage.json"; RC_JSON=$?
if [ "$RC_JSON" = 0 ]; then
  cp "$W5P_WORK/out/coverage.json" "$LOG/coverage.json" 2>/dev/null
fi
RC_COV=$RC_JSON
ck "coverage.json present (rc=$RC_JSON)"

# ---- coverage-ratchet ------------------------------------------------------
git checkout -q "$MAIN_SHA" -- tests/coverage_ratchet.py > "$LOG/pin.log" 2>&1
test "$(git hash-object tests/coverage_ratchet.py)" = "$(git rev-parse "$MAIN_SHA:tests/coverage_ratchet.py")"
RC_HASH=$?
if [ "$RC_HASH" = 0 ]; then
  python3 -I -S tests/coverage_ratchet.py --coverage "$W5P_WORK/out/coverage.json" > "$LOG/ratchet.log" 2>&1
  RC_RATCHET=$?
else
  echo "grader hash mismatch against $MAIN_SHA" > "$LOG/ratchet.log"
  RC_RATCHET=1
fi
ck "coverage-ratchet (rc=$RC_RATCHET)"

# Record hygiene: no absolute paths of this box in what is published.
for f in "$LOG"/*.log; do scrub "$f" > "$f.tmp" && mv "$f.tmp" "$f"; done

publish
