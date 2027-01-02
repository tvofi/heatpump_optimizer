#!/bin/bash
# agy_compact_done.sh -- Antigravity-isolated post-compact / session-start proof verifier.
#
# Checks the same proof invariants as $HPO_STATE_DIR/hook/compact_done.sh (corpus/delta
# sha12 match, standing daemons alive, fresh relay log, overlays.sh check clean, plus
# sync check), while clearing ONLY Antigravity's own marker at $AGY_STATE_DIR/compact-owed.
set -uo pipefail

run_with_timeout() {
  local rc secs="$1"; shift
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
  local self="$0" td sdir pdir out="" sha="" passed=0 failed=0
  td=$(mktemp -d)
  _AGY_SELFTEST_TD="$td"
  trap cleanup_self_test EXIT
  sdir="$td/state"
  pdir="$td/plugin"
  mkdir -p "$sdir/hook" "$pdir/state"

  printf 'line1\nline2\nlast-anchor\n' > "$sdir/hook/corpus.txt"
  touch "$sdir/relayloop.log"
  touch "$pdir/state/compact-owed"
  sha=$(sed '$d' "$sdir/hook/corpus.txt" | shasum -a 256 | cut -c1-12)

  if out=$(env -u HPO_STATE_DIR -u PLUGIN_ROOT -u HPO_PLUGIN_ROOT -u HPO_PLUGIN_STATE_DIR /bin/bash "$self" "$sha" 2>&1); then
    echo "  FAIL refuses unset HPO_STATE_DIR"
    failed=$((failed + 1))
  else
    echo "  ok   refuses unset HPO_STATE_DIR"
    passed=$((passed + 1))
  fi

  if out=$(env HPO_STATE_DIR="$sdir" PLUGIN_ROOT="$pdir" HPO_SKIP_DAEMON_CHECK=1 HPO_SKIP_SYNC_CHECK=1 HPO_SKIP_OVERLAYS_CHECK=1 /bin/bash "$self" "deadbeef0000" 2>&1); then
    echo "  FAIL refuses mismatched sha12"
    failed=$((failed + 1))
  else
    echo "  ok   refuses mismatched sha12 and preserves compact-owed"
    passed=$((passed + 1))
  fi

  mv "$sdir/hook/corpus.txt" "$sdir/hook/corpus.txt.bak"
  if out=$(env HPO_STATE_DIR="$sdir" PLUGIN_ROOT="$pdir" HPO_SKIP_DAEMON_CHECK=1 HPO_SKIP_SYNC_CHECK=1 HPO_SKIP_OVERLAYS_CHECK=1 /bin/bash "$self" "$sha" 2>&1); then
    echo "  FAIL refuses missing corpus.txt"
    failed=$((failed + 1))
  elif [ -e "$pdir/state/compact-owed" ] && grep -q "missing or empty" <<<"$out"; then
    echo "  ok   refuses missing corpus.txt and preserves compact-owed"
    passed=$((passed + 1))
  else
    echo "  FAIL missing corpus handling ($out)"
    failed=$((failed + 1))
  fi
  mv "$sdir/hook/corpus.txt.bak" "$sdir/hook/corpus.txt"

  if out=$(env -u HPO_SKIP_DAEMON_CHECK HPO_STATE_DIR="$sdir" PLUGIN_ROOT="$pdir" HPO_SKIP_SYNC_CHECK=1 HPO_SKIP_OVERLAYS_CHECK=1 /bin/bash "$self" "$sha" 2>&1); then
    echo "  FAIL refuses missing hooks dir"
    failed=$((failed + 1))
  elif [ -e "$pdir/state/compact-owed" ] && grep -q "hooks dir not available" <<<"$out"; then
    echo "  ok   refuses missing hooks dir and preserves compact-owed"
    passed=$((passed + 1))
  else
    echo "  FAIL missing hooks dir handling ($out)"
    failed=$((failed + 1))
  fi

  mkdir -p "$pdir/hooks"
  cat > "$pdir/hooks/_common.py" <<'PY'
STANDING_DAEMONS = (("relay", "x"), ("wake", "y"))
def daemon_status_summary(req):
    return "relay=DOWN", ["relay"]
def proc_alive(name):
    return ""
PY
  if out=$(env -u HPO_SKIP_DAEMON_CHECK HPO_STATE_DIR="$sdir" PLUGIN_ROOT="$pdir" HPO_SKIP_SYNC_CHECK=1 HPO_SKIP_OVERLAYS_CHECK=1 /bin/bash "$self" "$sha" 2>&1); then
    echo "  FAIL refuses dead standing daemon"
    failed=$((failed + 1))
  elif [ -e "$pdir/state/compact-owed" ] && grep -q "standing daemon(s) down" <<<"$out"; then
    echo "  ok   refuses dead standing daemon and preserves compact-owed"
    passed=$((passed + 1))
  else
    echo "  FAIL dead daemon handling ($out)"
    failed=$((failed + 1))
  fi
  rm -rf "$pdir/hooks"

  # The three checks the arms above skip or never fail (#4623), one at a time, and both switched checks passing (null control).
  mkdir -p "$pdir/scripts" "$sdir/overlays"
  local name say want sync over
  while IFS='|' read -r name say want sync over; do
    echo "import sys; sys.exit($sync)" > "$pdir/scripts/sync_from_claude.py"
    printf 'echo "BAD overlay"; exit %s\n' "$over" > "$sdir/overlays/overlays.sh"
    [ "$want" != stale ] || touch -t 202001010000 "$sdir/relayloop.log"
    touch "$pdir/state/compact-owed"
    out=$(env -u HPO_SKIP_SYNC_CHECK -u HPO_SKIP_OVERLAYS_CHECK HPO_SKIP_DAEMON_CHECK=1 HPO_STATE_DIR="$sdir" PLUGIN_ROOT="$pdir" /bin/bash "$self" "$sha" 2>&1) && rc=0 || rc=$?
    touch "$sdir/relayloop.log"
    if [ "$want" = ok ] && [ "$rc" = 0 ] && [ ! -e "$pdir/state/compact-owed" ] \
      || { [ "$want" != ok ] && [ "$rc" != 0 ] && [ -e "$pdir/state/compact-owed" ] && grep -qF "$say" <<<"$out"; }; then
      echo "  ok   $name"; passed=$((passed + 1))
    else
      echo "  FAIL $name (rc=$rc: $out)"; failed=$((failed + 1))
    fi
  done <<'ROWS'
refuses a plugin out of sync and preserves compact-owed|plugin out of sync|no|1|0
refuses a failed overlays check and preserves compact-owed|overlays.sh check failed|no|0|1
refuses a stale relay log and preserves compact-owed|relay log older than 20 min|stale|0|0
passes with sync and overlays both checked (null control)||ok|0|0
ROWS
  rm -rf "$pdir/scripts" "$sdir/overlays"
  touch "$pdir/state/compact-owed"

  if [ -e "$pdir/state/compact-owed" ] \
    && out=$(env HPO_STATE_DIR="$sdir" PLUGIN_ROOT="$pdir" HPO_SKIP_DAEMON_CHECK=1 HPO_SKIP_SYNC_CHECK=1 HPO_SKIP_OVERLAYS_CHECK=1 /bin/bash "$self" "$sha" 2>&1) \
    && grep -q "AGY POST-COMPACT DONE" <<<"$out" \
    && [ ! -e "$pdir/state/compact-owed" ] \
    && grep -q "COMPACT-PROOF .* sha=$sha " "$sdir/seat-ledger.md"; then
    echo "  ok   valid sha12 clears compact-owed and appends seat-ledger"
    passed=$((passed + 1))
  else
    echo "  FAIL valid proof handling ($out)"
    failed=$((failed + 1))
  fi

  cleanup_self_test
  _AGY_SELFTEST_TD=""
  trap - EXIT
  printf 'agy_compact_done self-test: %d checks, %d failed\n' $((passed + failed)) "$failed"
  [ "$failed" -eq 0 ]
}

