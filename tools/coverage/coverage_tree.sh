#!/usr/bin/env bash
# Whole-tree statement coverage of custom_components/heatpump_optimizer, over the
# default-gate Python scripts of tests/run.sh.
#
# This is the instrument for the #195 tranche partition (#505). It differs from
# dev/audit/waves/w5-g5-195-coverage/coverage_suite.sh, which narrows the script list
# to the closures that touch one tranche's three modules: a partition is over the
# whole package, so it may not be measured against a script list chosen for part
# of it.
#
# The script list is DERIVED, never retyped:
#   grep -oE 'run "\$PYTHON" tests/[a-z_]+\.py' tests/run.sh | sed 's#.*tests/##;s#\.py##'
# less two symmetric exclusions, both documented in tests/run.sh itself:
#   env_drift  -- the GOLDEN_MODE=drift alternative to golden.py; run.sh runs one
#                 or the other, never both, so including both double-counts
#   rolling    -- SLOW=1 only, so it is not in the default gate
#
# and a third, for cost and not for double-counting (R9-F10.14):
#   arch_score, arch_score_head -- they parse custom_components as TEXT (AST,
#                 from git for the first, from the tree for the second) and
#                 import none of it, so they execute no package line and add
#                 nothing to this measurement. They cost the most here: the
#                 pure-Python AST walk is the tracer's worst case, 23.8 min
#                 median of a 45-50 min job traced against 9.4 min bare in
#                 `tests / arch-instrument`, where run.sh runs them (RUN_PART=arch). coverage.json is
#                 byte-identical with and without them (the proof is in the
#                 pull request body). A future script of that kind that does
#                 import the package must NOT be added here.
#
# THE PATTERN ALSO DROPS SCRIPTS SILENTLY, named here so the next reader does
# not have to re-measure to learn it: tests/run.sh invokes
#   run_always "$PYTHON" tests/closure.py selftest
# and the substring `run "` does not occur in `run_always "`, so closure.py, layout.py and
# harness_headers.py are in the default gate and not in DERIVED. Re-derive the dropped set with
#   grep -nE 'run_always "\$PYTHON" tests/' tests/run.sh
# which returns env_drift (already excluded above, symmetrically), closure, layout
# and harness_headers. Harmless for closure.py, measured rather than argued: run tests/closure.py
# selftest alone under this file's own coveragerc and `coverage report` shows every statement of
# custom_components/heatpump_optimizer still missed -- it covers none of them, so no module gains a
# covered line and the partition is unchanged by the drop. It is a gate-scoping selftest, not a
# package exercise, so widening the pattern to catch it would add a script and no coverage.
# layout.py and harness_headers.py have no such measurement here.
#
# WHAT THIS INSTRUMENT CANNOT MEASURE, established at both ends rather than argued:
# a timing check. tests/features.py passes every check at 44f914a when run bare, and
# reports two failures under this harness -- the #525 heartbeat pair, which reads ZERO
# ticks in BOTH arms, its own null control included, because the tracer removes the
# stall the check exists to see. The control is the same script at the same head with
# COVERAGE_PROCESS_START unset, which passes 2121 of 2121. So a failure of that pair
# in a coverage run is this instrument, not a regression: do not read it as one, and
# do not weaken the check to make a coverage run green. tests/golden.py is the same
# shape for a different reason and is deliberately run in strict mode -- coverage
# records which lines ran whatever the fixture comparison decides.
#
# Usage (from the worktree root):
#   W5P_WORK=$(mktemp -d) tools/coverage/coverage_tree.sh [stage]
# Nothing is written inside the worktree: W5P_OUT defaults under W5P_WORK, so a
# measurement leaves no untracked evidence tree behind to go stale in the repo.
#     stage=fast   every default-gate script except the four end-to-end ones and stress
#     stage=e2e    validate edge backtest optimality
#     stage=stress tests/stress.py alone
#     stage=all    all three, in that order
# Stages accumulate into one coverage data set (parallel=True, combine --append
# --keep), so running fast then e2e is the same measurement as running all. The
# --append is load-bearing and was not there first: without it the second combine
# REPLACES the data file instead of merging into it, and the second stage
# silently reports its own scripts as the whole measurement -- a run that had
# climate.py at 100 pct came back at 0 pct with no error anywhere.
#
# PER-SCRIPT DATA, AND REUSING IT (R9-F10.9b, #1812). Each script's processes
# write under their own data directory and are combined into
# $OUT/per/.coverage.<name> (or $OUT/per/<name>.nodata, for a script that
# executed no package line) before the final combine, which reads $OUT/per/:
# a union of line sets, so the per-script detour measures what one combine
# over every raw file did. The push to main keeps $OUT/per/ as the next
# pull request's base -- and, since the V1 lever, restores the previous
# push's entry and reuses under the same rule, so either arm may leave a
# base script unmeasured. Every entry the instrument leaves in per/ is
# provenanced in $OUT/per/provenance.tsv as reused or measured, so a reader
# of the saved directory can tell which is which. With W5P_SCOPE (the
# gate's scope.json for the diff) and W5P_REUSE (that base's per/
# directory) both set, a script the plan skips and the base measured is not
# re-run: its base file is copied into per/.
# `tests/closure.py coverage-split` decides, and `closure.py selftest`
# pins it. Either variable unset measures every script, as before.
#
# OVER SEVERAL RUNNERS. W5P_SHARD splits one stage's plan; every value needs the
# same tree, W5P_SCOPE and W5P_REUSE, or the join refuses (tests/closure.py
# coverage_shards draws the plan and names each refusal):
#     W5P_SHARD=plan   print `shards=[1, ..]`, the shards the plan is worth
#     W5P_SHARD=K/N    measure that shard's scripts only, and leave $OUT/per/,
#                      scripts.tsv, logs/ and, written last, shard-receipt.json
#     W5P_SHARD=join   take the shards' $OUT directories under W5P_SHARDS_DIR in
#                      place of measuring, then run the rest of the stage
# Unset, one run measures the whole plan. `join/N` forces the count the shards
# were run at; only a comparison of the two routes needs it.
set -u
[ -f custom_components/heatpump_optimizer/manifest.json ] || { echo "run from the worktree root" >&2; exit 2; }
STAGE="${1:-all}"
PY="${PYTHON:-python3}"
# CI-cost metrics (tests/ci_ratchet.py): the file is this shell's alone. Read
# once and unset, so no script this one runs inherits it -- a selftest that
# drives this instrument under a stub, or a nested gate, would append its
# fixture rows to the run's real count (push run 38639862216).
_hpo_ci_metrics="${HPO_CI_METRICS:-}"
unset HPO_CI_METRICS
# The same for the shard: entities.py drives this instrument too.
SHARD="${W5P_SHARD:-}" SHARDS_DIR="${W5P_SHARDS_DIR:-}"
unset W5P_SHARD W5P_SHARDS_DIR
WORK="${W5P_WORK:?set W5P_WORK to a private mktemp -d}"
OUT="${W5P_OUT:-$WORK/out}"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
mkdir -p "$OUT/logs" "$OUT/per" "$WORK/site" "$WORK/data"
export HPO_PLANDATA="$WORK/plandata.json"

