#!/usr/bin/env bash
# One shell for every step of governance.yml's `instrument-self-tests` job,
# and the tracer of its detached self-tests (R10-CI-SELFTEST-SCOPE).
#
#   bash tools/ci/selftest_step.sh SCRIPT          # a step: `shell:` hands it {0}
#   bash tools/ci/selftest_step.sh --as NAME CMD... # a detached self-test (bg_run)
#
# A SELF-TEST WITHOUT ITS TALLY IS RED (R13-CHECKS-SAY-RED, #5793). 41 of 146
# steps read only an exit status, so an emptied program passed. Each python3,
# node and bash a step starts itself is run through `tallied`, which counts
# what the program says it checked: a line with a number of checks above zero,
# or its own `ok`/`PASS` lines. A program started with a self-test word that
# shows neither is refused, and so is a step none of whose programs shows one.
# `0 checks` and a bare `self-test: ok` are no tally. The step script is
# sourced into the shell that holds the functions (they are not exported, so
# nothing a self-test starts sees them), under the runner's own -eo pipefail.
#
#   bash tools/ci/selftest_step.sh --self-test     # these refusals, over planted programs
#
# This file does not judge itself: governance.yml's `judge` step runs that
# self-test, and selftest_scope.py's, in a plain shell, and reads their counts.
#
# With SELFTEST_TRACE empty nothing is traced.
#
# With SELFTEST_TRACE set (every push to main that is not light, prelude
# light=false, and `selftest_scope.py record`),
# the step runs under `strace -f` into
# $RUNNER_TEMP/selftest-trace/step-$GITHUB_ACTION.trace -- GITHUB_ACTION is the
# step's `id:` -- and --as NAME into bg-NAME.trace. selftest_scope.py folds
# those traces into each step's read set and refuses a committed table
# (tools/ci/selftest_closures.json) that misses a file a step read.
#
# The ungated steps (selftest_scope.py's UNGATED, which its self-test holds
# equal to UNTRACED here) are never traced: no table entry reads their trace,
# and a tracer breaks three of them. `launch` only starts the detached
# self-tests, which trace themselves through --as; a tracer on it would follow
# them, wait for them, and hold the ptrace slot each of their own tracers
# needs. `strace` runs sudo, which refuses under --seccomp-bpf's
# no_new_privs (run 42623897209, step 5). `drift` folds every trace; under
# ptrace each lstat its realpath calls makes is a stop, and the fold never
# finished inside the job's timeout (R10-HOTFIX-SELFTEST-SCOPE-HANG).
#
# -q, not -qq: each traced process's exit line stays in the trace, and
# selftest_scope.py refuses a trace whose first process has none (strace
# stopped before the step ended). With SELFTEST_TRACE set and no strace on
# PATH the step runs untraced, saying so; the drift check then refuses every
# step it left unmeasured, by name, instead of every step dying unexplained.
set -u
SYSCALLS=%file
UNTRACED=" scope strace judge launch drift absorb unread "
traced() { # <trace file> <command...>: run the command under strace into the file
  if ! command -v strace > /dev/null 2>&1; then
    echo "selftest_step: SELFTEST_TRACE is set and no strace is on PATH: $1 not written, running untraced" >&2
    shift
    exec "$@"
  fi
  mkdir -p "${1%/*}"
  local out=$1
  shift
  exec strace -f -q -y --seccomp-bpf -e trace="$SYSCALLS" -o "$out" -- "$@"
}
COUNTED='(^|[^0-9./])[1-9][0-9]*(/[0-9]+)? (checks?|pins|passed|arms|check\(s\)|assertion\(s\)|probe\(s\)|gated step\(s\))([^a-z]|$)|(^| )passed=[1-9]'
LOST='(^|[^0-9.=])[1-9][0-9]* (failed|FAILED)([^a-zA-Z]|$)|(^| )failed=[1-9]'
CHECK_LINE='^[[:space:]]*(ok|PASS|killed)([[:space:]]|$)'
TALLIES=          # a file, a line per program that showed one: a step pipes its programs into tee
RUN=()            # what starts the program: nothing, or the tracer
tallied() { # <command...>: run it and read its stdout's tally
  local log rc=0
  log=$(mktemp)
  # never-empty: the branch that expands RUN has counted it
  if [ "${#RUN[@]}" = 0 ]; then command "$@"; else "${RUN[@]}" "$@"; fi | tee "$log" || rc=$?
  if grep -Eq -e "$COUNTED" -e "$CHECK_LINE" "$log"; then
    echo "$*" >> "$TALLIES"
  elif [ "$rc" = 0 ]; then
    case " $* " in *" --self-test "* | *" --self-check "* | *" self-test "* | *" selftest "*)
      echo "selftest_step: NO TALLY: '$*' exited 0 and named no check it ran" >&2; rc=1 ;;
    esac
  fi
  # a summary that counts a failure and an exit of 0: the verdict was lost between the two
  if [ "$rc" = 0 ] && { grep -v '^[[:space:]]*$' "$log" || :; } | tail -n 1 | grep -E "$LOST" > /dev/null; then
    echo "selftest_step: LOST VERDICT: '$*' exited 0 and its last line counts a failure" >&2; rc=1
  fi
  rm -f "$log" || :
  return "$rc"
}
judged() { # <what> <status>: that status, or 1 for a green with no tally at all
  if [ "$2" = 0 ] && [ ! -s "$TALLIES" ]; then echo "selftest_step: NO TALLY: no program of $1 named a check it ran" >&2; set -- "$1" 1; fi
  rm -f "$TALLIES" || :
  exit "$2"
}
if [ "${1:-}" = --as ]; then
  set -o pipefail
  TALLIES=$(mktemp)
  name=$2
  shift 2
  if [ -n "${SELFTEST_TRACE:-}" ]; then RUN=(traced "$RUNNER_TEMP/selftest-trace/bg-$name.trace"); fi
  rc=0; tallied "$@" || rc=$?
  judged "$name" "$rc"
