#!/bin/bash
# hpo_exec.sh -- Antigravity seat-environment bash wrapper for tvofi/heatpump_optimizer.
#
# Replaces CLAUDE_ENV_FILE hooks (hpo-seat-python.sh + hpo-git-identity.sh)
# and enforces bash execution with fail-closed state/repo environment variables.
#
# Usage:
#   bash tools/audit/seat/hpo_exec.sh '<bash command>'
#   bash tools/audit/seat/hpo_exec.sh -- <prog> [args...]
#   bash tools/audit/seat/hpo_exec.sh --env-only
#   bash tools/audit/seat/hpo_exec.sh --self-test
set -uo pipefail

_AGY_SELFTEST_TD=""
cleanup_self_test() {
  [ -z "${_AGY_SELFTEST_TD:-}" ] || rm -rf "$_AGY_SELFTEST_TD"
}

run_self_test() {
  local self="$0" td sdir rdir want out="" rc=0 passed=0 failed=0
  td=$(mktemp -d)
  _AGY_SELFTEST_TD="$td"
  trap cleanup_self_test EXIT
  sdir="$td/state"
  rdir="$td/repo"
  mkdir -p "$sdir" "$rdir"

  out=$(env -u HPO_STATE_DIR HPO_REPO="$rdir" /bin/bash "$self" --env-only 2>&1)
  cmd_rc=$?
  if [ "$cmd_rc" -eq 2 ] && grep -qF "hpo_exec.sh: REFUSE HPO_STATE_DIR must be set" <<<"$out"; then
    echo "  ok   refuses unset HPO_STATE_DIR"
    passed=$((passed + 1))
  else
    echo "  FAIL refuses unset HPO_STATE_DIR (rc=$cmd_rc out=$out)"
    failed=$((failed + 1))
  fi

  out=$(env -u HPO_REPO -u HPO_REPO_DIR HPO_STATE_DIR="$sdir" /bin/bash "$self" --env-only 2>&1)
  cmd_rc=$?
  if [ "$cmd_rc" -eq 2 ] && grep -qF "hpo_exec.sh: REFUSE HPO_REPO or HPO_REPO_DIR must be set" <<<"$out"; then
    echo "  ok   refuses unset HPO_REPO/HPO_REPO_DIR"
    passed=$((passed + 1))
  else
    echo "  FAIL refuses unset HPO_REPO/HPO_REPO_DIR (rc=$cmd_rc out=$out)"
    failed=$((failed + 1))
  fi

  unset CLAUDE_CODE_SESSION_ID CLAUDE_CODE_REMOTE_SESSION_ID HPO_SEAT_ID  # each arm names its own
  if out=$(env -u HPO_REPO_DIR HPO_STATE_DIR="$sdir" HPO_REPO="$rdir" /bin/bash "$self" --env-only 2>&1) \
    && grep -q "GIT_AUTHOR=tvofi <70032254+tvofi@users.noreply.github.com>" <<<"$out" \
    && grep -q "HPO_STATE_DIR=$sdir" <<<"$out"; then
    echo "  ok   --env-only prints configured paths and tvofi identity"
    passed=$((passed + 1))
  else
    echo "  FAIL --env-only output mismatch ($out)"
    failed=$((failed + 1))
  fi

  want="tvofi $(python3 -I -c 'import hashlib; print(hashlib.sha256(b"9759c17b").hexdigest()[:12])')"
  out=$(env HPO_SEAT_ID=9759c17b-1111 HPO_STATE_DIR="$sdir" HPO_REPO="$rdir" /bin/bash "$self" 'echo "$GIT_AUTHOR_NAME|$GIT_COMMITTER_NAME"' 2>&1)
  if [ "$out" = "$want|$want" ]; then
    echo "  ok   HPO_SEAT_ID puts the conversation's hash behind both names"
    passed=$((passed + 1))
  else
    echo "  FAIL HPO_SEAT_ID puts the conversation's hash behind both names ($out)"
    failed=$((failed + 1))
  fi

  . "$(dirname -- "$self")/seat_name.sh"
  for want in "no id" absent fails slow; do
    if [ "$want" = "no id" ]; then set -- HPO_SEAT_ID=fixer-tariff-1; else set -- "HPO_SEATS_PY=$(seat_name_fake "$want" "$td")"; fi
    out=$(env "$@" HPO_STATE_DIR="$sdir" HPO_REPO="$rdir" /bin/bash "$self" 'echo "ran as $GIT_AUTHOR_NAME|$GIT_COMMITTER_NAME"; exit 7' 2>&1)
    cmd_rc=$?
    if [ "$cmd_rc" -eq 7 ] && grep -qx "ran as tvofi|tvofi" <<<"$out" && [ "$(grep -c '^seat name: .* plain name tvofi' <<<"$out")" = 1 ]; then
      echo "  ok   no hash to give ($want): the command runs as tvofi, and one line says so"
      passed=$((passed + 1))
    else
      echo "  FAIL no hash to give ($want): the command runs as tvofi (rc=$cmd_rc out=$out)"
      failed=$((failed + 1))
    fi
  done

  if out=$(env -u HPO_REPO HPO_STATE_DIR="$sdir" HPO_REPO_DIR="$rdir" /bin/bash "$self" -- echo ok-exec 2>&1) \
    && [ "$out" = "ok-exec" ]; then
    echo "  ok   -- executes command with HPO_REPO_DIR fallback"
    passed=$((passed + 1))
  else
    echo "  FAIL -- command execution ($out)"
    failed=$((failed + 1))
  fi

  cleanup_self_test
  _AGY_SELFTEST_TD=""
  trap - EXIT
  printf 'hpo_exec self-test: %d checks, %d failed\n' $((passed + failed)) "$failed"
  [ "$failed" -eq 0 ] || rc=1
  return "$rc"
}