DERIVED=$(grep -oE 'run "\$PYTHON" tests/[a-z_]+\.py' tests/run.sh \
          | sed 's#.*tests/##;s#\.py##' | awk '!seen[$0]++' \
          | grep -vxE "arch_score|arch_score_head")
E2E="validate edge backtest optimality"
case "$STAGE" in
  fast)   SCRIPTS=$(echo "$DERIVED" | grep -vxE "env_drift|rolling|stress|validate|edge|backtest|optimality") ;;
  e2e)    SCRIPTS=$(echo "$DERIVED" | grep -vxE "env_drift|rolling|stress" | grep -xE "${E2E// /|}") ;;
  stress) SCRIPTS=$(echo "$DERIVED" | grep -xE "stress") ;;
  all)    SCRIPTS=$(echo "$DERIVED" | grep -vxE "env_drift|rolling") ;;
  *) echo "unknown stage $STAGE" >&2; exit 2 ;;
esac

cat > "$WORK/site/sitecustomize.py" <<'PYEOF'
try:
    import coverage
except ImportError:
    pass
else:
    coverage.process_startup()
PYEOF
cat > "$WORK/coveragerc" <<RCEOF
[run]
parallel = True
relative_files = True
data_file = $WORK/data/.coverage
source = $PWD/custom_components/heatpump_optimizer
[report]
precision = 1
RCEOF
export COVERAGE_PROCESS_START="$WORK/coveragerc"
export PYTHONPATH="$WORK/site:$PWD/tests:$PWD/tests/hastub"
[ "$SHARD" = plan ] || "$PY" -c "import coverage" || { echo "coverage not importable" >&2; exit 2; }