fi
tallied_step() { # <script>: the step itself, in a shell that holds these functions
  TALLIES=$(mktemp)
  python3() { tallied python3 "$@"; }
  node() { tallied node "$@"; }
  bash() { tallied bash "$@"; }
  sh() { tallied sh "$@"; }
  # a waiter reads the status of a program --as has run, and judged, already
  if grep -Eq '^[[:space:]]*bg_wait ' "$1"; then echo waiter >> "$TALLIES"; fi
  set +e # a subshell of its own, so that a step's `exit 0` still meets the line after it
  (set -e; . "$1")
  judged "this step" "$?"
}
if [ "${1:-}" = --self-test ]; then
  self=$(cd "$(dirname "$0")" && pwd)/$(basename "$0"); w=$(mktemp -d); cd "$w" || exit 2
  n=0; bad=0
  ck() { # <label> <want: 0, or words of the refusal, or `red`> <step text>
    local rc=0 ok=0
    printf '%s\n' "$3" > step.sh
    env -u SELFTEST_TRACE GITHUB_ACTION=x bash "$self" step.sh > out 2> err || rc=$?
    case $2 in
      0) [ "$rc" = 0 ] || ok=1 ;;
      red) [ "$rc" != 0 ] && ! grep -q 'NO TALLY' err || ok=1 ;;
      *) [ "$rc" = 1 ] && grep -qF "$2" err || ok=1 ;;
    esac
    n=$((n + 1)); bad=$((bad + ok))
    if [ "$ok" = 0 ]; then echo "  ok   $1"; else echo "  FAIL $1 (rc=$rc: $(head -1 err))"; fi
  }
  say() { printf 'print(%s)\n' "$2" > "$1.py"; }
  say good '"x self-test: 3 checks, 0 failed"'; say lines '"  ok   a\\nx self-test: ok"'; say none '"x self-test: 0 checks, 0 failed"'
  say word '"x self-test: ok"'; : > silent.py; echo 'print("3 checks, 1 failed"); raise SystemExit(1)' > red.py
  ck "a counted tally passes (null control)" 0 'python3 -I good.py --self-test'
  ck "a program that prints its checks one by one passes (null control)" 0 'python3 lines.py --self-test'
  ck "an emptied program is refused" 'named no check it ran' 'python3 silent.py --self-test'
  ck "zero checks are no tally" 'named no check it ran' 'python3 none.py --self-test'
  say nought '"0/12 passed"'; ck "nor are 0 of 12" 'named no check it ran' 'python3 nought.py --self-test'
  ck "the word ok alone is no tally" 'named no check it ran' 'python3 word.py --self-test'
  ck "an emptied program is refused behind a pipe" 'named no check it ran' 'python3 silent.py --self-test | tee log'
  ck "one emptied program beside a good one is refused" "silent.py --self-test' exited 0" $'python3 good.py --self-test\npython3 silent.py --self-test'
  ck "a step that runs nothing is refused" 'no program of this step' true
  ck "a step that leaves early with 0 is refused" 'no program of this step' $'exit 0\npython3 good.py --self-test'
  ck "a red self-test stays red" red 'python3 red.py --self-test'
  echo 'print("  FAIL b\nx self-test: 3 checks, 1 failed")' > lost.py; echo 'print("x self-test: 3 checks, 1 failed\nevery mutant refused: 1 checks")' > nested.py
  ck "a program that counts a failure and exits 0 is refused" 'LOST VERDICT' 'python3 lost.py --self-test'
  ck "and behind a pipe" 'LOST VERDICT' 'python3 lost.py --self-test | tee log'
  ck "a mutant run that prints a child's failures above its own summary passes (null control)" 0 'python3 nested.py --self-test'
  say keyed '"passed=7 failed=0"'; say keyedlost '"passed=7 failed=1"'
  ck "a summary of key=value pairs passes with failed=0 (null control)" 0 'python3 keyed.py --self-test'
  ck "and is refused with failed=1 and an exit of 0" 'LOST VERDICT' 'python3 keyedlost.py --self-test'
  ck "an emptied --self-check is refused" 'named no check it ran' $'python3 good.py --self-test\npython3 silent.py --self-check'
  ck "a red self-test is red behind a pipe: pipefail holds" red 'python3 red.py --self-test | tee log'
  ck "a step stops at its first failed command: -e holds" red $'false\npython3 good.py --self-test'
  ck "a step that waits for a detached self-test takes its status (null control)" 0 $'bg_wait() { return 0; }\nbg_wait x'
  ck "a step that waits for a red one is red" red $'bg_wait() { return 1; }\nbg_wait x'
  ck "what a self-test starts sees no wrapper" 0 $'python3 good.py --self-test\nbash -c "type python3; echo 1 checks" self-test > log\n! grep -q function log'
  for f in good silent lost; do
    rc=0; env -u SELFTEST_TRACE RUNNER_TEMP="$w" bash "$self" --as bg python3 $f.py --self-test > /dev/null 2>&1 || rc=$?
    n=$((n + 1)); want=$([ $f = good ] && echo 0 || echo 1)
    if [ "$rc" = "$want" ]; then echo "  ok   a detached $f self-test exits $want"; else bad=$((bad + 1)); echo "  FAIL a detached $f self-test exits $rc"; fi
  done
  rm -rf "${w:?}"
  echo "selftest_step self-test: $n checks, $bad failed"
  [ "$bad" = 0 ]; exit
fi
case "$UNTRACED" in *" ${GITHUB_ACTION:-} "*) untraced=1 ;; *) untraced= ;; esac
if [ -n "$untraced" ]; then exec bash --noprofile --norc -eo pipefail "$1"; fi
# The functions go over as text: a traced step then reads no file of its wrapper's.
step=(bash --noprofile --norc -eo pipefail -c "$(declare -p COUNTED LOST CHECK_LINE); RUN=(); $(declare -f tallied judged tallied_step); tallied_step \"\$1\"" "$1" "$1")
if [ -z "${SELFTEST_TRACE:-}" ]; then exec "${step[@]}"; fi  # never-empty: set above
traced "$RUNNER_TEMP/selftest-trace/step-${GITHUB_ACTION:-unnamed}.trace" "${step[@]}"  # never-empty: set above
