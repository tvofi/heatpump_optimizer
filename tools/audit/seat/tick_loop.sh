#!/bin/bash
# tick_loop.sh [--once] [--interval SECONDS] [--out FILE] [--sweep] [-- <orchestrator_tick.py args>]
# tick_loop.sh --self-test
#
# The tick's driver loop (the round-10 orchestrator, tvofi approved,
# 2026-10-18). Each pass, in order:
#   1. `cloud_relay.sh pass --confirm` (a relayed verdict is posted with no hand step), when the tree carries cloud_relay.sh (#2419). Before
#      that lands the step is skipped and the banner says so, so the tick still runs.
#      The relay runs detached under a holder of the flock <out>.relay.lock, so two
#      relay passes never overlap, and the pass waits for it at most
#      HPO_TICK_RELAY_WAIT seconds (default 30). A relay still in flight then is
#      left running, never killed (its update_pr.sh may be mid-push), and reported
#      relay=running; a pass that finds one in flight starts none. A relay pass that
#      ran 27+ min (update_pr.sh's prepr, #2525) left the board 66+ min stale while
#      this loop ran them serially (r10-tick-relay-decouple).
#   2. orchestrator_tick.py with the given args. The board goes to --out (default
#      $HPO_STATE_DIR/tick.txt, written whole then renamed, so a reader never sees
#      half a board).
#   0. Before both, the freshness check (P14, s5-batch1): `git fetch -q origin main` in
#      the checkout this script runs from, and behind = the commits in HEAD..origin/main
#      touching tools/audit/seat, tools/pr or tools/audit/carry_audit.py (the code the loop
#      runs). Past HPO_TICK_STALE_BOUND (default 25), or on any commit touching tick_loop.sh
#      or cloud_relay.sh, the loop restarts. With the relay lock free and the tree clean, it
#      checks out origin/main -- detached, or for a branch-backed checkout holding no commit
#      outside origin/main (worktree_gc.sh leaves those), `checkout -B <its branch> origin/main`.
#      It runs `bash -n` on the new tick_loop.sh and execs it with the same arguments, between
#      passes, at most once per pass, never a fast-forward in place (bash reads a running script
#      as it goes). A branch with commits of its own is never moved. When it cannot, one
#        TICK-STALE <utc> code=<sha7> behind=<n>: <why>; the relay and sweep arms are skipped
#      line precedes the banner, the arms that act are skipped (relay=stale) and the board
#      is still written: never exit, never act from stale code. A stale state persisting into
#      a second consecutive pass (counted in <out>.stale) also ends the board with this line.
#
#        -> OWED relay-skipped code=<sha7> behind=<n>: <why> (stale <k> consecutive passes)
#
#      That way the board says what only the loop log said (S14-TICK-STALE-SILENT: ~4 h of relay
#      dark over three episodes); one stale pass (a relay holding the lock) raises none. A failed
#      fetch is behind=unknown and the pass runs as before. HPO_TICK_CODE_DIR replaces the checkout.
# One banner line per pass on stdout.
#   TICK-PASS <utc> relay=<ok|rc=N|running|absent|stale> tick=<rc> code=<sha7|none> behind=<n|unknown> out=<file>
# The relay's output is printed when it is reaped. One that finished after its
# pass's wait is reaped by the next pass, with its own line before that banner.
#   TICK-RELAY <utc> relay=<ok|rc=N> started=<utc>
#
# THE RELAY GAP (S14-RELAY-CADENCE). In the sleep between passes the loop reaps a finished
# relay (its TICK-RELAY line). It starts the next one under the same lock once
# HPO_TICK_RELAY_GAP seconds (default 120, digits only) have passed since that relay ended,
# so a relay that ends early does not sit idle until the next tick pass (7 min observed).
# The tick keeps --interval: a tick pass costs ~290 core API calls, a relay pass far fewer.
# A stale pass starts none in its sleep; a relay still in flight is left alone.
# A failing relay pass is reported and the tick still runs; a failing tick is
# reported and the loop goes on. The loop drives; the tick itself stays read-only.
#   3. --sweep only (R10-FLOW-AUTOTRAIN; off by default, and the first live sweep
#      runs with the orchestrator watching), the merge train's slow backstop: the
#      first pass, then the first pass HPO_TICK_SWEEP_EVERY seconds (default 1800)
#      after the last sweep, stamped in <out>.sweep.at. `merge_train.py sweep`
#      holds while the ledger holds an open train-stop. Else it `add`s every head the
#      queue builder admits that no sweep added at that head. It adds them into
#      the live train's next batch, or a train.sh --bot-prs --approval-carry --pre-flight
#      it starts when none is live, never a second (merge_train.py's SWEEP block).
#      Loading is bus.sh's post's job, at each merge verdict; this catches a head
#      that missed it. Its output goes to <out>.sweep.log and one line follows the banner:
#        TICK-SWEEP <utc> rc=<rc> <the sweep's last line: SWEEP HELD|REFUSED|DONE ...>
#      HPO_SWEEP_MANDATE, when set, is passed as the train's --mandate; HPO_TICK_SWEEP_CMD
#      replaces the command (the self-test's stub).
# Then one `heartbeat.sh --once` pushes heartbeat/orchestrator with the pass line
# (no --out path), so a stop is visible off the host. A failed push prints
# `HEARTBEAT NOT PUSHED: <reason>` and the loop goes on (HPO_TICK_HEARTBEAT replaces it).
# --interval defaults to 300 (the five-minute GitHub poll). Run it detached
# (daemonize.py): a background task dies at two hours. HPO_TICK_RELAY and
# HPO_TICK_CMD replace the relay script and the tick command (the self-test's stubs).
# --self-test re-runs itself before anything else runs, under env -i with no caller variable carried
# at all. It sets PATH to a literal of system directories and this bash's own, HOME and TMPDIR fresh
# (below). So nothing a caller exports, nor anything computed from it, reaches a row, and no list of
# names has to keep up with what a row reads. Its rows run from --self-test-rows, the internal
# entry, and from nowhere else: the barrier fails closed. A --self-test still here was not replaced
# by the re-exec -- a caller's function named exec (exported, or defined by a BASH_ENV file)
# shadowed the builtin, or the exec failed. It then refuses, rc 1, no row run, before any other
# command name is looked up. The refusal is an expansion error, which runs no command a function
# could shadow and ends a non-interactive bash.
case ${1:-} in --self-test) exec /usr/bin/env -i PATH="/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin:${BASH%/*}" "$BASH" "$0" --self-test-rows "${@:2}" ;; esac  # mut:selftest-envi
case ${1:-} in --self-test) refused=; refused=${refused:?--self-test refused: the env -i re-exec did not replace this process (a caller function named exec?); no row ran} ;; esac  # mut:selftest-failclosed
# pr_args.sh's self-test bound, taken inside the cleaned environment: the rows re-exec once through
# pr_bounded (a session of their own, PR_SELFTEST_SECONDS's default deadline, reaped on exit) before
# their scratch HOME is made; PR_BOUND, which pr_bounded sets, guards the second entry. A bound that
# does not take (pr_args.sh absent, pr_bounded not replacing this process) refuses: no unbounded row.
case ${1:-} in --self-test-rows) [ -n "${PR_BOUND:-}" ] || { . "$(dirname -- "$0")/pr_args.sh" && pr_bounded tick_loop "$BASH" "$0" "$@"; echo "tick_loop self-test: refused: pr_args.sh's bound did not take (pr_args.sh missing or pr_bounded failed); no row ran" >&2; exit 1; } ;; esac  # mut:selftest-bound
set -uo pipefail
case ${1:-} in --self-test-rows)  # the rows' HOME and TMPDIR: fresh, the caller's never
  SELFTEST_TMP=$(mktemp -d) || exit 1; export HOME=$SELFTEST_TMP/home TMPDIR=$SELFTEST_TMP/tmp
  mkdir "$HOME" "$TMPDIR" || exit 1 ;; esac