if [ "${1:-}" = "--self-test" ]; then
  run_self_test
  exit $?
fi

if [ -z "${HPO_STATE_DIR:-}" ]; then
  echo "hpo_exec.sh: REFUSE HPO_STATE_DIR must be set" >&2
  exit 2
fi
REPO_VAL="${HPO_REPO:-${HPO_REPO_DIR:-}}"
if [ -z "$REPO_VAL" ]; then
  echo "hpo_exec.sh: REFUSE HPO_REPO or HPO_REPO_DIR must be set" >&2
  exit 2
fi

export HPO_STATE_DIR
export HPO_REPO="$REPO_VAL"
export HPO_REPO_DIR="${HPO_REPO_DIR:-$REPO_VAL}"
export HPO_TYPING_PYTHON="${HPO_TYPING_PYTHON:-$HOME/.local/state/hpo/venv-ha/bin/python}"

HPO_BIN="$HOME/.local/state/hpo/bin"
VENV_BIN="$HPO_STATE_DIR/venv-ci/bin"
export PATH="$HPO_BIN:$VENV_BIN:/opt/homebrew/bin:$PATH"
if [ -x "$VENV_BIN/python3" ]; then
  export PYTHON="$VENV_BIN/python3"
elif [ -x "$HPO_BIN/python3" ]; then
  export PYTHON="$HPO_BIN/python3"
fi

# Identity pin (hpo-git-identity): tvofi numbered noreply, never overridden by stale shell env, with
# this session's hash behind it (seat_name.sh; an Antigravity seat gives HPO_SEAT_ID)
. "$(dirname -- "$0")/seat_name.sh" && seat_name tvofi
export GIT_AUTHOR_NAME="$SEAT_WHO"
export GIT_AUTHOR_EMAIL="70032254+tvofi@users.noreply.github.com"
export GIT_COMMITTER_NAME="$SEAT_WHO"
export GIT_COMMITTER_EMAIL="70032254+tvofi@users.noreply.github.com"

if [ "${1:-}" = "--env-only" ]; then
  printf 'HPO_STATE_DIR=%s\nHPO_REPO=%s\nPYTHON=%s\nPATH=%s\nGIT_AUTHOR=%s <%s>\n' \
    "$HPO_STATE_DIR" "$HPO_REPO" "${PYTHON:-unset}" "$PATH" "$GIT_AUTHOR_NAME" "$GIT_AUTHOR_EMAIL"
  exit 0
fi

if [ "${1:-}" = "--" ]; then
  shift
  exec "$@"
fi

if [ "$#" -eq 0 ]; then
  echo "usage: hpo_exec.sh '<command>' | hpo_exec.sh -- <prog> [args...] | hpo_exec.sh --env-only | hpo_exec.sh --self-test" >&2
  exit 2
fi

exec /bin/bash -c "$*"