# The split runs under `env -u COVERAGE_PROCESS_START`, so the decision itself
# is not traced. A split that fails measures every script.
SCOPED_PLAN=""
if [ -n "${W5P_SCOPE:-}" ] && [ -n "${W5P_REUSE:-}" ]; then
  PLAN=$(echo "$SCRIPTS" | env -u COVERAGE_PROCESS_START PYTHONPATH="$PWD/tests/hastub" \
           "$PY" tests/closure.py coverage-split --plan "$W5P_SCOPE" --reuse-dir "$W5P_REUSE") \
    && SCOPED_PLAN=1 \
    || PLAN=""
fi
[ -n "${PLAN:-}" ] || PLAN=$(echo "$SCRIPTS" | sed 's/^/measure\t/')

# The shard modes hand closure.py the whole stage's plan, never their own part.
WHOLE_PLAN="$PLAN"
coverage_shards() {
  echo "$WHOLE_PLAN" | env -u COVERAGE_PROCESS_START PYTHONPATH="$PWD/tests/hastub" \
    "$PY" tests/closure.py coverage-shards --walls "${W5P_REUSE:-/nonexistent}/walls.tsv" "$@"
}
case "$SHARD" in
  "") ;;
  plan) coverage_shards; exit $? ;;
  join|join/*)
    OF="${SHARD#join}" SHARD=join
    coverage_shards ${OF:+--of "${OF#/}"} --join "${SHARDS_DIR:?set W5P_SHARDS_DIR to the shards directory}" \
      --out-dir "$OUT" || exit 1
    PLAN=$(echo "$PLAN" | grep '^reuse') ;;   # what is left is the base's to copy
  *) PLAN=$(coverage_shards --shard "$SHARD") || exit 2 ;;
esac

# One lane: measure the plan lines it is given, in order. A script's processes
# write under their own data directory and combine into their own per/ file, and
# the appends to scripts.tsv and combine.log are single lines, so two lanes share
# no file they write -- which is what lets the lanes below run side by side.
# CI-cost metrics (tests/ci_ratchet.py): every instrumented script execution
# this stage pays is a line in $HPO_CI_METRICS, classed full / scoped / reused.
metric_line() {
  [ -n "$_hpo_ci_metrics" ] || return 0
  printf 'coverage\t%s\t%s\t%s\t%s\t%s\t%s\n' "$1" "$2" "$3" "$4" \
    "${GITHUB_EVENT_NAME:-local}" "${GITHUB_RUN_ID:-local}" >> "$_hpo_ci_metrics"
}
# A measured script's descendants (a multiprocessing pool, a daemonised worker)
# write their .coverage.* files when THEY exit, which can be after the script
# returns. Reading the data directory at the script's return then records a
# script whose workers were still running as `nodata`, with no error, and the
# ratchet reads a package-wide drop it cannot attribute (#2632's features.py:
# 740 live workers at exit, 85.9 % against 98.7 %). Every descendant inherits
# COVERAGE_PROCESS_START, so a process whose environment still carries this
# script's own rcfile path is one the script left behind: wait for it, and name
# the script when it does not exit. Linux only (/proc); elsewhere the wait is
# skipped, as the closures recording is (gate-scoping.md).
wait_descendants() {
  local s="$1" rc="$WORK/coveragerc.$1" end
  [ -d /proc/self ] || return 0
  end=$((SECONDS + ${W5P_DESCENDANT_WAIT:-300}))
  # Test the output, not the status: grep exits 2 on an unreadable /proc entry
  # even when it matched.
  while [ -n "$(grep -lsaxFz -- "COVERAGE_PROCESS_START=$rc" /proc/[0-9]*/environ 2> /dev/null)" ]; do
    if [ "$SECONDS" -ge "$end" ]; then
      echo "tests/$s.py left descendants still running ${W5P_DESCENDANT_WAIT:-300}s after it returned; their coverage data is not in yet" >&2
      return 1
    fi
    sleep 1
  done
}