if [ "${1:-}" = "--self-test" ]; then
  run_self_test
  exit $?
fi

S="${HPO_STATE_DIR:-}"
if [ -z "$S" ]; then
  echo "agy_compact_done.sh: REFUSE HPO_STATE_DIR must be set" >&2
  exit 2
fi
PROOT="${HPO_PLUGIN_ROOT:-${PLUGIN_ROOT:-}}"
AGY_STATE_DIR="${HPO_PLUGIN_STATE_DIR:-}"
if [ -z "$AGY_STATE_DIR" ]; then
  if [ -z "$PROOT" ]; then
    echo "agy_compact_done.sh: REFUSE HPO_PLUGIN_STATE_DIR, HPO_PLUGIN_ROOT, or PLUGIN_ROOT must be set" >&2
    exit 2
  fi
  AGY_STATE_DIR="$PROOT/state"
fi

SCRIPT_DIR=$(cd "$(dirname "$0")" && pwd)
H="$S/hook"
C="$H/corpus.txt"
D="$H/corpus-delta.txt"
AGY_MARKER="$AGY_STATE_DIR/compact-owed"
fail=0

SHA="${1:-}"
if [ -s "$C" ]; then
  want=$(sed '$d' "$C" | shasum -a 256 | cut -c1-12)
  wantd="-"
  if [ -s "$D" ]; then
    IFS= read -r first_d < "$D" || first_d=""
    case "$first_d" in
      *"corpus.txt $want "*)
        wantd=$(sed '$d' "$D" | shasum -a 256 | cut -c1-12)
        ;;
    esac
  fi
  if [ -z "$SHA" ] || { [ "$SHA" != "$want" ] && [ "$SHA" != "$wantd" ]; }; then
    echo "REFUSED: sha '$SHA' matches neither $D ($wantd) nor $C ($want); read the corpus/delta to its last line."
    fail=1
  fi
else
  echo "REFUSED: $C is missing or empty."
  fail=1
fi