HERE=$(cd "$(dirname -- "$0")" && pwd)
# The seat bin dir (seat_venv.sh --install-shims; $HPO_STATE_DIR/bin) goes first on the
# PATH every child inherits -- orchestrator_tick.py, cloud_relay.sh, the sweep's train --
# so their gh is the logging shim (GH-BUCKET-SPENDER-UNLOGGED: the tick was ~21% of a
# spent bucket, unlogged). Once: a restart's exec inherits it already first.
SEAT_BIN=${HPO_STATE_DIR:-$HOME/.local/state/hpo}/bin
case $PATH in "$SEAT_BIN":*) ;; *) PATH=$SEAT_BIN:$PATH ;; esac  # mut:seatbin
export PATH

# The relay holder: takes <out>.relay.lock (flock, non-blocking; 75 when held), runs
# the relay with its output in <out>.relay.log, then writes "<rc> <started-utc>" to
# <out>.relay.rc. Only this process holds the lock fd, so it frees on the holder's
# exit however that comes. 76: a finished relay's rc is not yet reaped; start none.
RELAY_HOLDER='import fcntl, os, subprocess, sys, time
os.setpgid(0, 0)  # own process group: a group signal to the stopped loop leaves an in-flight relay to write its rc
r = sys.argv[1]
f = open(r + ".lock", "a")
try: fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
except BlockingIOError: sys.exit(75)
if os.path.exists(r + ".rc"): sys.exit(76)
t = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
with open(r + ".log", "w") as log:
    rc = subprocess.call(sys.argv[2:], stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT)
with open(r + ".rc.part", "w") as o: o.write("%d %s %d\n" % (rc, t, int(time.time())))
os.replace(r + ".rc.part", r + ".rc")'

# The relay lock is free: rc 0 (the holder's flock, tried and released at once).
LOCK_FREE='import fcntl, sys
f = open(sys.argv[1], "a")
try: fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
except BlockingIOError: sys.exit(1)'
CODE_PATHS=(tools/audit/seat tools/pr tools/audit/carry_audit.py)
SELF_PATHS=(tools/audit/seat/tick_loop.sh tools/audit/seat/cloud_relay.sh)

behind_count() { # <checkout> <paths...>: the commits in HEAD..origin/main touching the paths
  local d=$1; shift
  git -C "$d" rev-list --count HEAD..origin/main -- "$@" 2>/dev/null
}

fresh_check() { # <out>: sets code, behind and stale (the acting arms are skipped); may exec the new loop
  local top self why bound=${HPO_TICK_STALE_BOUND:-25} br own
  case $bound in ''|*[!0-9]*) bound=25 ;; esac
  code=none behind=unknown stale=
  top=$(git -C "${HPO_TICK_CODE_DIR:-$HERE}" rev-parse --show-toplevel 2>/dev/null) || return 0
  code=$(git -C "$top" rev-parse --short=7 HEAD 2>/dev/null) || code=none
  git -C "$top" fetch -q origin main 2>/dev/null || return 0
  # never-empty: CODE_PATHS is the literal three-path list above
  behind=$(behind_count "$top" "${CODE_PATHS[@]}") || { behind=unknown; return 0; }  # mut:paths
  [ "$behind" -gt 0 ] || return 0
  self=$(behind_count "$top" "${SELF_PATHS[@]}") || self=1  # never-empty: SELF_PATHS is the literal two-path list above
  [ "$behind" -gt "$bound" ] || [ "$self" -gt 0 ] || return 0  # mut:bound
  stale=1
  # A branch-backed checkout (worktree_gc.sh removes clean old detached worktrees) restarts on its own
  # branch when it holds no commit outside origin/main; one with commits of its own is never moved.
  br=$(git -C "$top" symbolic-ref -q --short HEAD 2>/dev/null) || br=
  [ -z "$br" ] || own=$(git -C "$top" rev-list --count origin/main..HEAD 2>/dev/null) || own=unknown
  if [ -n "${HPO_TICK_RESTARTED:-}" ]; then why="restarted once this pass"
  elif ! python3 -I -c "$LOCK_FREE" "$1.relay.lock"; then why="a relay is in flight (the lock is held)"  # mut:lock
  elif [ -n "$br" ] && [ "$own" != 0 ]; then why="the branch $br holds $own commit(s) origin/main lacks; it is never moved"  # mut:branchown
  elif [ -n "$(git -C "$top" status --porcelain --untracked-files=no)" ]; then why="the tree is dirty"  # mut:dirty
  elif ! git -C "$top" show origin/main:tools/audit/seat/tick_loop.sh | bash -n 2>/dev/null; then  # mut:syntax
    why="bash -n refuses origin/main's tick_loop.sh"
  elif ! if [ -n "$br" ]; then git -C "$top" checkout -q -B "$br" origin/main; else git -C "$top" checkout -q --detach origin/main; fi; then  # mut:branchrestart
    why="the checkout failed"
  else
    printf 'TICK-RESTART %s code=%s behind=%s -> %s\n' "$(date -u +%FT%TZ)" "$code" "$behind" \
      "$(git -C "$top" rev-parse --short=7 HEAD)"
    HPO_TICK_RESTARTED=1 exec bash "$top/tools/audit/seat/tick_loop.sh" ${ARGV[@]+"${ARGV[@]}"}  # mut:exec
  fi
  stale_why=$why
  printf 'TICK-STALE %s code=%s behind=%s: %s; the relay and sweep arms are skipped\n' \
    "$(date -u +%FT%TZ)" "$code" "$behind" "$why"
}

relay_reap() { # <r> [late]: print a finished relay's output; sets rrc and relay_ended (its end epoch). 1: nothing to reap
  local r=$1 st en
  [ -f "$r.rc" ] || return 1
  read -r rrc st en < "$r.rc"
  case $en in ''|*[!0-9]*) en=$(date +%s) ;; esac; relay_ended=$en  # an rc from before the end field: ended by now
  cat "$r.log" 2>/dev/null; rm -f "$r.rc"
  [ "$rrc" = 0 ] && rrc=ok || rrc="rc=$rrc"
  [ -z "${2:-}" ] || printf 'TICK-RELAY %s relay=%s started=%s\n' "$(date -u +%FT%TZ)" "$rrc" "$st"
}

relay_start() { # <r> <relay> [late]: start the relay detached, wait for it at most the bound; sets rrc
  local r=$1 relay=$2 hp hrc k=0 wait=${HPO_TICK_RELAY_WAIT:-30}
  case $wait in ''|*[!0-9]*) wait=30 ;; esac
  relay_ended=
  python3 -I -c "$RELAY_HOLDER" "$r" bash "$relay" pass --confirm </dev/null >/dev/null 2>&1 & hp=$!  # mut:confirm
  while kill -0 "$hp" 2>/dev/null && [ $k -lt $((wait * 10)) ]; do sleep 0.1; k=$((k + 1)); done
  if kill -0 "$hp" 2>/dev/null; then rrc=running; return 0; fi  # mut:detach
  wait "$hp"; hrc=$?
  case $hrc in
    0) relay_reap "$r" ${3:-} || rrc="rc=lost" ;;
    75) rrc=running ;;
    *) rrc="rc=holder-$hrc" ;;
  esac
}

