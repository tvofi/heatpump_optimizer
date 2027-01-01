#!/usr/bin/env bash
# seat.sh: one finder seat in its own cloud session (round 13). The orchestrator's tool; it writes under $HOME and the seat's own refs only.
#   seat.sh setup <seat> <box> <isolated 0|1> <tip>   starts the preparation in the background, returns at once
#   seat.sh wait                                      waits at most 220 s; prints READY, BLOCKED or WAIT
#   seat.sh finish <report dir>                       checkpoint, report check, and on a clean check the return
#   seat.sh save <report dir>                         a progress save of the report directory
set -uo pipefail
B=9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; E=$HOME/.boxcomms.env
cmd=${1:?}; shift
prep() {
  local seat=$1 box=$2 iso=$3 tip=$4 s
  cd "$REPO" || return 1
  # main's history and the release tags only: the archive tags are tens of thousands
  git config remote.origin.tagOpt --no-tags
  git fetch -q --unshallow --no-tags origin main 2>/dev/null || git fetch -q --no-tags origin main
  git fetch -q --no-tags origin 'refs/tags/v*:refs/tags/v*' 'refs/tags/audit-r13-baseline:refs/tags/audit-r13-baseline'
  git fetch -q origin "$B" "$tip" || return 1
  git config user.name hpo-fixer; git config user.email 70032254+tvofi@users.noreply.github.com
  git checkout -q --detach "$B" || return 1
  bash "$HOME/box_comms.sh" init || return 1
  bash tools/audit/seat/cloud-setup.sh --check > "$HOME/setup-check.log" 2>&1 || { tail -3 "$HOME/setup-check.log"; return 1; }
  REPO="$REPO" bash "$HOME/prepare_box.sh" > "$HOME/prepare.out" 2>&1 || REPO="$REPO" bash "$HOME/prepare_box.sh" > "$HOME/prepare.out" 2>&1 || { tail -8 "$HOME/prepare.out"; return 1; }
  git show "$tip:base.b64" | base64 -d > "$HOME/base.tar" || return 1
  [ "$(sha256sum < "$HOME/base.tar" | cut -c1-64)" = 7c1b68edc35f117ab9bec2cf08cf46f5d720f1b60a9c7204714079909ed5ad8c ] || { echo "base.tar: wrong sum"; return 1; }
  tar -x -C "$HOME/audit-r13-baseline" -f "$HOME/base.tar" && rm -f "$HOME/base.tar" || return 1
  bash "$HOME/box_comms.sh" status "$seat" running
  [ -f "$HOME/.boxcomms-r13-$seat/tree/seats/$seat/REPORT.json" ] && echo "earlier work of this seat: $HOME/.boxcomms-r13-$seat/tree/seats/$seat" > "$HOME/earlier.txt"
  tail -1 "$HOME/prepare.out"
}
case $cmd in
  setup)
    REPO=$(git rev-parse --show-toplevel); export REPO
    printf 'BOX=%s\nHOMEBOX=%s\nREFSUF=\nROUND=13\nREPO=%s\nCOMMS_REPO=%s\n' "$1" "$2" "$REPO" "$REPO" > "$E"
    git fetch -q origin "$4" || exit 1
    for f in box_comms.sh seat_comms.sh check_report.mjs; do git show "$4:$f" > "$HOME/$f"; done
    git show "$4:prepare-$2.sh" > "$HOME/prepare_box.sh"
    s=; [ "$3" = 1 ] && s=$1
    sed -i -e "s/^SEATS=.*/SEATS=\"$s\"/" "$HOME/prepare_box.sh"
    case $1 in D14-*) ;; *) sed -i -e 's/ D14=1;/ D14=0;/' "$HOME/prepare_box.sh" ;; esac
    mkdir -p "$HOME/prompts"; git show "$4:SEAT-$1.md" > "$HOME/prompts/SEAT-$1.md"
    # the standard two-way line of every cloud seat (tvofi, 2026-11-16), topic r13-finder-<seat>
    ROUND=13 bash "$HOME/seat_comms.sh" init "finder-$1" || echo "comms init failed: go on, and name it in the report"
    rm -f "$HOME/seat.rc"
    ( trap '' HUP; prep "$@" > "$HOME/seat.log" 2>&1; echo $? > "$HOME/seat.rc" ) < /dev/null > /dev/null 2>&1 &
    echo "started; now: bash \$HOME/seat.sh wait" ;;
  wait)
    . "$E"
    for i in $(seq 1 44); do [ -s "$HOME/seat.rc" ] && break; sleep 5; done
    if [ ! -s "$HOME/seat.rc" ]; then echo "WAIT not ready yet: run it again"; exit 0; fi
    if [ "$(cat "$HOME/seat.rc")" = 0 ]; then
      echo "READY your task: $HOME/prompts/SEAT-$BOX.md ($(wc -c < "$HOME/prompts/SEAT-$BOX.md") bytes)"
      [ ! -s "$HOME/earlier.txt" ] || cat "$HOME/earlier.txt"
    else
      { echo "setup failed"; tail -12 "$HOME/seat.log"; } | tee "$HOME/.boxcomms-r13-$BOX/tree/BLOCKED.md"; bash "$HOME/box_comms.sh" heartbeat BLOCKED; echo BLOCKED; exit 1
    fi ;;
  bg)
    # bg <name> <command...>: run detached, no time limit; log, pid and exit status in $HOME/work/
    n=${1:?name}; shift; mkdir -p "$HOME/work"; W=$HOME/work/$n
    [ -s "$W.pid" ] && [ ! -s "$W.rc" ] && kill -0 "$(cat "$W.pid")" 2>/dev/null && { echo "RUNNING already: $n"; exit 1; }
    rm -f "$W.rc"; date +%s > "$W.start"
    ( trap '' HUP; "$@" > "$W.log" 2>&1; echo $? > "$W.rc" ) < /dev/null > /dev/null 2>&1 &
    echo $! > "$W.pid"; echo "STARTED $n; log $W.log; its end is reported as RUN-ENDED by the heartbeat" ;;
  vital)
    # one line that proves work: every run's state, log lines and last line; saved files; processor load
    o="load $(cut -d' ' -f1 /proc/loadavg 2>/dev/null || echo '?')"
    for p in "$HOME"/work/*.pid; do [ -e "$p" ] || continue; n=$(basename "$p" .pid); W=$HOME/work/$n
      if [ -s "$W.rc" ]; then st="ended rc=$(cat "$W.rc")"; elif kill -0 "$(cat "$p")" 2>/dev/null; then st="running $(( ($(date +%s) - $(cat "$W.start")) / 60 ))m"; else st="LOST"; fi
      o="$o; $n $st lines=$(wc -l < "$W.log" 2>/dev/null | tr -d ' ') last=$(tail -1 "$W.log" 2>/dev/null | tr -cd '[:print:]' | cut -c1-80)"; done
    echo "$o" ;;
  watch)
    # watch: under Monitor. The standard loop of seat_comms.sh (beat, inbox every 2 minutes, CMD lines) with, beside it,
    # a beat every 5 minutes that says what the runs do, a line per run that ended or got lost, and a TICK every 30 minutes
    . "$E"; k=0; mkdir -p "$HOME/work"
    bash "$HOME/seat_comms.sh" loop 600 & lp=$!; trap 'kill $lp 2>/dev/null' EXIT
    while [ ! -f "$HOME/finished" ]; do
      if [ $((k % 5)) = 0 ]; then v=$(bash "$HOME/seat.sh" vital); bash "$HOME/seat_comms.sh" hb "$v" > /dev/null 2>&1 || true; fi
      for p in "$HOME"/work/*.pid; do [ -e "$p" ] || continue; n=$(basename "$p" .pid); W=$HOME/work/$n; [ "$(cat "$W.told" 2>/dev/null)" = "$(cat "$p")" ] && continue
        if [ -s "$W.rc" ]; then echo "RUN-ENDED $n rc=$(cat "$W.rc") log $W.log"; cat "$p" > "$W.told"
        elif ! kill -0 "$(cat "$p")" 2>/dev/null; then echo "RUN-LOST $n: start it again from its saved lines"; cat "$p" > "$W.told"; fi; done
      k=$((k + 1)); [ $((k % 30)) = 0 ] && echo "TICK $v"
      sleep "${WATCH_SECS:-60}"
    done ;;
  reply) bash "$HOME/seat_comms.sh" hb "REPLY $*" > /dev/null && echo sent ;;
  save) . "$E"; bash "$HOME/box_comms.sh" checkpoint "$BOX" "$1" ;;
  finish)
    . "$E"; T="$HOME/.boxcomms-r13-$BOX/tree"
    [ -s "$1/REPORT.json" ] || { echo "REFUSED no REPORT.json in $1"; exit 1; }
    bash "$HOME/box_comms.sh" checkpoint "$BOX" "$1" || exit 1
    node "$HOME/check_report.mjs" --repo "$REPO" --round 13 --seat "$BOX" --report "$1/REPORT.json" > "$T/CHECK.txt" 2>&1; rc=$?
    n=$(cat "$HOME/finish.n" 2>/dev/null || echo 0); n=$((n + 1)); echo $n > "$HOME/finish.n"
    short=$(python3 -I - "$1/REPORT.json" <<'PY'
import json, sys
for x in json.load(open(sys.argv[1])).get("coverage", []):
    try: u, e = int(x["universe"]), int(x["examined"])
    except (KeyError, TypeError, ValueError): continue
    if e < u: print(f"{x.get('step')}: {e} of {u} cells examined")
PY
)
    c=$(cat "$HOME/finish.cover" 2>/dev/null || echo 0)
    if [ -n "$short" ] && [ $c -lt 2 ]; then
      echo $((c + 1)) > "$HOME/finish.cover"; echo $((n - 1)) > "$HOME/finish.n"
      echo "NOT FINISHED YET (your work so far is saved):"; echo "$short"
      echo "The owner's rule: every finder covers the whole universe of its steps. There is no time limit and no token limit on this seat. Go on with the cells not reached, the ones a user meets most first: extend your harness so that one run covers many cells, run in parallel up to the cores of this machine, drive the states you left out. A cell may stay unreached only with a concrete obstacle that you tried and name. Save after each block of work, update the report, then run finish again."
      exit 1
    fi
    if [ $rc != 0 ] && [ $n -lt 3 ]; then
      cat "$T/CHECK.txt"; echo "REFUSED (try $n of 3): do what the lines name, then run finish again"; exit 1
    fi
    [ $rc = 0 ] || echo "returned with the lines above open after 3 tries" >> "$T/CHECK.txt"
    bash "$HOME/box_comms.sh" status "$BOX" reported && bash "$HOME/box_comms.sh" collect "refs/heads/handoff/audit-r13-find-$HOMEBOX" && bash "$HOME/box_comms.sh" done && { touch "$HOME/finished"; bash "$HOME/seat_comms.sh" done returned || true; } && echo "RETURNED: your work is done" ;;
  *) echo "seat.sh: unknown command $cmd" >&2; exit 2 ;;
esac
