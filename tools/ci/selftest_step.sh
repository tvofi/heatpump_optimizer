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
UNTRACED=" scope strace launch drift absorb unread "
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
COUNTED='(^|[^0-9.])[1-9][0-9]*(/[0-9]+)? (checks?|pins|passed|arms|check\(s\)|assertion\(s\)|probe\(s\)|gated step\(s\))([^a-z]|$)|(^| )passed=[1-9]'
CHECK_LINE='^[[:space:]]*(ok|PASS|killed)([[:space:]]|$)'
TALLIES=$(mktemp) # a line per program that showed one: a file, because a step pipes its programs into tee
RUN=()            # what starts the program: nothing, or the tracer
tallied() { # <command...>: run it and read its stdout's tally
  local log rc=0
  log=$(mktemp)
  if [ "${#RUN[@]}" = 0 ]; then command "$@"; else "${RUN[@]}" "$@"; fi | tee "$log" || rc=$?
  if grep -Eq "$COUNTED" "$log" || grep -Eq "$CHECK_LINE" "$log"; then
    echo "$*" >> "$TALLIES"
  elif [ "$rc" = 0 ]; then
    case " $* " in *" --self-test "* | *" self-test "* | *" selftest "*)
      echo "selftest_step: NO TALLY: '$*' exited 0 and named no check it ran" >&2; rc=1 ;;
    esac
  fi
  rm -f "$log"
  return "$rc"
}
judged() { # <what> <status>: that status, or 1 for a green with no tally at all
  if [ "$2" = 0 ] && [ ! -s "$TALLIES" ]; then echo "selftest_step: NO TALLY: no program of $1 named a check it ran" >&2; set -- "$1" 1; fi
  rm -f "$TALLIES"
  exit "$2"
}
if [ "${1:-}" = --as ]; then
  set -o pipefail
  name=$2
  shift 2
  if [ -n "${SELFTEST_TRACE:-}" ]; then RUN=(traced "$RUNNER_TEMP/selftest-trace/bg-$name.trace"); fi
  rc=0; tallied "$@" || rc=$?
  judged "$name" "$rc"
fi
if [ "${1:-}" = --tallied-step ]; then # <script>: the step itself, in the shell the lines below start
  python3() { tallied python3 "$@"; }
  node() { tallied node "$@"; }
  bash() { tallied bash "$@"; }
  set +e # a subshell of its own, so that a step's `exit 0` still meets the line after it
  (set -e; . "$2")
  judged "this step" "$?"
fi
case "$UNTRACED" in *" ${GITHUB_ACTION:-} "*) untraced=1 ;; *) untraced= ;; esac
if [ -n "$untraced" ]; then exec bash --noprofile --norc -eo pipefail "$1"; fi
step=(bash --noprofile --norc -eo pipefail "${BASH_SOURCE[0]}" --tallied-step "$1")
if [ -z "${SELFTEST_TRACE:-}" ]; then exec "${step[@]}"; fi
traced "$RUNNER_TEMP/selftest-trace/step-${GITHUB_ACTION:-unnamed}.trace" "${step[@]}"