measure() {
  while IFS=$'\t' read -r verb s; do
    [ -n "$s" ] || continue
    rm -f "$OUT/per/.coverage.$s" "$OUT/per/$s.nodata"
    if [ "$verb" = "reuse" ]; then
      for f in ".coverage.$s" "$s.nodata"; do
        [ -f "$W5P_REUSE/$f" ] && cp "$W5P_REUSE/$f" "$OUT/per/$f"
      done
      printf '%s\treused\t0\n' "$s" >> "$OUT/scripts.tsv"
      printf '%s\treused\n' "$s" >> "$OUT/per/provenance.tsv"
      echo "reused tests/$s.py's coverage from the base: no changed file is in its closure"
      metric_line "$s" reused 0 0
      continue
    fi
    class=full; [ -n "$SCOPED_PLAN" ] && class=scoped
    sed "s#^data_file = .*#data_file = $WORK/data/$s/.coverage#" "$WORK/coveragerc" > "$WORK/coveragerc.$s"
    mkdir -p "$WORK/data/$s"
    a=$(date +%s)
    if [ "$s" = "golden" ]; then
      COVERAGE_PROCESS_START="$WORK/coveragerc.$s" GOLDEN_MODE=strict "$PY" "tests/$s.py" > "$OUT/logs/$s.log" 2>&1
    else
      COVERAGE_PROCESS_START="$WORK/coveragerc.$s" "$PY" "tests/$s.py" > "$OUT/logs/$s.log" 2>&1
    fi
    rc=$?; b=$(date +%s)
    printf '%s\t%s\t%s\n' "$s" "$rc" "$((b-a))" >> "$OUT/scripts.tsv"
    printf '%s\tmeasured\n' "$s" >> "$OUT/per/provenance.tsv"
    echo "ran tests/$s.py exit=$rc wall=$((b-a))s"
    metric_line "$s" "$class" "$rc" "$((b-a))"
    wait_descendants "$s" || return 1
    if ls "$WORK/data/$s"/.coverage.* > /dev/null 2>&1; then
      # env -u, never an empty COVERAGE_PROCESS_START= prefix: with
      # $WORK/site's sitecustomize on PYTHONPATH, coverage 7.13.1's
      # process_startup() reads a defined-but-empty value as an empty config
      # path and starts a default-config tracer, which writes .coverage into
      # this worktree at interpreter shutdown -- against this file's own
      # "nothing is written inside the worktree" contract. The same idiom
      # once reddened round 9's closure-proof job from its driver's own
      # export of it (job 114682964269, `bare only: ['.coverage']`).
      env -u COVERAGE_PROCESS_START "$PY" -m coverage combine --rcfile="$WORK/coveragerc.$s" \
        >> "$OUT/logs/combine.log" 2>&1 \
        && mv "$WORK/data/$s/.coverage" "$OUT/per/.coverage.$s" \
        || { echo "could not combine tests/$s.py's data; see $OUT/logs/combine.log" >&2; return 1; }
    else
      : > "$OUT/per/$s.nodata"
    fi
  done <<< "$1"
}