IFS= read -r -d '' PY_CHECK_DAEMONS <<'PY' || true
import sys
sys.path.insert(0, sys.argv[1])
import _common as C
req = tuple(x for x in C.STANDING_DAEMONS if x[0] != "wake")
summary, dead = C.daemon_status_summary(req)
wake = C.proc_alive("s9/wake.sh")
print(summary + " wake=" + ("UP:" + wake if wake else "DOWN"))
sys.exit(1 if dead else 0)
PY

if [ "${HPO_SKIP_DAEMON_CHECK:-0}" != "1" ]; then
  if [ -z "$PROOT" ] || [ ! -d "$PROOT/hooks" ]; then
    echo "REFUSED: PLUGIN_ROOT/HPO_PLUGIN_ROOT hooks dir not available"
    fail=1
  else
    d_out=$(python3 -I -c "$PY_CHECK_DAEMONS" "$PROOT/hooks" 2>&1) || {
      echo "REFUSED: standing daemon(s) down ($d_out)"
      fail=1
    }
    case "$d_out" in
      *"wake=DOWN"*) echo "WARN: agy_wake.sh / s9/wake.sh not currently armed -- re-arm in background" ;;
    esac
  fi
fi

[ -n "$(find "$S/tick.txt.relay.log" "$S/relayloop.log" -mmin -20 2>/dev/null)" ] \
  || { echo "REFUSED: relay log older than 20 min"; fail=1; }

if [ "${HPO_SKIP_SYNC_CHECK:-0}" != "1" ]; then
  SYNC_PY=""
  if [ -n "$PROOT" ] && [ -f "$PROOT/scripts/sync_from_claude.py" ]; then
    SYNC_PY="$PROOT/scripts/sync_from_claude.py"
  elif [ -f "$SCRIPT_DIR/agy_sync_from_claude.py" ]; then
    SYNC_PY="$SCRIPT_DIR/agy_sync_from_claude.py"
  fi
  if [ -z "$SYNC_PY" ] || ! python3 -I "$SYNC_PY" --check >/dev/null 2>&1; then
    echo "REFUSED: Antigravity plugin out of sync with master CLAUDE.md -- run agy_sync_from_claude.py --sync"
    fail=1
  fi
fi

IFS= read -r -d '' PY_AGY_HOSTED <<'PY' || true
import pathlib, sys, time
sys.path.insert(0, sys.argv[1])
import _common as C
if not C.proc_alive("loop-watchdog/guard.sh"):
    sys.exit(1)
if C.proc_alive("s9/wake.sh"):
    sys.exit(0)
ep_file = pathlib.Path(sys.argv[2]) / "s9" / "last_wake.epoch"
try:
    age = time.time() - int(ep_file.read_text(encoding="utf-8").strip())
except (OSError, ValueError):
    sys.exit(1)
sys.exit(0 if age <= 300 else 1)
PY

ov_tag="ok"
if [ "${HPO_SKIP_OVERLAYS_CHECK:-0}" != "1" ]; then
  if ! ov=$(run_with_timeout 180 bash "$S/overlays/overlays.sh" check 2>&1); then
    bad_ov=$(grep -vE '^(INFO|OVERLAYS CHECK|DROPPED-ACK|ORPHAN|$)' <<<"$ov" || true)
    other_bad=1
    if [ -n "$bad_ov" ] && ! grep -qvE '^DOWN (loop-watchdog|return-watch|design-watch|pr-owner-check|board-undisposed) \(loop\) HOSTED:' <<<"$bad_ov"; then
      other_bad=0
    fi
    agy_hosted_ok=0
    if [ "$other_bad" = 0 ]; then
      if [ "${HPO_SKIP_DAEMON_CHECK:-0}" = "1" ]; then
        agy_hosted_ok=1
      elif [ -n "$PROOT" ] && python3 -I -c "$PY_AGY_HOSTED" "$PROOT/hooks" "$S" >/dev/null 2>&1; then
        agy_hosted_ok=1
      fi
    fi
    if [ "$agy_hosted_ok" = 1 ]; then
      ov_tag="ok-agy-hosted"
      echo "INFO: loop-watchdog HOSTED satisfied by Antigravity agy_wake.sh + guard.sh"
    else
      echo "REFUSED: overlays.sh check failed:"
      if [ -n "$bad_ov" ]; then
        sed -n '1,20p' <<<"$bad_ov"
      else
        tail -n 20 <<<"$ov"
      fi
      fail=1
    fi
  fi
else
  ov_tag="skipped"
fi

if [ "$fail" = 0 ]; then
  now=$(date -u +%FT%TZ)
  rm -f "$AGY_MARKER"
  if [ -d "$S" ]; then
    printf 'COMPACT-PROOF %s seat=antigravity sha=%s corpus=ok overlays=%s daemons=ok\n' "$now" "$SHA" "$ov_tag" >> "$S/seat-ledger.md"
  fi
  echo "AGY POST-COMPACT DONE $now (sha=$SHA overlays=$ov_tag)"
fi
exit "$fail"
