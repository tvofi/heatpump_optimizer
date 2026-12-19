#!/bin/bash
# agy_wake.sh -- Antigravity reactive wake runner.
#
# Launch via Antigravity `run_command` with WaitMsBeforeAsync=500, IsDaemon=false.
# Runs one cycle of the shared `$HPO_STATE_DIR/s9/wake.sh` and exits with its
# output + exit code so the harness wakes the orchestrator turn automatically.
set -uo pipefail

first_nonblank() {
  local line=""
  while IFS= read -r line; do
    case "$line" in
      *[!$' \t\r']*)
        printf '%.160s' "$line"
        return 0
        ;;
    esac
  done <<<"$1"
  return 0
}

_AGY_SELFTEST_TD=""
cleanup_self_test() {
  [ -z "${_AGY_SELFTEST_TD:-}" ] || rm -rf "$_AGY_SELFTEST_TD"
}

run_self_test() {
  local self="$0" td sdir out="" passed=0 failed=0
  td=$(mktemp -d)
  _AGY_SELFTEST_TD="$td"
  trap cleanup_self_test EXIT
  sdir="$td/state"
  mkdir -p "$sdir"

  if out=$(env -u HPO_STATE_DIR /bin/bash "$self" 2>&1); then
    echo "  FAIL refuses unset HPO_STATE_DIR"
    failed=$((failed + 1))
  else
    echo "  ok   refuses unset HPO_STATE_DIR"
    passed=$((passed + 1))
  fi

  if out=$(env HPO_STATE_DIR="$sdir" /bin/bash "$self" 2>&1); then
    echo "  FAIL refuses missing s9/wake.sh"
    failed=$((failed + 1))
  else
    echo "  ok   refuses missing s9/wake.sh"
    passed=$((passed + 1))
  fi

  mkdir -p "$sdir/s9"
  cat > "$sdir/s9/wake.sh" <<'EOF'
#!/bin/bash
printf '\n  DIGEST NEW-LINE 1\nsecond line\n'
exit 0
EOF
  chmod +x "$sdir/s9/wake.sh"

  if out=$(env HPO_STATE_DIR="$sdir" /bin/bash "$self" 2>&1) \
    && grep -q "AGY_WAKE .* (rc=0):   DIGEST NEW-LINE 1" <<<"$out" \
    && grep -q "second line" <<<"$out"; then
    echo "  ok   runs wake.sh and emits AGY_WAKE banner + full output"
    passed=$((passed + 1))
  else
    echo "  FAIL wake banner output ($out)"
    failed=$((failed + 1))
  fi

  cleanup_self_test
  _AGY_SELFTEST_TD=""
  trap - EXIT
  printf 'agy_wake self-test: %d checks, %d failed\n' $((passed + failed)) "$failed"
  [ "$failed" -eq 0 ]
}

if [ "${1:-}" = "--self-test" ]; then
  run_self_test
  exit $?
fi

S="${HPO_STATE_DIR:-}"
if [ -z "$S" ]; then
  echo "agy_wake.sh: REFUSE HPO_STATE_DIR must be set" >&2
  exit 2
fi
export PATH="$HOME/.local/state/hpo/bin:$S/venv-ci/bin:/opt/homebrew/bin:$PATH"

if [ ! -f "$S/s9/wake.sh" ]; then
  echo "AGY-WAKE ERROR: $S/s9/wake.sh not found"
  exit 1
fi

out=$(/bin/bash "$S/s9/wake.sh" 2>&1)
rc=$?
first=$(first_nonblank "$out")
printf '=== AGY_WAKE %s (rc=%d): %s ===\n' "$(date -u +%FT%TZ)" "$rc" "${first:-empty}"
printf '%s\n' "$out"
exit "$rc"
