#!/usr/bin/env bash
# The hook self-tests' payload-pipe race (R11-HOTFIX-STOP-SELFCHECK). A
# self-test that drives its hook as `printf PAYLOAD | <hook>` under
# `set -o pipefail` measures the PIPELINE's status, which is the last failing
# member's. Where the hook exits before reading stdin, the printf can lose the
# race to the reader's exit and take SIGPIPE: rc 141 where the hook returned 0.
# Main went red that way at 1059c04a, "Stop .claude/hooks/stop-selfcheck.sh 28
# passed, 1 failed", with no change to the hook since the green run before it.
#
#   bash dev/audit/harnesses/r11_hook_payload_pipe_race.sh <tree> late
#   bash dev/audit/harnesses/r11_hook_payload_pipe_race.sh <tree> plain
#   bash dev/audit/harnesses/r11_hook_payload_pipe_race.sh <tree> natural [RUNS]
#
# <tree> is a checkout (a worktree at the SHA to measure); every hook it runs
# is <tree>'s own, from <tree> as the working directory.
#
# Arm `late` is the perturbation: an exported `printf` function, which bash
# prefers over the builtin in every child, sleeps LATE_S seconds before it
# writes an argument beginning `{` (a hook payload) into a pipe. That models
# the writer descheduled past the reader's exit, which the runner did by chance. Every
# other printf is the builtin, unchanged. It runs each of the four hooks'
# `--self-test` and prints each one's FAIL lines and tally.
# Arm `plain` is its null control: the same run, no shim.
# Arm `natural` uses no model: it runs the Stop hook's wired command, read from
# <tree>'s settings.json, RUNS times from a directory holding no hook, fed by a
# pipe, and counts the statuses (the unperturbed race rate on this box).
# It then runs the same RUNS fed by a here-string, its null control (no writer process).
#
# Prints `RESULT failed_cases=N` (late, plain) or `RESULT rc141_runs=N` with
# `RESULT runs=N` and `RESULT herestring_nonzero_runs=N` (natural).
set -uo pipefail
TREE=${1:?usage: $0 <tree> late|plain|natural [RUNS]}
ARM=${2:-late}
LATE_S=${LATE_S:-0.2}
cd "$TREE" || exit 9

case "$ARM" in
  late|plain)
    if [ "$ARM" = late ]; then
      printf() {
        local a
        for a in "$@"; do
          case "$a" in '{'*) [ -p /dev/stdout ] && sleep "$LATE_S"; break;; esac
        done
        builtin printf "$@"
      }
      export LATE_S
      export -f printf
    fi
    failed=0
    for h in session-start pre-edit pre-bash stop-selfcheck; do
      out=$(bash ".claude/hooks/$h.sh" --self-test 2>&1)
      builtin printf '%s: %s\n' "$h" "$(builtin printf '%s\n' "$out" | tail -1)"
      builtin printf '%s\n' "$out" | grep '^  FAIL' || true
      n=$(builtin printf '%s\n' "$out" | grep -c '^  FAIL')
      failed=$((failed + n))
    done
    builtin printf 'RESULT failed_cases=%s\n' "$failed"
    ;;
  natural)
    RUNS=${3:-3000}
    CMD=$(python3 -c 'import json, sys; print(json.load(open(sys.argv[1]))["hooks"]["Stop"][0]["hooks"][0]["command"])' \
          .claude/settings.json)
    E=$(mktemp -d) || exit 9
    declare -A rc
    for _ in $(seq 1 "$RUNS"); do
      (cd "$E" && printf '{}' | CLAUDE_PROJECT_DIR="$E" sh -c "$CMD" >/dev/null 2>&1)
      r=$?; rc[$r]=$(( ${rc[$r]:-0} + 1 ))
    done
    hs=0
    for _ in $(seq 1 "$RUNS"); do
      (cd "$E" && CLAUDE_PROJECT_DIR="$E" sh -c "$CMD" >/dev/null 2>&1 <<<'{}') || hs=$((hs + 1))
    done
    rmdir "$E"
    for k in "${!rc[@]}"; do printf 'rc=%s runs=%s\n' "$k" "${rc[$k]}"; done
    printf 'RESULT runs=%s\n' "$RUNS"
    printf 'RESULT rc141_runs=%s\n' "${rc[141]:-0}"
    printf 'RESULT herestring_nonzero_runs=%s\n' "$hs"
    ;;
  *) echo "unknown arm: $ARM" >&2; exit 9 ;;
esac