# THE LANES (R9-F10.15; a shared queue since R11). The lanes only decide WHEN
# a script runs: every script still runs with the same arguments under its own
# coveragerc, and the final combine below reads the same per/ directory
# whichever order its files were written in, so coverage.json is the union it
# was serially. W5P_LANES=1 is that serial run, kept as the reference the
# byte-identity proof compares against; the default is one lane per CPU,
# counted with the OMP_* caps above unset (GNU nproc obeys OMP_NUM_THREADS,
# and the export above made it count one).
# The fixed three-lane split this replaces (features / boost_drift_replay /
# the rest) was cut when boost_drift_replay took 2925 s; by 2026-12 it took
# 340-780 s and the rest lane carried entities, features_plan and 25 more,
# 85 of push run 49497018320's 87 minutes, while two of four CPUs idled.
# Now every lane takes the next unit from one queue, longest first by the
# wall seconds the base's per/walls.tsv recorded (a unit the base did not
# time goes after the timed ones, in plan order), so the stage ends near
# max(longest script, total / lanes) on whatever runner it draws.
# plan_view.py writes the payload doc_claims.py reads (HPO_PLANDATA, one file
# for the stage), so those two are one unit, run in one lane in plan order.
# Run the current $PLAN through the lanes. Factored out (R10) so the floor
# re-validation below can re-run a full-measure plan the same way.
run_plan() {
  [ -f "$OUT/scripts.tsv" ] || printf 'script\texit\twall_s\n' > "$OUT/scripts.tsv"
  local lanes="${W5P_LANES:-$(env -u OMP_NUM_THREADS -u OMP_THREAD_LIMIT nproc 2> /dev/null || echo 1)}" q="$WORK/queue" n=0 u rc=0 pids=""
  case "$lanes" in ''|*[!0-9]*|0) echo "W5P_LANES must be a positive integer" >&2; exit 2 ;; esac
  if [ "$lanes" -eq 1 ]; then measure "$PLAN" || exit 1; return; fi
  rm -rf "$q" "$q.taken"; mkdir -p "$q" "$q.taken"
  # One unit per line (its plan lines joined by \x1f, split again below),
  # keyed by negated weight (an untimed unit keys 1, after every timed one),
  # then plan position; the queue's file names sort into that order.
  echo "$PLAN" | awk -F'\t' -v walls="${W5P_REUSE:-/nonexistent}/walls.tsv" '
    BEGIN { while ((getline l < walls) > 0) { split(l, f, "\t"); if (f[2] ~ /^[0-9]+$/) w[f[1]] = f[2] } }
    $2 == "" { next }
    { k = ($2 == "plan_view" || $2 == "doc_claims") ? "plan_view+doc_claims" : $2
      if (!(k in pos)) { pos[k] = ++n; wt[k] = -1 }
      if ($2 in w) wt[k] = (wt[k] < 0 ? 0 : wt[k]) + w[$2]
      body[k] = (k in body) ? body[k] "\x1f" $0 : $0 }
    END { for (k in pos) printf "%d\t%d\t%s\n", (wt[k] < 0 ? 1 : -wt[k]), pos[k], body[k] }' \
    | sort -t$'\t' -k1,1n -k2,2n | while IFS=$'\t' read -r _w _p rest; do
        n=$((n + 1)); printf '%s\n' "$rest" | tr '\037' '\n' > "$q/$(printf '%06d' "$n")"
      done
  # A lane claims a unit by renaming it out of the queue: rename is atomic, so
  # each unit runs exactly once, in the first free lane.
  lane() {
    local f
    while :; do
      for f in "$q"/[0-9]*; do
        [ -e "$f" ] || return 0
        mv "$f" "$q.taken/" 2> /dev/null || continue
        measure "$(cat "$q.taken/${f##*/}")" || return 1
        continue 2
      done
      return 0
    done
  }
  for u in $(seq 1 "$lanes"); do lane "$u" & pids="$pids $!"; done
  for u in $pids; do wait "$u" || rc=1; done
  [ "$rc" -eq 0 ] || exit 1
}
run_plan
case "$SHARD" in ""|join) ;; *) coverage_shards --shard "$SHARD" --receipt "$OUT"; exit $? ;; esac