relay_gap_sleep() { # <out> <seconds>: the inter-pass sleep, starting the next relay HPO_TICK_RELAY_GAP s after one ends
  local r=$1.relay end=$(( $(date +%s) + $2 )) gap=${HPO_TICK_RELAY_GAP:-120} relay=${HPO_TICK_RELAY:-$HERE/cloud_relay.sh} rrc
  case $gap in ''|*[!0-9]*) gap=120 ;; esac
  # Overlay TICK-GAP: with no relay in the tree there is nothing to look for each second, and each look is two processes.
  if [ ! -f "$relay" ]; then sleep "$2"; return 0; fi
  while [ "$(date +%s)" -lt "$end" ]; do
    if [ -z "$last_stale" ] && [ -f "$relay" ]; then
      [ ! -f "$r.rc" ] || relay_reap "$r" late
      if [ -n "$relay_ended" ] && [ $(( $(date +%s) - relay_ended )) -ge "$gap" ] && python3 -I -c "$LOCK_FREE" "$r.lock"; then
        relay_start "$r" "$relay" late  # mut:gapstart
      fi
    fi
    sleep 1
  done
}

sweep_pass() { # <out>: one merge-train sweep when one is due; prints its TICK-SWEEP line
  local log=$1.sweep.log at=$1.sweep.at src last every=${HPO_TICK_SWEEP_EVERY:-1800}
  case $every in ''|*[!0-9]*) every=1800 ;; esac
  last=$(cat "$at" 2>/dev/null); case $last in ''|*[!0-9]*) last=0 ;; esac
  [ $(( $(date +%s) - last )) -ge "$every" ] || return 0  # mut:due
  date +%s > "$at"
  if [ -n "${HPO_TICK_SWEEP_CMD:-}" ]; then $HPO_TICK_SWEEP_CMD > "$log" 2>&1; src=$?
  else python3 "$HERE/merge_train.py" sweep ${HPO_SWEEP_MANDATE:+--mandate "$HPO_SWEEP_MANDATE"} > "$log" 2>&1; src=$?; fi
  printf 'TICK-SWEEP %s rc=%s %s\n' "$(date -u +%FT%TZ)" "$src" "$(tail -n 1 "$log")"
}

tick_pass() { # <out> [tick args...]: one pass; prints the banner
  local out=$1 relay rrc trc tmp now code behind stale stale_why sn g; shift
  relay=${HPO_TICK_RELAY:-$HERE/cloud_relay.sh}
  # GH-BUCKET-SPENDER-UNLOGGED: a pass whose children's gh is not the shim spends unlogged.
  g=$(command -v gh)
  [ -n "$g" ] && sed -n '2{p;q;}' "$g" 2>/dev/null | grep -qxF '# hpo-gh-shim' \
    || printf 'TICK-GH %s gh=%s: not the seat gh shim; this pass'"'"'s gh calls are not logged (seat_venv.sh --install-shims %s)\n' \
      "$(date -u +%FT%TZ)" "${g:-none}" "$SEAT_BIN"
  mkdir -p "$(dirname -- "$out")"
  fresh_check "$out"
  last_stale=$stale
  if [ -n "$stale" ]; then
    rrc=stale  # mut:skip
    sn=$(cat "$out.stale" 2>/dev/null); case $sn in ''|*[!0-9]*) sn=0 ;; esac; sn=$((sn + 1)); echo "$sn" > "$out.stale"
  elif [ -f "$relay" ]; then
    relay_start "$out.relay" "$relay"
    # 76: an earlier pass's relay finished after its wait; reap it, then start this pass's.
    [ "$rrc" = rc=holder-76 ] && { relay_reap "$out.relay" late; relay_start "$out.relay" "$relay"; }  # mut:reap
  else
    rrc=absent
  fi
  [ -n "$stale" ] || rm -f "$out.stale"
  tmp="$out.part.$$"
  if [ -n "${HPO_TICK_CMD:-}" ]; then $HPO_TICK_CMD "$@" > "$tmp" 2>&1; trc=$?
  else python3 "$HERE/orchestrator_tick.py" "$@" > "$tmp" 2>&1; trc=$?; fi
  [ -z "$stale" ] || [ "$sn" -lt 2 ] || printf -- '-> OWED relay-skipped code=%s behind=%s: %s (stale %s consecutive passes)\n' \
    "$code" "$behind" "$stale_why" "$sn" >> "$tmp"  # mut:staleowed
  mv -f "$tmp" "$out"
  now=$(date -u +%FT%TZ)
  printf 'TICK-PASS %s relay=%s tick=%s code=%s behind=%s out=%s\n' "$now" "$rrc" "$trc" "$code" "$behind" "$out"
  [ -z "$sweep" ] || [ -n "$stale" ] || sweep_pass "$out"  # mut:sweep
  # The andon: one heartbeat push per pass, bounded, its failure printed and never fatal.
  timeout 60 bash "${HPO_TICK_HEARTBEAT:-$HERE/heartbeat.sh}" --once --message "TICK-PASS $now relay=$rrc tick=$trc code=$code behind=$behind"  # mut:heartbeat
  [ $? = 0 ] || echo "HEARTBEAT NOT PUSHED: heartbeat.sh did not finish cleanly"
}

