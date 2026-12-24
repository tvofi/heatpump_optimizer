#!/bin/bash
# agy_board.sh -- Read-only Antigravity orchestrator status snapshot.
# Prints: master CLAUDE.md sync state, standing daemons, undisposed board lines,
# disk headroom, resume counts, and cloud dispatcher health. Mutates nothing.
set -uo pipefail

run_with_timeout() {
  local secs="$1"; shift
  if command -v timeout >/dev/null 2>&1; then
    timeout "$secs" "$@"
  else
    "$@"
  fi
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
  mkdir -p "$sdir/state-mirror"
  printf 'RESUME TEST HEADER\n' > "$sdir/state-mirror/RESUME-CURRENT.md"

  if out=$(env -u HPO_STATE_DIR /bin/bash "$self" 2>&1); then
    echo "  FAIL refuses unset HPO_STATE_DIR"
    failed=$((failed + 1))
  else
    echo "  ok   refuses unset HPO_STATE_DIR"
    passed=$((passed + 1))
  fi

  if out=$(env HPO_STATE_DIR="$sdir" HPO_BOARD_OFFLINE=1 /bin/bash "$self" 2>&1) \
    && grep -q "RESUME TEST HEADER" <<<"$out" \
    && grep -q "=== 2. Standing Daemons (read-only) ===" <<<"$out"; then
    echo "  ok   prints status sections and resume summary offline"
    passed=$((passed + 1))
  else
    echo "  FAIL snapshot execution ($out)"
    failed=$((failed + 1))
  fi

  cleanup_self_test
  _AGY_SELFTEST_TD=""
  trap - EXIT
  printf 'agy_board self-test: %d checks, %d failed\n' $((passed + failed)) "$failed"
  [ "$failed" -eq 0 ]
}

if [ "${1:-}" = "--self-test" ]; then
  run_self_test
  exit $?
fi

S="${HPO_STATE_DIR:-}"
if [ -z "$S" ]; then
  echo "agy_board.sh: REFUSE HPO_STATE_DIR must be set" >&2
  exit 2
fi

SCRIPT_DIR=$(cd "$(dirname "$0")" && pwd)
PROOT="${HPO_PLUGIN_ROOT:-${PLUGIN_ROOT:-}}"
export PATH="$HOME/.local/state/hpo/bin:$S/venv-ci/bin:/opt/homebrew/bin:$PATH"

SYNC_PY=""
if [ -n "$PROOT" ] && [ -f "$PROOT/scripts/sync_from_claude.py" ]; then
  SYNC_PY="$PROOT/scripts/sync_from_claude.py"
elif [ -f "$SCRIPT_DIR/agy_sync_from_claude.py" ]; then
  SYNC_PY="$SCRIPT_DIR/agy_sync_from_claude.py"
fi

HEALTH_PY=""
if [ -n "$PROOT" ] && [ -f "$PROOT/scripts/agy_cloud_health.py" ]; then
  HEALTH_PY="$PROOT/scripts/agy_cloud_health.py"
elif [ -f "$SCRIPT_DIR/agy_cloud_health.py" ]; then
  HEALTH_PY="$SCRIPT_DIR/agy_cloud_health.py"
fi

echo "=== 1. Master CLAUDE.md -> Antigravity Sync ==="
if [ "${HPO_BOARD_OFFLINE:-0}" = "1" ]; then
  echo "  (offline test skip)"
elif [ -n "$SYNC_PY" ]; then
  python3 -I "$SYNC_PY" --check 2>&1 || true
else
  echo "  sync script not found"
fi

echo ""
echo "=== 2. Standing Daemons (read-only) ==="
ps_snap=$(ps -axo pid=,command= 2>/dev/null || true)
for spec in \
  "beatd|tools/audit/seat/beatd.py run" \
  "beat_extras|s14/beat_extras.sh" \
  "tick_loop|seat/tick_loop.sh" \
  "resume_sync|resume-sync/loop.sh" \
  "guard|loop-watchdog/guard.sh" \
  "wake_loop|s9/wake.sh" \
  "relayloop|relayloop" \
  "corpus_delta|corpus-delta"
do
  name="${spec%%|*}"; pat="${spec#*|}"
  pid=$(awk -v pat="$pat" 'index($0, pat) && !/ -c | -lc |awk|agy_board\.sh/ {print $1; exit}' <<<"$ps_snap")
  if [ -n "$pid" ]; then
    etime=$(ps -p "$pid" -o etime= 2>/dev/null | tr -d ' ')
    printf '  UP    %-14s pid=%-7s etime=%s\n' "$name" "$pid" "$etime"
  else
    printf '  DOWN  %-14s\n' "$name"
  fi
done

echo ""
echo "=== 3. Disk Headroom ==="
if [ -d /System/Volumes/Data ]; then
  df -h /System/Volumes/Data | awk 'NR==2{printf "  avail=%s used=%s capacity=%s\n", $4, $3, $5}'
else
  df -h "$S" | awk 'NR==2{printf "  avail=%s used=%s capacity=%s\n", $4, $3, $5}'
fi

echo ""
echo "=== 4. Undisposed Board Lines (--no-write) ==="
if [ -f "$S/r11/proto/board-undisposed/board_undisposed.py" ]; then
  ta=""
  [ -s "$HOME/.local/state/hpo/merge_train/train.pid" ] \
    && kill -0 "$(cat "$HOME/.local/state/hpo/merge_train/train.pid")" 2>/dev/null \
    && ta="--train-alive"
  (cd "$S" && run_with_timeout 20 python3 -I r11/proto/board-undisposed/board_undisposed.py \
    --digest digest/digest.txt --ledger seat-ledger.md \
    --state r11/proto/board-undisposed/state.json $ta --no-write 2>&1) || true
else
  echo "  board_undisposed.py not found"
fi

echo ""
echo "=== 5. Resume Summary ==="
if [ -f "$S/state-mirror/RESUME-CURRENT.md" ]; then
  sed -n '1,22p' "$S/state-mirror/RESUME-CURRENT.md"
elif [ -f "$S/r11/RESUME-auto.md" ]; then
  sed -n '1,22p' "$S/r11/RESUME-auto.md"
fi

echo ""
echo "=== 6. Cloud Dispatchers (heartbeats & queue) ==="
if [ "${HPO_BOARD_OFFLINE:-0}" = "1" ]; then
  echo "  (offline test skip)"
elif [ -n "$HEALTH_PY" ]; then
  run_with_timeout 15 python3 -I "$HEALTH_PY" 2>&1 || true
else
  echo "  agy_cloud_health.py not found"
fi