"$PY" -m coverage combine --rcfile="$WORK/coveragerc" --append --keep "$OUT/per" >> "$OUT/logs/combine.log" 2>&1
unset COVERAGE_PROCESS_START
"$PY" -m coverage json --rcfile="$WORK/coveragerc" -o "$OUT/coverage.json" >> "$OUT/logs/combine.log" 2>&1
"$PY" -m coverage report --rcfile="$WORK/coveragerc" > "$OUT/coverage_report.txt" 2>&1
echo "wrote $OUT/coverage.json"

# FLOOR RE-VALIDATION (R10, #2342): a reused per-script base, re-combined with a
# changed subset of freshly-measured scripts, can grade below the floor though the
# tree itself is green -- the reuse path does not reproduce the base's own green
# measurement. Re-measure the scripts it reused and re-combine, so the grader
# never sees that stale union. Only the reused ones (R10-CI-LAYOUT PR 0): a
# script this run measured already measured this tree, and re-running it is a
# second execution of the same answer -- push run 39213675232 re-ran all 20,
# `entities` twice, and the stage's critical path with them. After the re-run
# every per/ entry is this tree's own measurement, the union a no-reuse run
# combines. The pinned grader is the floor's own voice; its pragma row is a
# source grep reuse cannot move, so it is not a reason to re-run.
if [ -n "${W5P_REUSE:-}" ] && [ -s "$OUT/scripts.tsv" ] \
   && grep -q $'\treused' "$OUT/scripts.tsv"; then
  _grade="$(env -u COVERAGE_PROCESS_START "$PY" tests/coverage_ratchet.py \
              --coverage "$OUT/coverage.json" 2>&1 || true)"
  if printf '%s\n' "$_grade" | grep -qE "FAIL (package coverage|every module|config_flow\.py coverage)"; then
    echo "reused measurement grades below the floor; re-measuring the reused scripts"
    printf '%s\n' "$_grade" | grep -E "FAIL|below" || true
    _reused=$(awk -F'\t' '$2=="reused" {print $1}' "$OUT/scripts.tsv")
    # measure() replaces each one's per/ entry; its reused rows leave the
    # stage's two ledgers, so each script keeps exactly one row in each.
    for _f in "$OUT/scripts.tsv" "$OUT/per/provenance.tsv"; do
      awk -F'\t' '$2!="reused"' "$_f" > "$_f.tmp" && mv "$_f.tmp" "$_f"
    done
    PLAN=$(echo "$_reused" | sed 's/^/measure\t/')
    run_plan
    rm -f "$WORK/data/.coverage"
    "$PY" -m coverage combine --rcfile="$WORK/coveragerc" --append --keep "$OUT/per" >> "$OUT/logs/combine.log" 2>&1
    unset COVERAGE_PROCESS_START
    "$PY" -m coverage json --rcfile="$WORK/coveragerc" -o "$OUT/coverage.json" >> "$OUT/logs/combine.log" 2>&1
    "$PY" -m coverage report --rcfile="$WORK/coveragerc" > "$OUT/coverage_report.txt" 2>&1
    echo "wrote $OUT/coverage.json (re-measured)"
  fi
fi

# The next run's queue order: each script's wall seconds, measured here or,
# for a script this run reused, carried from the base, so the saved per/
# always times every script either arm ran.
awk -F'\t' -v walls="${W5P_REUSE:-/nonexistent}/walls.tsv" '
  BEGIN { while ((getline l < walls) > 0) { split(l, f, "\t"); b[f[1]] = f[2] } }
  FNR == 1 { next }
  $2 == "reused" { if ($1 in b) print $1 "\t" b[$1]; next }
  $3 ~ /^[0-9]+$/ { print $1 "\t" $3 }' "$OUT/scripts.tsv" > "$OUT/per/walls.tsv" 2> /dev/null || true
