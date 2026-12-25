#!/bin/bash
# wait_for.sh <file> [<log>]: up to 270 s for <file> to exist; prints DONE or WAITING, then the last three lines of <log>. Call it with your
# tool's timeout at 295000 ms, and as a command of its own: with tail, ls, cat, ps or grep beside it the routing guard counts it as a search and
# refuses it after a few. It also sends your heartbeat (none once you have posted done).
# It reads your inbox at its start and half way, and says STOP or NOTE at once. On STOP the runs you started are ended and RESULT.md is published
# as it stands (seat_comms.sh halt): then end your session, claim nothing more.
C=$HOME/seat_comms.sh
box() { # a command from the orchestrator, or nothing; an old seat_comms.sh, or none, has no peek and says nothing
  local o; grep -q '^peek()' "$C" 2>/dev/null || return 0
  o=$(cd "$(sed -n 's/^COMMS_REPO=//p' "$HOME/.seatcomms.env" 2>/dev/null)" 2>/dev/null && timeout 40 bash "$C" peek 2>/dev/null) || return 0
  [ -n "$o" ] || return 0; printf '%s\n' "$o"
  if printf '%s\n' "$o" | grep -E '^(STOP|RESUME)' | tail -1 | grep -q '^STOP'; then
    ( cd "$(sed -n 's/^COMMS_REPO=//p' "$HOME/.seatcomms.env")" && nohup bash "$C" halt "$(printf '%s\n' "$o" | sed -n 's/^STOP *//p' | tail -1)" >/dev/null 2>&1 </dev/null & )
    echo "Your runs are being ended and RESULT.md is published as it stands. End your session now; claim no other job."
  fi
  exit 0
}
beat() { # detached, so that a slow push does not lengthen the wait
  local t; t=$(sed -n 's/^SEAT_TOPIC=//p' "$HOME/.seatcomms.env" 2>/dev/null); [ -n "$t" ] && [ -f "$C" ] && [ ! -e "${COMMS_STATE:-$HOME/.seatcomms-$t}/done" ] || return 0
  ( cd "$(sed -n 's/^COMMS_REPO=//p' "$HOME/.seatcomms.env")" && nohup timeout 200 bash "$C" hb "waits for ${1##*/}" >/dev/null 2>&1 </dev/null & ); }
log() { # <log>: its last three lines, a progress line's last state, 300 characters each
  [ -n "${1:-}" ] || return 0; [ -s "$1" ] || { echo "(nothing in $1 yet)"; return 0; }
  tail -c 6000 "$1" | tr '\r' '\n' | grep -v '^[[:space:]]*$' | tail -n 3 | cut -c1-300; }
end=$(( $(date +%s) + ${WAIT_FOR_S:-270} )); half=$(( end - ${WAIT_FOR_S:-270} / 2 )); box; beat "$1"
while [ "$(date +%s)" -lt "$end" ]; do [ -e "$1" ] && { echo "DONE $1"; log "${2:-}"; exit 0; }
  [ "$half" = 0 ] || [ "$(date +%s)" -lt "$half" ] || { half=0; box; }; sleep "${WAIT_FOR_STEP:-5}"; done
echo "WAITING $1 $(date -u +%T)"; log "${2:-}"