tick_loop_self_test() ( # [--nested]: the rows; --nested (a row's own run) skips the block that nests
  local t f=0 n=0 out nested=
  case ${1:-} in '') ;; --nested) nested=1 ;; *) echo "tick_loop self-test: unknown argument $1"; return 2 ;; esac
  # A row's verdict is its reader's. Under pipefail a `grep -q` that leaves at its match can kill
  # the printf feeding it (141), and the row reads a match as none. This is prepr.sh's PIPE_GREP_Q
  # class, seen here under load as one stray FAIL in a different row each time.
  set +o pipefail  # mut:selftest-pipefail
  t=$(mktemp -d) || { echo "tick_loop self-test: no temporary directory"; return 1; }
  ck() { n=$((n + 1)); if [ "$2" = 0 ]; then echo "  ok   $1"; else f=$((f + 1)); echo "  FAIL $1"; fi; }
  # A nested run prints what its rows start from, and at its end what each stub row saw (the poison
  # row below reads both for a caller's value).
  [ -z "$nested" ] || { env | sed 's/^/  env: /'; echo "  argv: $0 $*"; }
  # 2 MB after the match makes the SIGPIPE certain: with pipefail on, this row reads its match as none.
  out=$(head -c 2097152 /dev/zero | tr '\0' x)
  printf 'MATCH\n%s\n' "$out" | grep -q '^MATCH$'
  ck "a row's verdict is its reader's: a grep -q that leaves at its match, its writer killed mid-write, still reads the match" $?
  # The rows run under pr_args.sh's bound: PR_BOUND set and a session of their own (pr_bounded's setsid).
  # A nested run is exempt: offline_spy.py's entry is --self-test-rows with the outer PR_BOUND inherited.
  if [ -z "$nested" ] && [ -r "/proc/$$/stat" ]; then
    [ "${PR_BOUND:-}" = 1 ] && [ "$(sed 's/.*) //' "/proc/$$/stat" | cut -d ' ' -f 4)" = "$$" ]
    ck "the rows run under pr_args.sh's self-test bound: PR_BOUND set, a session of their own" $?
  elif [ -z "$nested" ]; then echo "  skip the bound row: no /proc on this host to read a session id"; fi
  printf '#!/bin/bash\n{ env; echo "argv: $0 $*"; } >> "%s/envdump"; echo "relay $*" >> "%s/order"; exit "${RELAY_RC:-0}"\n' "$t" "$t" > "$t/relay.sh"
  printf '#!/bin/bash\n{ env; echo "argv: $0 $*"; } >> "%s/envdump"; echo "tick $*" >> "%s/order"; echo BOARD; exit "${TICK_RC:-0}"\n' "$t" "$t" > "$t/tick.sh"
  chmod +x "$t/tick.sh"
  printf '#!/bin/bash\n{ env; echo "argv: $0 $*"; } >> "%s/envdump"; echo "hb $*" >> "%s/hb"; exit "${HB_RC:-0}"\n' "$t" "$t" > "$t/hb.sh"
  export HPO_TICK_HEARTBEAT=$t/hb.sh
  # No row reads or moves the caller's checkout: an extra TICK-STALE from a branch behind
  # origin/main, a restart's checkout of a detached one. Before the first row, the repository a
  # caller's environment names is dropped (a git hook exports GIT_DIR, which outranks -C) and
  # every row but the freshness rows, which name their own clone, runs from no checkout.
  . "$HERE/../../../tests/throwaway_git.sh" && throwaway_git_env || return 1  # mut:selftest-gitenv
  mkdir "$t/nogit"; export HPO_TICK_CODE_DIR=$t/nogit GIT_CEILING_DIRECTORIES=$t  # mut:selftest-nocheckout
  # The seat bin dir under a scratch state dir, holding a gh that carries the shim marker,
  # so a host whose gh is not the shim (CI's) prints no TICK-GH line in the rows below.
  mkdir -p "$t/state/bin" "$t/bare/bin"; export HPO_STATE_DIR=$t/state
  printf '#!/bin/sh\n# hpo-gh-shim\nexit 0\n' > "$t/state/bin/gh"; chmod +x "$t/state/bin/gh"
  # GH-BUCKET-SPENDER-UNLOGGED: the children run with the seat bin dir first on PATH.
  printf '#!/bin/bash\nprintf "%%s\\n" "$PATH" > "%s/path"; command -v gh > "%s/gh"; echo BOARD\n' "$t" "$t" > "$t/pathtick.sh"
  out=$(HPO_TICK_RELAY=$t/absent.sh HPO_TICK_CMD="bash $t/pathtick.sh" bash "$0" --once --out "$t/b.txt")
  case $(cat "$t/path") in "$t/state/bin:"*) [ "$(cat "$t/gh")" = "$t/state/bin/gh" ] && ! printf '%s\n' "$out" | grep -q '^TICK-GH' ;; *) false ;; esac
  ck "the tick's child PATH starts with the seat bin dir, whose gh shim it finds; no TICK-GH line" $?
  out=$(PATH="$t/state/bin:$PATH" HPO_TICK_RELAY=$t/absent.sh HPO_TICK_CMD="bash $t/pathtick.sh" bash "$0" --once --out "$t/b.txt")
  [ "$(tr ':' '\n' < "$t/path" | grep -cx "$t/state/bin")" = 1 ]
  ck "a PATH already led by the seat bin dir (a restart's exec) is not prepended twice" $?
  # A plain gh of the row's own leads the PATH: the caller's may be the seat shim (a live seat's
  # is, and the lines above put its state dir's bin first before this self-test began).
  printf '#!/bin/sh\nexit 0\n' > "$t/bare/gh"; chmod +x "$t/bare/gh"
  out=$(PATH="$t/bare:$PATH" HPO_STATE_DIR=$t/bare HPO_TICK_RELAY=$t/absent.sh HPO_TICK_CMD="bash $t/pathtick.sh" bash "$0" --once --out "$t/b.txt")  # mut:selftest-plaingh
  g=$(cat "$t/gh"); printf '%s\n' "$out" | grep -Eq "^TICK-GH [0-9T:-]+Z gh=${g:-none}: not the seat gh shim" \
    && [ "$(printf '%s\n' "$out" | grep -c '^TICK-')" = 2 ]
  ck "a seat bin dir with no gh shim: one TICK-GH flag line naming the gh found, beside the banner" $?
  out=$(HPO_TICK_RELAY=$t/relay.sh HPO_TICK_CMD="bash $t/tick.sh" bash "$0" --once --out "$t/b.txt" -- --only PRS)
  [ "$(cat "$t/order")" = "relay pass --confirm
tick --only PRS" ] && [ "$(cat "$t/b.txt")" = BOARD ] \
    && printf '%s\n' "$out" | grep -Eq '^TICK-PASS [0-9T:-]+Z relay=ok tick=0 code=none behind=unknown out=' && [ "$(printf '%s\n' "$out" | wc -l | tr -d ' ')" = 1 ]
  ck "--once: one pass, cloud_relay.sh pass --confirm first, then the tick with its args; one banner" $?
  rm -f "$t/order"
  out=$(HPO_TICK_RELAY=$t/absent.sh HPO_TICK_CMD="bash $t/tick.sh" bash "$0" --once --out "$t/b.txt")
  [ "$(cat "$t/order")" = "tick " ] && printf '%s\n' "$out" | grep -q 'relay=absent tick=0'
  ck "null control: no cloud_relay.sh in the tree (before #2419) skips the relay and still ticks" $?
  rm -f "$t/order"
  out=$(RELAY_RC=3 TICK_RC=1 HPO_TICK_RELAY=$t/relay.sh HPO_TICK_CMD="bash $t/tick.sh" bash "$0" --once --out "$t/b.txt")
  grep -q '^tick' "$t/order" && printf '%s\n' "$out" | grep -q 'relay=rc=3 tick=1'
  ck "a failing relay pass is reported and the tick still runs; the tick's status is reported" $?
  # A relay slower than the interval (update_pr.sh's prepr, #2525) must not hold the board.
  printf '#!/bin/bash\necho start >> "%s/slow"; sleep "${RELAY_SLEEP:-0}"; echo done >> "%s/slow"; echo SLOW-LOG\n' "$t" "$t" > "$t/slow.sh"
  # No wall-clock bound: the pass is back, its board written, while the 6 s relay has not finished
  # (a bound in whole seconds over a pass that already waits one failed on a loaded host).
  rm -f "$t/order" "$t/b.txt" "$t/slow"
  out=$(RELAY_SLEEP=6 HPO_TICK_RELAY_WAIT=1 HPO_TICK_RELAY=$t/slow.sh HPO_TICK_CMD="bash $t/tick.sh" bash "$0" --once --interval 3 --out "$t/b.txt")
  ! grep -qx done "$t/slow" 2>/dev/null && [ "$(cat "$t/b.txt" 2>/dev/null)" = BOARD ] && printf '%s\n' "$out" | grep -q 'relay=running tick=0'
  ck "a relay slower than the interval does not delay the board; the banner says relay=running" $?
  out=$(RELAY_SLEEP=6 HPO_TICK_RELAY_WAIT=1 HPO_TICK_RELAY=$t/slow.sh HPO_TICK_CMD="bash $t/tick.sh" bash "$0" --once --out "$t/b.txt")
  [ "$(cat "$t/slow")" = start ] && printf '%s\n' "$out" | grep -q 'relay=running tick=0' && [ "$(grep -c '^tick' "$t/order")" = 2 ]
  ck "a pass that finds the relay in flight starts none (no overlap) and still ticks" $?
  k=0; while [ "$(tail -n 1 "$t/slow")" != done ] && [ $k -lt 150 ]; do sleep 0.1; k=$((k + 1)); done
  [ "$(cat "$t/slow")" = "start
done" ]
  ck "the in-flight relay was left to finish after its loop exited, never killed" $?
  k=0; while [ ! -f "$t/b.txt.relay.rc" ] && [ $k -lt 50 ]; do sleep 0.1; k=$((k + 1)); done
  out=$(HPO_TICK_RELAY=$t/slow.sh HPO_TICK_CMD="bash $t/tick.sh" bash "$0" --once --out "$t/b.txt")
  printf '%s\n' "$out" | grep -Eq '^TICK-RELAY [0-9T:-]+Z relay=ok started=[0-9T:-]+Z$' \
    && [ "$(printf '%s\n' "$out" | grep -c SLOW-LOG)" = 2 ] && printf '%s\n' "$out" | grep -q 'relay=ok tick=0' \
    && [ "$(grep -c start "$t/slow")" = 2 ] && [ ! -f "$t/b.txt.relay.rc" ]
  ck "null control: the late relay is reaped with its log next pass, and a fast relay reports ok" $?
  # A group TERM to the loop (a stop of its process group) must leave an in-flight relay to write its rc.
  rm -f "$t/g.txt" "$t/g.txt.relay.rc"
  RELAY_SLEEP=4 HPO_TICK_RELAY_WAIT=1 HPO_TICK_RELAY=$t/slow.sh HPO_TICK_CMD="bash $t/tick.sh" \
    python3 -I -c 'import os, sys; os.setpgid(0, 0); os.execvp("bash", ["bash"] + sys.argv[1:])' "$0" --once --out "$t/g.txt" > "$t/g.log" 2>&1 &
  gp=$!; sleep 2.5; kill -TERM -- "-$gp" 2>/dev/null; wait "$gp" 2>/dev/null
  k=0; while [ ! -f "$t/g.txt.relay.rc" ] && [ $k -lt 100 ]; do sleep 0.1; k=$((k + 1)); done
  [ -f "$t/g.txt.relay.rc" ]
  ck "a TERM to the loop's process group leaves the in-flight relay to write its rc" $?
  # S14-RELAY-CADENCE: a relay that ends during the sleep is followed by the next after HPO_TICK_RELAY_GAP s, no tick between.
  # Wall-clock rows (about 10 s): the outer run alone, as the nesting block is, so the nested copies stay inside the step's bound.
  if [ -z "$nested" ]; then
  rm -f "$t/order" "$t/gap.txt"*
  out=$(HPO_TICK_RELAY_GAP=1 HPO_TICK_RELAY_WAIT=2 HPO_TICK_RELAY=$t/relay.sh HPO_TICK_CMD="bash $t/tick.sh" timeout 4 bash "$0" --interval 60 --out "$t/gap.txt")
  [ "$(sed -n 1,3p "$t/order")" = "relay pass --confirm
tick 
relay pass --confirm" ] && [ "$(grep -c '^tick' "$t/order")" = 1 ] && printf '%s\n' "$out" | grep -Eq '^TICK-RELAY [0-9T:-]+Z relay=ok started='
  ck "a relay that ends during the sleep is followed by another after the gap, with no tick pass between" $?
  rm -f "$t/slow" "$t/order" "$t/gap.txt"*
  out=$(RELAY_SLEEP=5 HPO_TICK_RELAY_GAP=1 HPO_TICK_RELAY_WAIT=1 HPO_TICK_RELAY=$t/slow.sh HPO_TICK_CMD="bash $t/tick.sh" timeout 4 bash "$0" --interval 60 --out "$t/gap.txt")
  [ "$(cat "$t/slow")" = start ] && [ "$(cat "$t/order")" = "tick " ]
  ck "null control: a relay still in flight at the gap starts none" $?
  k=0; while [ ! -f "$t/gap.txt.relay.rc" ] && [ $k -lt 80 ]; do sleep 0.1; k=$((k + 1)); done
  fi
  # Stubbed and --once, so a mutant that accepts the interval cannot loop on the real tick.
  HPO_TICK_RELAY=$t/absent.sh HPO_TICK_CMD="bash $t/tick.sh" bash "$0" --once --interval x --out "$t/b.txt" > "$t/e" 2>&1
  [ $? = 2 ] && grep -q 'interval' "$t/e"
  ck "a non-numeric --interval refuses" $?
  rm -f "$t/hb"
  out=$(HPO_TICK_RELAY=$t/absent.sh HPO_TICK_CMD="bash $t/tick.sh" bash "$0" --once --out "$t/b.txt")
  [ "$(wc -l < "$t/hb" | tr -d ' ')" = 1 ] \
    && grep -Eq '^hb --once --message TICK-PASS [0-9T:-]+Z relay=absent tick=0 code=none behind=unknown$' "$t/hb"
  ck "each pass calls the heartbeat once, with the pass line (no --out path)" $?
  out=$(HB_RC=1 HPO_TICK_RELAY=$t/absent.sh HPO_TICK_CMD="bash $t/tick.sh" bash "$0" --once --out "$t/b.txt"); rc=$?
  [ $rc = 0 ] && printf '%s\n' "$out" | grep -q '^HEARTBEAT NOT PUSHED' && printf '%s\n' "$out" | grep -q 'tick=0'
  ck "a failing heartbeat is printed, never silent, and the loop still exits cleanly" $?
  # --sweep (R10-FLOW-AUTOTRAIN): one sweep per due pass, after the banner; never without the flag.
  printf '#!/bin/bash\necho sweep >> "%s/order"; echo "  ADDED #7"; echo "SWEEP ${SWEEP_WORD:-DONE}: x"; exit "${SWEEP_RC:-0}"\n' "$t" > "$t/sweep.sh"
  rm -f "$t/order"
  out=$(HPO_TICK_SWEEP_CMD="bash $t/sweep.sh" HPO_TICK_RELAY=$t/absent.sh HPO_TICK_CMD="bash $t/tick.sh" bash "$0" --once --sweep --out "$t/b.txt")
  [ "$(cat "$t/order")" = "tick 
sweep" ] && printf '%s\n' "$out" | sed -n 2p | grep -Eq '^TICK-SWEEP [0-9T:-]+Z rc=0 SWEEP DONE: x$' \
    && [ "$(printf '%s\n' "$out" | wc -l | tr -d ' ')" = 2 ] && grep -q 'ADDED #7' "$t/b.txt.sweep.log"
  ck "--sweep: one sweep after the tick, its last line after the banner, its whole output in <out>.sweep.log" $?
  rm -f "$t/order"
  out=$(HPO_TICK_SWEEP_CMD="bash $t/sweep.sh" HPO_TICK_RELAY=$t/absent.sh HPO_TICK_CMD="bash $t/tick.sh" bash "$0" --once --sweep --out "$t/b.txt")
  [ "$(cat "$t/order")" = "tick " ] && ! printf '%s\n' "$out" | grep -q TICK-SWEEP
  ck "--sweep: the next pass inside the interval sweeps nothing (the slow backstop)" $?
  rm -f "$t/order"
  out=$(HPO_TICK_SWEEP_EVERY=0 HPO_TICK_SWEEP_CMD="bash $t/sweep.sh" HPO_TICK_RELAY=$t/absent.sh HPO_TICK_CMD="bash $t/tick.sh" bash "$0" --once --sweep --out "$t/b.txt")
  [ "$(cat "$t/order")" = "tick 
sweep" ] && printf '%s\n' "$out" | grep -q '^TICK-SWEEP '
  ck "null control: a pass once the interval has passed sweeps again" $?
  rm -f "$t/order"
  out=$(HPO_TICK_SWEEP_CMD="bash $t/sweep.sh" HPO_TICK_RELAY=$t/absent.sh HPO_TICK_CMD="bash $t/tick.sh" bash "$0" --once --out "$t/b.txt")
  [ "$(cat "$t/order")" = "tick " ] && ! printf '%s\n' "$out" | grep -q TICK-SWEEP
  ck "null control: without --sweep no sweep runs (the default loop adds nothing and starts no train)" $?
  out=$(HPO_TICK_SWEEP_EVERY=0 SWEEP_WORD="REFUSED queue" SWEEP_RC=2 HPO_TICK_SWEEP_CMD="bash $t/sweep.sh" HPO_TICK_RELAY=$t/absent.sh HPO_TICK_CMD="bash $t/tick.sh" bash "$0" --once --sweep --out "$t/b.txt"); rc=$?
  [ $rc = 0 ] && printf '%s\n' "$out" | grep -q '^TICK-SWEEP .* rc=2 SWEEP REFUSED queue: x$' && printf '%s\n' "$out" | grep -q 'tick=0'
  ck "a refused sweep is reported with its rc and the pass still completes" $?
  # The real script against a bare remote: a pass moves the ref.
  throwaway_git_init "$t/remote.git" -q --bare && throwaway_git_init "$t/w" -q -b main
  git -C "$t/w" remote add origin "$t/remote.git"; mkdir -p "$t/w/seat"
  cp "$HERE/heartbeat.sh" "$HERE/ref_privacy.py" "$t/w/seat/"
  out=$(HPO_TICK_HEARTBEAT=$t/w/seat/heartbeat.sh HPO_TICK_RELAY=$t/absent.sh HPO_TICK_CMD="bash $t/tick.sh" bash "$0" --once --out "$t/b.txt")
  git -C "$t/remote.git" log -1 --format=%s heartbeat/orchestrator | grep -Eq '^TICK-PASS [0-9T:-]+Z relay=absent tick=0 code=none behind=unknown$' \
    && ! printf '%s\n' "$out" | grep -q 'NOT PUSHED'
  ck "a real pass moves heartbeat/orchestrator on the remote" $?
  git -C "$t/w" remote set-url origin "$t/nowhere.git"
  out=$(HPO_TICK_HEARTBEAT=$t/w/seat/heartbeat.sh HPO_TICK_RELAY=$t/absent.sh HPO_TICK_CMD="bash $t/tick.sh" bash "$0" --once --out "$t/b.txt")
  printf '%s\n' "$out" | grep -q '^HEARTBEAT NOT PUSHED: ' && printf '%s\n' "$out" | grep -q 'tick=0'
  ck "null control: a refused push is printed with its reason and the pass still completes" $?
  # The freshness check (P14): a clone of a scratch origin, detached, holding this script.
  unset HPO_TICK_HEARTBEAT; export HPO_TICK_HEARTBEAT=$t/hb.sh
  throwaway_git_init "$t/o.git" -q --bare -b main && throwaway_git_init "$t/s" -q -b main
  mkdir -p "$t/s/tools/audit/seat" "$t/s/tools/pr"
  cp "$0" "$t/s/tools/audit/seat/tick_loop.sh"; echo 1 > "$t/s/tools/pr/x"; echo r > "$t/s/README"
  # the scratch origin fetches each commit rather than taking a push: a push site here would need a
  # PUSHERS entry (ref_privacy.py) keyed on the file, which would pass an unguarded loop push too
  git -C "$t/s" add -A && git -C "$t/s" commit -qm base && git -C "$t/o.git" fetch -q "$t/s" main:main
  throwaway_git_clone -q "$t/o.git" "$t/c" && git -C "$t/c" checkout -q --detach
  land() { # <path> <content>: one commit on the scratch origin's main
    printf '%s\n' "$2" > "$t/s/$1"; git -C "$t/s" commit -qam "$1" && git -C "$t/o.git" fetch -q "$t/s" main:main; }
  fr() { rm -f "$t/order"; HPO_TICK_CODE_DIR=$t/c HPO_TICK_RELAY=$t/relay.sh HPO_TICK_CMD="bash $t/tick.sh" \
    bash "$0" --once --out "$t/f.txt" "$@" 2>&1; }
  at0=$(git -C "$t/c" rev-parse --short=7 HEAD)
  out=$(fr); rm -f "$t/hb"
  printf '%s\n' "$out" | grep -q "relay=ok tick=0 code=$at0 behind=0 out=" && [ "$(printf '%s\n' "$out" | wc -l | tr -d ' ')" = 1 ] \
    && [ "$(git -C "$t/c" rev-parse --short=7 HEAD)" = "$at0" ]
  ck "freshness null control: behind 0 is silent (code=<sha7> behind=0 on the banner) and does not exec" $?
  land README r2; out=$(fr)
  printf '%s\n' "$out" | grep -q "code=$at0 behind=0 " && ! printf '%s\n' "$out" | grep -q 'TICK-STALE\|TICK-RESTART'
  ck "freshness: a commit outside the loop's code paths is not counted (the path filter)" $?
  land tools/pr/x 2; out=$(fr); fr >/dev/null; cat "$t/hb" > "$t/hb1" 2>/dev/null
  printf '%s\n' "$out" | grep -q "relay=ok tick=0 code=$at0 behind=1 " && ! printf '%s\n' "$out" | grep -q 'TICK-RESTART\|TICK-STALE' \
    && grep -q "^relay pass --confirm" "$t/order" && [ "$(git -C "$t/c" rev-parse --short=7 HEAD)" = "$at0" ] \
    && grep -q "code=$at0 behind=1$" "$t/hb1"
  ck "freshness: behind within the bound and no change to the loop's own files relays, restarts nothing; the heartbeat says behind=1" $?
  printf '#!/bin/bash\necho "NEW-LOOP $*"\n' > "$t/new.sh"
  land tools/audit/seat/tick_loop.sh "$(cat "$t/new.sh")"
  python3 -I -c 'import fcntl, sys, time
f = open(sys.argv[1], "a"); fcntl.flock(f, fcntl.LOCK_EX); open(sys.argv[1] + ".up", "w").close(); time.sleep(30)' "$t/f.txt.relay.lock" & lp=$!
  k=0; while [ ! -f "$t/f.txt.relay.lock.up" ] && [ $k -lt 100 ]; do sleep 0.1; k=$((k + 1)); done
  out=$(fr)
  kill "$lp" 2>/dev/null; wait "$lp" 2>/dev/null
  printf '%s\n' "$out" | grep -q '^TICK-STALE .* behind=2: a relay is in flight' && printf '%s\n' "$out" | grep -q 'relay=stale tick=0' \
    && [ "$(cat "$t/order")" = "tick " ] && [ "$(git -C "$t/c" rev-parse --short=7 HEAD)" = "$at0" ] && [ "$(cat "$t/f.txt")" = BOARD ]
  ck "freshness: a held relay lock does not restart, skips the relay and still writes the board under TICK-STALE" $?
  echo dirty >> "$t/c/tools/pr/x"; out=$(fr); git -C "$t/c" checkout -q -- tools/pr/x
  printf '%s\n' "$out" | grep -q '^TICK-STALE .*: the tree is dirty' && printf '%s\n' "$out" | grep -q 'relay=stale' \
    && [ "$(cat "$t/order")" = "tick " ] && [ "$(git -C "$t/c" rev-parse --short=7 HEAD)" = "$at0" ]
  ck "freshness: a dirty tree prints the banner, skips the relay and is never moved" $?
  # S14-TICK-STALE-SILENT: a stale state into a second consecutive pass ends the board with one OWED line
  rm -f "$t/f.txt.stale"; echo dirty >> "$t/c/tools/pr/x"; out=$(fr); b1=$(cat "$t/f.txt"); out=$(fr); git -C "$t/c" checkout -q -- tools/pr/x
  [ "$b1" = BOARD ]
  ck "freshness null control: one stale pass writes no OWED line on the board" $?
  [ "$(grep -c '^-> OWED relay-skipped ' "$t/f.txt")" = 1 ] \
    && grep -qx -- "-> OWED relay-skipped code=$at0 behind=2: the tree is dirty (stale 2 consecutive passes)" "$t/f.txt" \
    && [ "$(head -n 1 "$t/f.txt")" = BOARD ]
  ck "freshness: a second consecutive stale pass ends the board with one '-> OWED relay-skipped' line: why, code and behind" $?
  out=$(HPO_TICK_CODE_DIR=$t/nogit HPO_TICK_RELAY=$t/relay.sh HPO_TICK_CMD="bash $t/tick.sh" bash "$0" --once --out "$t/f.txt")  # no checkout: never stale
  [ "$(cat "$t/f.txt")" = BOARD ] && [ ! -e "$t/f.txt.stale" ] && printf '%s\n' "$out" | grep -q 'relay=ok'
  ck "freshness: a fresh pass clears the count, and its board carries no OWED line" $?
  git -C "$t/c" checkout -q -b local; echo own > "$t/c/own"; git -C "$t/c" add own; git -C "$t/c" commit -qm own; own=$(git -C "$t/c" rev-parse HEAD)
  out=$(fr); git -C "$t/c" checkout -q --detach "$at0"; git -C "$t/c" branch -qD local
  printf '%s\n' "$out" | grep -q '^TICK-STALE .*: the branch local holds 1 commit(s) origin/main lacks; it is never moved' \
    && printf '%s\n' "$out" | grep -q 'relay=stale' && [ ! -f "$t/order" -o "$(cat "$t/order" 2>/dev/null)" = "tick " ] && [ -n "$own" ]
  ck "freshness: a branch holding a commit origin/main lacks is never moved, and says why" $?
  out=$(HPO_TICK_RESTARTED=1 fr)
  printf '%s\n' "$out" | grep -q '^TICK-STALE .*: restarted once this pass' && [ "$(git -C "$t/c" rev-parse --short=7 HEAD)" = "$at0" ]
  ck "freshness: a pass already restarted does not exec again (at most once per pass)" $?
  land tools/audit/seat/tick_loop.sh 'if then ('; out=$(fr)
  printf '%s\n' "$out" | grep -q "^TICK-STALE .*: bash -n refuses" && printf '%s\n' "$out" | grep -q 'relay=stale tick=0' \
    && [ "$(git -C "$t/c" rev-parse --short=7 HEAD)" = "$at0" ]
  ck "freshness: origin/main's tick_loop.sh failing bash -n is never checked out or exec'd" $?
  land tools/audit/seat/tick_loop.sh "$(cat "$t/new.sh")"; out=$(fr --sweep)
  printf '%s\n' "$out" | grep -q "^TICK-RESTART .* code=$at0 behind=4 -> " \
    && printf '%s\n' "$out" | grep -qx "NEW-LOOP --once --out $t/f.txt --sweep" \
    && [ "$(git -C "$t/c" rev-parse HEAD)" = "$(git -C "$t/c" rev-parse origin/main)" ] && [ ! -f "$t/order" ]
  ck "freshness: a loop-file change with a free lock and a clean detached tree checks out origin/main and execs it with the same args" $?
  git -C "$t/c" checkout -q -b local "$at0"; out=$(fr --sweep)
  printf '%s\n' "$out" | grep -q "^TICK-RESTART .* code=$at0 behind=4 -> " \
    && printf '%s\n' "$out" | grep -qx "NEW-LOOP --once --out $t/f.txt --sweep" \
    && [ "$(git -C "$t/c" symbolic-ref --short HEAD)" = local ] && [ "$(git -C "$t/c" rev-parse HEAD)" = "$(git -C "$t/c" rev-parse origin/main)" ]
  ck "freshness: a clean branch-backed checkout behind origin/main with no commit of its own restarts on its branch at origin/main" $?
  git -C "$t/c" checkout -q --detach; git -C "$t/c" branch -qD local
  # The self-test is also run as a live seat runs it: from a checkout behind origin/main on the
  # watched paths (a branch and then a detached head), its state dir's bin holding the gh shim. It
  # reads nothing of that checkout and leaves its HEAD where it was. So does one a git hook's
  # GIT_DIR names. (The TICK-GH rows once ran against the real checkout: a branch printed an extra
  # TICK-STALE, a detached head was moved by the restart arm.) The nested run is the whole
  # self-test, so it skips this block.
  if [ -z "$nested" ]; then
    mkdir -p "$t/n/tools/audit/seat" "$t/n/tests"
    cp "$HERE/tick_loop.sh" "$HERE/heartbeat.sh" "$HERE/ref_privacy.py" "$HERE/pr_args.sh" "$t/n/tools/audit/seat/"
    cp "$HERE/../../../tests/throwaway_git.sh" "$t/n/tests/"
    throwaway_git_init "$t/n.git" -q --bare -b main && throwaway_git_init "$t/n" -q -b main
    git -C "$t/n" add -A && git -C "$t/n" commit -qm base && git -C "$t/n.git" fetch -q "$t/n" main:main
    throwaway_git_clone -q "$t/n.git" "$t/nb"
    printf '# ahead\n' >> "$t/n/tools/audit/seat/tick_loop.sh"
    git -C "$t/n" commit -qam ahead && git -C "$t/n.git" fetch -q "$t/n" main:main
    for c in nd nh; do cp -R "$t/nb" "$t/$c"; git -C "$t/$c" checkout -q --detach; done
    throwaway_git_clone -q "$t/n.git" "$t/n0"
    nest() { # <checkout> [VAR=value...]: the clone's own self-test, those set in its caller's environment
      local c=$1 h; shift; h=$(git -C "$c" rev-parse HEAD)
      out=$(/usr/bin/env "$@" "$BASH" "$c/tools/audit/seat/tick_loop.sh" --self-test --nested 2>&1)
      printf '%s\n' "$out" | sed -n 's/^  FAIL /    nested FAIL: /p'  # which nested row, when one fails
      printf '%s\n' "$out" | grep -Eq '^tick_loop self-test: [1-9][0-9]* checks, 0 failed$' && [ "$(git -C "$c" rev-parse HEAD)" = "$h" ]; }
    nest "$t/nb"
    ck "the self-test run from a branch checkout behind origin/main passes and does not move its HEAD" $?
    nest "$t/nd"
    ck "the self-test run from a detached checkout behind origin/main passes and does not move its HEAD" $?
    nest "$t/nh" GIT_DIR="$t/nh/.git" GIT_WORK_TREE="$t/nh"
    ck "the self-test run with GIT_DIR naming a detached checkout behind origin/main passes and does not move its HEAD" $?
    # The poison row. Every name this script and the helpers its rows source or run read is derived,
    # never listed: a $-reference in a shell file, an environ/getenv key in a Python one. Each is
    # exported in the caller to a URL-shaped sentinel carrying this run's nonce (PATH's keeps two
    # system directories behind it, so a leaked PATH still runs), and the self-test runs nested under
    # offline_spy.py. No sentinel may reach its rows' environment, arguments or output.
    names=$({ grep -ohE '\$\{?[A-Za-z_][A-Za-z0-9_]*' "$HERE/tick_loop.sh" "$HERE/heartbeat.sh" "$HERE/../../../tests/throwaway_git.sh" | sed 's/^\$[{]*//'
      grep -ohE "(environ(\.get)?[[(]|getenv\()[\"'][A-Za-z_][A-Za-z0-9_]*" "$HERE/ref_privacy.py" "$HERE/offline_spy.py" | sed -E "s/.*[\"']//"; } | sort -u)
    nonce=hpo-poison-$$-$RANDOM$RANDOM k=$(printf '%s\n' $names | grep -c .)
    { echo '#!/bin/bash'; printf /usr/bin/env
      for v in $names; do
        if [ "$v" = PATH ]; then printf ' %q' "PATH=https://127.0.0.1:9/$nonce-PATH.git:/usr/bin:/bin"
        else printf ' %q' "$v=https://127.0.0.1:9/$nonce-$v.git"; fi
      done
      printf ' %q' "$BASH" "$HERE/tick_loop.sh"; printf ' --self-test --nested > %q 2>&1; rc=$?\n' "$t/poison.out"
      printf 'tail -n 1 %q; exit $rc\n' "$t/poison.out"; } > "$t/poisoned.sh"
    out=$(python3 -I "$HERE/offline_spy.py" "$t/poisoned.sh" 2>/dev/null)
    grep -m 3 -- "$nonce" "$t/poison.out" 2>/dev/null | cut -c 1-200 | sed 's/^/    leaked: /'
    [ -n "$names" ] && printf '%s\n' "$out" | grep -Eq "^offline_spy: $t/poisoned.sh rc=0 network=0 remote_git=0 .* [|] tick_loop self-test: [1-9][0-9]* checks, 0 failed$" \
      && grep -q '^  env: PATH=' "$t/poison.out" && grep -q '^  row env: PATH=' "$t/poison.out" && ! grep -q -- "$nonce" "$t/poison.out"
    ck "the poison row: the $k names the script and its helpers read, each a sentinel in the caller's environment, reach no row's environment, arguments or output, and the run passes under offline_spy.py with no network or remote git call" $?
    # The barrier fails closed. A caller's function named exec, exported or defined by a BASH_ENV file,
    # skips the env -i re-exec (it logs the skipped call to $t/shadow, so the row sees the shadow
    # taken). The caller also names a scratch bare repository as HPO_HEARTBEAT_REMOTE and sets
    # TICK_RC=1, either of which a row run in the caller's environment would act on (round 4: 18
    # rows failed, the repository took a forced heartbeat/orchestrator). The run must refuse, run no
    # row, and leave the repository holding no ref; the null control, the same caller without the
    # function, passes.
    printf 'exec() { if [ "${1:-}" = /usr/bin/env ]; then echo "shadowed: $*" >> %q; return 0; fi; builtin exec "$@"; }\n' "$t/shadow" > "$t/execfn"
    shadowed() { # <func|bashenv|none>: the nested self-test under that caller; sets out, src, refs
      local v=$t/victim-$1.git; rm -f "$t/shadow"; throwaway_git_init "$v" -q --bare || return 1
      out=$(export HPO_HEARTBEAT_REMOTE=$v TICK_RC=1
        case $1 in
          (func) . "$t/execfn"; export -f exec; "$BASH" "$HERE/tick_loop.sh" --self-test --nested ;;
          (bashenv) BASH_ENV=$t/execfn "$BASH" "$HERE/tick_loop.sh" --self-test --nested ;;
          (none) "$BASH" "$HERE/tick_loop.sh" --self-test --nested ;;
        esac 2>&1); src=$?
      refs=$(git -C "$v" for-each-ref | grep -c .); }
    for c in func bashenv; do
      shadowed $c
      [ "$src" != 0 ] && [ -s "$t/shadow" ] && [ "$refs" = 0 ] && printf '%s\n' "$out" | grep -q -- '--self-test refused: the env -i re-exec' \
        && ! printf '%s\n' "$out" | grep -q '^tick_loop self-test:'
      ck "fail closed ($c): a caller function named exec that skips the env -i re-exec ends in a refusal, no row run, the HPO_HEARTBEAT_REMOTE repository holding no ref" $?
    done
    shadowed none
    [ "$src" = 0 ] && [ ! -e "$t/shadow" ] && [ "$refs" = 0 ] && printf '%s\n' "$out" | grep -Eq '^tick_loop self-test: [1-9][0-9]* checks, 0 failed$'
    ck "null control: the same caller with no function named exec runs every row under env -i, passes, and touches no repository it names" $?
    # The rows themselves under offline_spy.py, which counts every git call that can reach a remote
    # by its target URL; its SPY_REAL_GIT is the one it finds on this run's own PATH.
    printf '#!/bin/bash\nexec "%s" "%s/tick_loop.sh" --self-test-rows --nested\n' "$BASH" "$HERE" > "$t/spied.sh"
    printf '#!/bin/bash\ngit ls-remote https://127.0.0.1:9/hb.git >/dev/null 2>&1; exit 0\n' > "$t/spyctl.sh"
    out=$(python3 -I "$HERE/offline_spy.py" "$t/spied.sh" 2>/dev/null)
    printf '%s\n' "$out" | grep -Eq "^offline_spy: $t/spied.sh rc=0 network=0 remote_git=0 git=[1-9][0-9]* .* offline [|] tick_loop self-test: [1-9][0-9]* checks, 0 failed$"
    ck "the self-test's rows pass under offline_spy.py: no network call, no remote git call, their git calls seen" $?
    out=$(python3 -I "$HERE/offline_spy.py" "$t/spyctl.sh" 2>/dev/null)
    printf '%s\n' "$out" | grep -Eq "^offline_spy: $t/spyctl.sh rc=0 network=0 remote_git=1 git=1 .* REFUSED"
    ck "null control: offline_spy.py counts one git call at that URL as a remote git call" $?
    [ "$(git -C "$t/n0" rev-list --count HEAD..origin/main)" = 0 ] && nest "$t/n0"
    ck "null control: a branch checkout at origin/main (behind 0) passes and stays put" $?
  fi
  [ -z "$nested" ] || sed 's/^/  row env: /' "$t/envdump" 2>/dev/null
  rm -rf "$t"
  echo "tick_loop self-test: $n checks, $f failed"
  [ "$f" = 0 ]
)

ARGV=("$@")  # a restart execs the new loop with these
relay_ended= last_stale=  # the relay gap's clock and the last pass's staleness (relay_gap_sleep)
once=; sweep=; every=300; out=${HPO_STATE_DIR:-$HOME/.local/state/hpo}/tick.txt
while [ $# -gt 0 ]; do
  case $1 in
    --self-test-rows) shift; tick_loop_self_test "$@"; rc=$?; rm -rf "$SELFTEST_TMP"; exit $rc ;;
    --once) once=1; shift ;;
    --sweep) sweep=1; shift ;;
    --interval) every=${2:-}; shift 2 || shift ;;
    --out) out=${2:-}; shift 2 || shift ;;
    --) shift; break ;;
    *) echo "tick_loop: unknown option '$1'" >&2; sed -n '2,3p' "$0" >&2; exit 2 ;;
  esac
done
case $every in ''|*[!0-9]*) echo "tick_loop: --interval needs whole seconds, got '$every'" >&2; exit 2 ;; esac
[ -n "$out" ] || { echo "tick_loop: --out needs a file" >&2; exit 2; }
while :; do
  tick_pass "$out" "$@"
  unset HPO_TICK_RESTARTED  # once per pass: the next pass may restart again
  [ -n "$once" ] && exit 0
  relay_gap_sleep "$out" "$every"
done
