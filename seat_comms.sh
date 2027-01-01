#!/usr/bin/env bash
# PROTOTYPE (out of tree; proposal P-R11-36): the two-way channel between ANY cloud seat and the
# orchestrator, generalised from box_comms.sh (CAP2, passed 2026-11-16). Owner ruling 2026-11-16:
# the protocol is standard for every cloud seat.
#
# Seat side (env ROUND, default 11; run from the seat's checkout or set COMMS_REPO):
#   seat_comms.sh init <topic>        once at start; restores ACK/PROGRESS from the comms ref if a
#                                     previous fire left one (prints `resumed <sha12>` and, when it
#                                     holds a work snapshot, `snapshot <sha>`)
#   seat_comms.sh hb [text]           one heartbeat line, pushed
#   seat_comms.sh ckpt <msg>          heartbeat + a snapshot of the working tree (tracked and
#                                     untracked, .gitignore honoured) as the comms commit's 2nd parent
#   seat_comms.sh inbox               print `CMD <n> <command>` per new orchestrator command and ack it
#   seat_comms.sh loop [secs=600]     hb every <secs>, inbox every 2 minutes, until done (run under Monitor: each
#                                     CMD line is an event). On STOP it does `halt` and ends
#   seat_comms.sh peek                the same commands, once each, for wait_for.sh: acks nothing, has a cursor of its own
#   seat_comms.sh halt [text]         a cloud test (topic ciproxy-* or main-*) that was told STOP: ends the detached runs, then `done`.
#                                     A result ref that has a commit is not touched; where there is none, RESULT.md with VERDICT:
#                                     INCOMPLETE (stopped). Any other topic: nothing
#   seat_comms.sh done [text]         the final line; stops a loop
# Orchestrator side:
#   seat_comms.sh send <topic> <STOP|RESUME|SKIP <what>|NOTE <text>>
#   seat_comms.sh --self-test
#
# Refs, round-scoped: <T> is the topic, prefixed `r<ROUND>-` unless it already starts r<digits>-
#   refs/heads/handoff-wip/<T>-comms   the seat writes: PROGRESS.log, ACK.log; fast-forward only
#   refs/heads/inbox/<T>               the orchestrator writes: INBOX, `<n> <epoch> <command>` lines
# It NEVER writes handoff/<topic> or handoff-wip/<topic>: those are the fixer contract's.
# Every Bash call is a fresh shell: init writes $HOME/.seatcomms.env, and every later call reads it.
set -euo pipefail
SEAT_NAME=hpo-fixer; SEAT_EMAIL=70032254+tvofi@users.noreply.github.com

_norm() { local t=$1; [[ $t =~ ^[A-Za-z0-9][A-Za-z0-9._-]*$ ]] || { echo "comms: bad topic '$t'" >&2; exit 2; }
          if [[ $t =~ ^[rR][0-9]+- ]]; then echo "$t"; else echo "r${ROUND:-11}-$t"; fi; }
_env() {
  if [ -z "${SEAT_TOPIC:-}" ] && [ -f "$HOME/.seatcomms.env" ]; then . "$HOME/.seatcomms.env"; fi
  : "${SEAT_TOPIC:?no topic: run seat_comms.sh init <topic> first}"
  COMMS_REPO=${COMMS_REPO:-$(git rev-parse --show-toplevel)}
  WIP="refs/heads/handoff-wip/${SEAT_TOPIC}-comms"; INBOX="refs/heads/inbox/${SEAT_TOPIC}"
  ST="${COMMS_STATE:-$HOME/.seatcomms-${SEAT_TOPIC}}"; T="$ST/tree"; mkdir -p "$T"
  GD=$(git -C "$COMMS_REPO" rev-parse --absolute-git-dir)
}
_g() { git -C "$COMMS_REPO" "$@"; }
_tip() { _g ls-remote origin "$1" | awk 'NR==1{print $1}'; }
_line() { printf '%s %s\n' "$(date -u +%s)" "$*" >> "$T/PROGRESS.log"; }
_lock() { local i=0; until mkdir "$ST/lock" 2>/dev/null; do i=$((i+1)); [ $i -lt 600 ] || { echo "comms: lock stuck" >&2; exit 4; }; sleep 0.1; done; }
_unlock() { rmdir "$ST/lock" 2>/dev/null || true; }

_push() { # <message> [<snapshot commit>]: the state tree on the remote tip, fast-forward
  _lock; local try tip tree commit ok=1
  for try in 1 2 3 4 5 6; do
    tip=$(_tip "$WIP"); [ -z "$tip" ] || _g fetch -q origin "$tip"
    rm -f "$ST/idx"
    tree=$(cd "$T" && GIT_DIR="$GD" GIT_INDEX_FILE="$ST/idx" GIT_WORK_TREE="$T" sh -c 'git add -A -f . && git write-tree')
    if [ -z "${2:-}" ] && [ -n "$tip" ] && [ "$(_g rev-parse "$tip^{tree}")" = "$tree" ]; then ok=0; break; fi
    commit=$(_g -c user.name=$SEAT_NAME -c user.email=$SEAT_EMAIL commit-tree "$tree" ${tip:+-p "$tip"} ${2:+-p "$2"} -m "$1")
    if _g push -q origin "$commit:$WIP" 2>/dev/null; then ok=0; break; fi
    sleep "$try"
  done
  _unlock; [ $ok = 0 ] || { echo "comms: push to $WIP failed" >&2; return 4; }
}

_snapshot() { # the working tree as a commit on HEAD: tracked + untracked, .gitignore honoured
  local wt idx tree head; wt=$(git rev-parse --show-toplevel 2>/dev/null) || return 0
  idx="$ST/snapidx"; rm -f "$idx"
  cp "$(git -C "$wt" rev-parse --path-format=absolute --git-path index)" "$idx" 2>/dev/null || true   # warm: only changed files rehash
  head=$(git -C "$wt" rev-parse -q --verify HEAD || true)
  tree=$(cd "$wt" && GIT_INDEX_FILE="$idx" sh -c 'git add -A . && git write-tree')
  git -C "$wt" -c user.name=$SEAT_NAME -c user.email=$SEAT_EMAIL commit-tree "$tree" ${head:+-p "$head"} -m "comms snapshot"
}

inbox() {
  local tip last n ep cmd arg
  tip=$(_tip "$INBOX"); [ -n "$tip" ] || return 0
  _g fetch -q origin "$tip"
  last=$(awk '$2+0>m{m=$2+0} END{print m+0}' "$T/ACK.log" 2>/dev/null || echo 0)
  local lastt; lastt=$(awk '$3+0>m{m=$3+0} END{print m+0}' "$T/ACK.log" 2>/dev/null || echo 0); [ "$lastt" != 0 ] || lastt=9999999999
  local new=0
  while read -r n ep cmd arg; do
    # an inbox that was deleted and written anew counts from 1 again: a line sent after the last ack is new whatever its number (2026-12-25)
    [ -n "$n" ] && { [ "$n" -gt "$last" ] || [ "$ep" -gt "$lastt" ]; } 2>/dev/null || continue
    printf 'ack %s %s %s\n' "$n" "$(date -u +%s)" "$cmd${arg:+ $arg}" >> "$T/ACK.log"
    echo "CMD $n $cmd${arg:+ $arg}"; new=1
  done < <(_g show "$tip:INBOX")
  [ $new = 0 ] || { _line "INBOX acked through $(awk '{n=$2} END{print n}' "$T/ACK.log")"; _push "comms: ack ${SEAT_TOPIC}"; }
}

peek() {
  _env; local tip n ep cmd arg last lastt; [ -f "$ST/peek" ] || printf '0 9999999999\n' > "$ST/peek"
  tip=$(_tip "$INBOX"); [ -n "$tip" ] || return 0
  _g fetch -q --no-write-fetch-head origin "$tip"; read -r last lastt < "$ST/peek"
  local m=$last mt=$lastt; [ "$mt" != 9999999999 ] || mt=0
  while read -r n ep cmd arg; do
    [ -n "$n" ] && { [ "$n" -gt "$last" ] || [ "$ep" -gt "$lastt" ]; } 2>/dev/null || continue
    echo "$cmd${arg:+ $arg}"; [ "$n" -le "$m" ] || m=$n; [ "$ep" -le "$mt" ] || mt=$ep
  done < <(_g show "$tip:INBOX")
  [ "$mt" != 0 ] || mt=9999999999
  printf '%s %s\n' "$m" "$mt" > "$ST/peek"
}

_sid() { ps -o sid= -p $$ >/dev/null 2>&1 && echo sid || echo pgid; }  # macOS has no sid column; the boxes have
_runs() { # `<pid> <done file>` of every detached run of this box: a session of its own whose last act is `touch <...>/done-<name>` (CLAIM.md)
  ps -eo pid=,$(_sid)=,uid=,args= | awk -v me="$(id -u)" '$1 == $2 && $3 == me && /touch/ && /done-/' | while read -r p _ _ a; do
    printf '%s %s\n' "$p" "$(printf '%s' "$a" | grep -oE '[^ ;"'"'"']*/done-[A-Za-z0-9._-]+' | tail -1 | sed "s#^[\$]{*HOME}*#$HOME#")"; done; }
_under() { # every process of the session <pid> and everything started below it
  ps -eo pid=,ppid=,$(_sid)= | awk -v r="$1" '{ p[$1] = $2; s[$1] = $3 } END { for (i in p) { j = i; while (j in p && j != r && s[j] != r && n[i]++ < 99) j = p[j]; if (j == r || s[j] == r) print i } }'; }
halt() {
  _env; local why=${*:-STOP} p f all i left
  case ${SEAT_TOPIC#[rR]*-} in ciproxy-*|main-*) ;; *) return 0 ;; esac
  mkdir "$ST/halting" 2>/dev/null || return 0  # the beat and wait_for.sh both ask
  while read -r p f; do
    [ -n "$p" ] || continue; all=$(_under "$p"); kill -TERM $all 2>/dev/null || true  # a script that publishes on TERM does so now
    for i in $(seq "${COMMS_HALT_S:-120}"); do left=; for q in $all; do kill -0 "$q" 2>/dev/null && left="$left $q"; done; [ -n "$left" ] || break; sleep 1; done
    [ -z "$left" ] || kill -KILL $left 2>/dev/null || true
    [ -z "$f" ] || touch "$f" 2>/dev/null || true
    _line "HALT ended the run $p${left:+ (killed)}"
  done < <(_runs)
  _stopped "$why" || _line "HALT RESULT.md was not published"
  done_ "STOPPED: $why"
}
_stopped() { # what a stopped box leaves. Its result ref never moves once it has a commit (2026-12-25: a STOP put "Nothing was published" over a
  # whole result that lay in a folder of its own). Only where nothing was published: RESULT.md with VERDICT: INCOMPLETE (stopped)
  local t=${SEAT_TOPIC#[rR]*-} ref tip r= try b tr c l
  case $t in ciproxy-*) ref=ciproxy/${t#ciproxy-} ;; *) ref=ciproxy/$t ;; esac
  for try in 1 2 3 4 5; do
    tip=$(_g ls-remote origin "refs/heads/$ref") || { sleep "$try"; continue; }; tip=${tip%%[!0-9a-f]*}  # unread is not "nothing there"
    for l in "$HOME/RESULT.md" "$COMMS_REPO/RESULT.md"; do  # a record the box had not published yet
      [ -s "$l" ] && [ "$(stat -c %Y "$l" 2>/dev/null || stat -f %m "$l")" -gt "$( [ -n "$tip" ] && { _g fetch -q --no-write-fetch-head origin "$tip"; _g log -1 --format=%ct "$tip"; } || echo 0)" ] && r=$(cat "$l"); done
    if [ -n "$tip" ]; then
      [ -z "$r" ] || printf '%s\n' "$r" > "$T/RESULT-at-stop.md"
      _line "HALT $ref stays as the box published it, ${tip:0:12}${r:+; its newer unpublished record is RESULT-at-stop.md here}"; return 0; fi
    [ -n "$r" ] || r="# $t"$'\n\n'"Nothing was published before the stop."
    b=$({ grep -v '^VERDICT:' <<< "$r"; printf 'VERDICT: INCOMPLETE (stopped %s: %s)\n' "$(date -u +%FT%TZ)" "$1"; } | _g hash-object -w --stdin)
    tr=$(printf '100644 blob %s\tRESULT.md\n' "$b" | _g mktree)
    c=$(_g -c user.name=$SEAT_NAME -c user.email=$SEAT_EMAIL commit-tree "$tr" -m "stopped: $t")
    if _g push -q "--force-with-lease=refs/heads/$ref:" origin "$c:refs/heads/$ref" 2>/dev/null; then return 0; fi  # only while the ref is not there
    sleep "$try"
  done
  return 4
}

init() {
  [ $# -ge 1 ] || { echo "usage: seat_comms.sh init <topic>" >&2; exit 2; }
  SEAT_TOPIC=$(_norm "$1"); COMMS_REPO=${COMMS_REPO:-$(git rev-parse --show-toplevel)}
  printf 'SEAT_TOPIC=%s\nCOMMS_REPO=%s\nROUND=%s\n' "$SEAT_TOPIC" "$COMMS_REPO" "${ROUND:-11}" > "$HOME/.seatcomms.env"
  _env; local tip snap
  tip=$(_tip "$WIP")
  if [ -n "$tip" ]; then
    _g fetch -q origin "$tip"; _g archive "$tip" | tar -x -C "$T"; echo "resumed ${tip:0:12}"
    snap=$(_g log -1 --format=%P "$tip" | awk '{print $2}')
    [ -z "$snap" ] || echo "snapshot $snap"
    [ -n "$snap" ] || { snap=$(_g log --format='%P' "$tip" | awk 'NF>1{print $2; exit}'); [ -z "$snap" ] || echo "snapshot $snap"; }
  fi
  rmdir "$ST/halting" 2>/dev/null || true; rm -f "$ST/done"
  awk '$2+0>m{m=$2+0} $3+0>t{t=$3+0} END{print m+0, t?t:9999999999}' "$T/ACK.log" > "$ST/peek" 2>/dev/null || printf '0 9999999999\n' > "$ST/peek"
  _line "INIT ${SEAT_TOPIC}"; _push "comms: init ${SEAT_TOPIC}"
}
hb() { _env; _line "HB ${*:-alive}"; _push "comms: hb ${SEAT_TOPIC}"; }
ckpt() { _env; local snap; snap=$(_snapshot); _line "CKPT ${*:-checkpoint}${snap:+ snapshot ${snap:0:12}}"; _push "comms: ckpt ${SEAT_TOPIC}" "$snap"; }
_final() { # the topic's own result ref reads a final VERDICT (cloud tests only)
  local t=${SEAT_TOPIC#[rR]*-} ref r
  case "$t" in ciproxy-*) ref=ciproxy/${t#ciproxy-};; main-*) ref=ciproxy/$t;; *) return 1;; esac
  _g fetch -q origin "refs/heads/$ref" 2>/dev/null || return 1
  r=$(_g show FETCH_HEAD:RESULT.md 2>/dev/null) || return 1
  printf '%s\n' "$r" | grep -qE '^VERDICT: RUNNING' && return 1
  printf '%s\n' "$r" | grep -qE '^VERDICT: (PASS|FAIL)'
}
loop() { # overlay r12: exits on done, on a STOP command (after `halt`), or once the result is final
  _env; local secs=${1:-600} out next=0 step=${COMMS_POLL_S:-120}; [ "$step" -le "$secs" ] || step=$secs
  while [ ! -f "$ST/done" ]; do
    if [ "$(date +%s)" -ge "$next" ]; then _line "HB alive"; _push "comms: hb ${SEAT_TOPIC}" || true; next=$(( $(date +%s) + secs )); fi
    out=$(inbox) || true; [ -z "$out" ] || printf '%s\n' "$out"
    if printf '%s\n' "$out" | grep -E '^CMD [0-9]+ (STOP|RESUME)' | tail -1 | grep -q ' STOP'; then
      halt "$(printf '%s\n' "$out" | sed -n 's/^CMD [0-9]* STOP *//p' | tail -1)"; echo "loop: STOP, exiting"; return 0; fi
    if _final; then done_ "finished: result is final"; echo "loop: result final, exiting"; return 0; fi
    sleep "$step"
  done
}
done_() { _env; touch "$ST/done"; _line "DONE ${*:-}"; _push "comms: done ${SEAT_TOPIC}"; }

send() { # <topic> <command...>
  [ $# -ge 2 ] || { echo "usage: seat_comms.sh send <topic> <command>" >&2; return 2; }
  SEAT_TOPIC=$(_norm "$1"); shift; COMMS_REPO=${COMMS_REPO:-$(git rev-parse --show-toplevel)}
  case "$1" in STOP|RESUME) ;; SKIP|NOTE) [ $# -ge 2 ] || { echo "send: $1 needs an argument" >&2; return 2; };; *) echo "send: unknown command $1" >&2; return 2;; esac
  INBOX="refs/heads/inbox/${SEAT_TOPIC}"; GD=$(git -C "$COMMS_REPO" rev-parse --absolute-git-dir)
  local W tip n tree commit try; W=$(mktemp -d)
  for try in 1 2 3 4 5; do
    tip=$(_tip "$INBOX"); : > "$W/INBOX"
    if [ -n "$tip" ]; then _g fetch -q origin "$tip"; _g show "$tip:INBOX" > "$W/INBOX"; fi
    # counted on from what the seat acknowledged, should its inbox have been deleted in between
    n=$(_tip "refs/heads/handoff-wip/${SEAT_TOPIC}-comms"); [ -z "$n" ] || { _g fetch -q --no-write-fetch-head origin "$n"; n=$({ _g show "$n:ACK.log" 2>/dev/null || true; } | awk '$2+0>m{m=$2+0} END{print m+0}'); }
    n=$(awk -v m="${n:-0}" '$1 ~ /^[0-9]+$/ && $2 ~ /^[0-9]+$/ && $1+0 > m {m=$1+0} END{print m+1}' "$W/INBOX"); echo "$n $(date -u +%s) $(printf '%s' "$*" | tr '\n\r' '  ')" >> "$W/INBOX"
    rm -f "$W/.idx"
    tree=$(cd "$W" && GIT_DIR="$GD" GIT_INDEX_FILE="$W/.idx" GIT_WORK_TREE="$W" sh -c 'git add -f INBOX && git write-tree')
    commit=$(_g -c user.name=$SEAT_NAME -c user.email=$SEAT_EMAIL commit-tree "$tree" ${tip:+-p "$tip"} -m "inbox: $n $1")
    if _g push -q origin "$commit:$INBOX" 2>/dev/null; then echo "SENT $n $* -> $INBOX"; rm -rf "${W:?}"; return 0; fi
    sleep "$try"
  done
  rm -rf "${W:?}"; return 4
}

self_test() {
  local R O fail=0 out H
  R=$(mktemp -d); O="$R/o.git"; git init -q --bare "$O"
  mk() { git init -q -b main "$R/$1"; git -C "$R/$1" remote add origin "$O"; }
  mk seat; mk orch; mk seat2
  echo base > "$R/seat/f.txt"; git -C "$R/seat" add f.txt; git -C "$R/seat" -c user.name=t -c user.email=t@e commit -qm base
  git -C "$R/seat" push -q origin HEAD:refs/heads/main HEAD:refs/heads/handoff/r11-fx HEAD:refs/heads/handoff-wip/r11-fx
  owned=$(git -C "$R/seat" ls-remote origin refs/heads/handoff/r11-fx refs/heads/handoff-wip/r11-fx)
  t() { if eval "$2"; then echo "ok   $1"; else echo "FAIL $1"; fail=1; fi; }
  H="$R/home"; mkdir -p "$H"
  S() { (cd "$R/seat" && HOME="$H" ROUND=11 bash "$SELF" "$@"); }
  O_() { (cd "$R/orch" && ROUND=11 bash "$SELF" "$@"); }
  t "null: before init, no comms ref" '[ -z "$(git -C $R/seat ls-remote origin refs/heads/handoff-wip/r11-fx-comms)" ]'
  S init fx >/dev/null
  t "init: the topic is round-scoped (fx -> r11-fx) and the comms ref exists" '[ -n "$(git -C $R/seat ls-remote origin refs/heads/handoff-wip/r11-fx-comms)" ]'
  S hb "step 1 tests written" >/dev/null
  t "hb: the line lands" 'git -C $R/seat fetch -q origin refs/heads/handoff-wip/r11-fx-comms && git -C $R/seat show FETCH_HEAD:PROGRESS.log | grep -q "HB step 1 tests written"'
  echo edit >> "$R/seat/f.txt"; echo new > "$R/seat/untracked.txt"; echo junk > "$R/seat/ignored.log"; echo '*.log' > "$R/seat/.gitignore"
  S ckpt "mutant proof done" >/dev/null
  git -C "$R/seat" fetch -q origin refs/heads/handoff-wip/r11-fx-comms
  snap=$(git -C "$R/seat" log -1 --format=%P FETCH_HEAD | awk '{print $2}')
  t "ckpt: the snapshot holds the edit and the untracked file" '[ -n "$snap" ] && git -C $R/seat show $snap:f.txt | grep -q edit && git -C $R/seat cat-file -e $snap:untracked.txt'
  t "ckpt null: an ignored file is not in the snapshot" '! git -C $R/seat cat-file -e $snap:ignored.log 2>/dev/null'
  t "ckpt: the seat's own index is untouched (nothing staged)" '[ -z "$(git -C $R/seat diff --cached --name-only)" ]'
  t "never touches handoff/<topic> or handoff-wip/<topic>" '[ "$(git -C $R/seat ls-remote origin refs/heads/handoff/r11-fx refs/heads/handoff-wip/r11-fx)" = "$owned" ]'
  out=$(S inbox)
  t "inbox null: no inbox ref prints nothing" '[ -z "$out" ]'
  O_ send fx STOP >/dev/null; O_ send fx NOTE re-run the darwin lane >/dev/null; O_ send fx FROB >/dev/null 2>&1 || true
  t "send: an unknown command is refused, two land" '[ "$(git -C $R/orch fetch -q origin refs/heads/inbox/r11-fx && git -C $R/orch show FETCH_HEAD:INBOX | wc -l | tr -d " ")" = 2 ]'
  out=$(S inbox)
  t "inbox planted: both commands print in order" '[ "$out" = "$(printf "CMD 1 STOP\nCMD 2 NOTE re-run the darwin lane")" ]'
  t "inbox: acks land on the comms ref" 'git -C $R/seat fetch -q origin refs/heads/handoff-wip/r11-fx-comms && [ "$(git -C $R/seat show FETCH_HEAD:ACK.log | wc -l | tr -d " ")" = 2 ]'
  t "inbox replay: nothing is re-acked" '[ -z "$(S inbox)" ]'
  rm -rf "${H:?}/.seatcomms-r11-fx" "${H:?}/.seatcomms.env"
  out=$(cd "$R/seat2" && HOME="$H" ROUND=11 bash "$SELF" init fx)
  t "resume: a re-fired seat restores its ACK log and finds its snapshot" 'echo "$out" | grep -q "^resumed" && echo "$out" | grep -q "^snapshot $snap" && [ -z "$(cd $R/seat2 && HOME=$H ROUND=11 bash $SELF inbox)" ]'
  (cd "$R/seat2" && HOME="$H" bash "$SELF" done "handed off") >/dev/null
  t "done: the final line lands, and the env file carried the topic into a fresh shell" 'git -C $R/seat fetch -q origin refs/heads/handoff-wip/r11-fx-comms && git -C $R/seat show FETCH_HEAD:PROGRESS.log | tail -1 | grep -q "DONE handed off"'
  mk seat4; H4="$R/home4"; mkdir -p "$H4"
  (cd "$R/seat4" && HOME="$H4" ROUND=11 bash "$SELF" init fy) >/dev/null
  O_ send fy STOP >/dev/null
  out=$(cd "$R/seat4" && HOME="$H4" ROUND=11 perl -e 'alarm 20; exec @ARGV' bash "$SELF" loop 1) || true
  t "loop: a STOP command ends it" 'echo "$out" | grep -q "loop: STOP"'
  mk seat3; H3="$R/home3"; mkdir -p "$H3"
  (cd "$R/seat3" && HOME="$H3" ROUND=11 bash "$SELF" init main-x) >/dev/null
  printf 'VERDICT: PASS\n' > "$R/seat/RESULT.md"; rb=$(git -C "$R/seat" hash-object -w RESULT.md); rt=$(printf '100644 blob %s\tRESULT.md\n' "$rb" | git -C "$R/seat" mktree)
  git -C "$R/seat" push -q origin "$(git -C "$R/seat" -c user.name=t -c user.email=t@e commit-tree "$rt" -m r):refs/heads/ciproxy/main-x"
  out=$(cd "$R/seat3" && HOME="$H3" ROUND=11 perl -e 'alarm 20; exec @ARGV' bash "$SELF" loop 1) || true
  t "loop: a final result ends it" 'echo "$out" | grep -q "loop: result final"'
  # a cloud test told STOP: its runs end, its record goes out as it stands, the beat ends; wait_for.sh's peek says it too, once
  mk seat5; H5="$R/home5"; mkdir -p "$H5"; C() { (cd "$R/seat5" && HOME="$H5" ROUND=11 COMMS_HALT_S=5 COMMS_POLL_S=1 "$@"); }
  C bash "$SELF" init ciproxy-y >/dev/null
  O_ send ciproxy-y NOTE one >/dev/null; out=$(C bash "$SELF" inbox); C bash "$SELF" peek >/dev/null
  git -C "$R/orch" push -q origin :refs/heads/inbox/r11-ciproxy-y; sleep 2
  printf 'x\t%s STOP it is over\n' "$(date -u +%s)" | sed 's/^x./1 /' > "$R/orch/INBOX"; rb=$(git -C "$R/orch" hash-object -w INBOX); rt=$(printf '100644 blob %s\tINBOX\n' "$rb" | git -C "$R/orch" mktree)
  git -C "$R/orch" push -q origin "$(git -C "$R/orch" -c user.name=t -c user.email=t@e commit-tree "$rt" -m r):refs/heads/inbox/r11-ciproxy-y"  # an old sender, from 1 again
  t "peek: a STOP numbered from 1 again in a new inbox is read, once" '[ "$(C bash $SELF peek)" = "STOP it is over" ] && [ -z "$(C bash $SELF peek)" ]'
  printf 'head=abc\nstep one rc=0\nVERDICT: PART-PASS one\n' > "$R/seat5/RESULT.md"; rb=$(git -C "$R/seat5" hash-object -w RESULT.md); rm "$R/seat5/RESULT.md"
  rt=$(printf '100644 blob %s\tRESULT.md\n100644 blob %s\tkeep.txt\n' "$rb" "$rb" | git -C "$R/seat5" mktree); git -C "$R/seat5" push -q origin "$(git -C "$R/seat5" -c user.name=t -c user.email=t@e commit-tree "$rt" -m r):refs/heads/ciproxy/y"
  D_() { perl -MPOSIX -e 'fork and exit; setsid(); exec @ARGV' bash -c "$1" </dev/null >/dev/null 2>&1; }
  D_ "timeout 90 sleep 77.25; touch $H5/done-y"; D_ "sleep 78.5; :"; sleep 1
  t "the run is there before the STOP" 'pgrep -f "sleep 77.25" >/dev/null && [ ! -e $H5/done-y ]'
  out=$(C perl -e 'alarm 60; exec @ARGV' bash "$SELF" loop 600) || true; git -C "$R/seat5" fetch -q origin refs/heads/ciproxy/y
  t "loop: STOP ends the detached run and says done to wait_for.sh" 'echo "$out" | grep -q "^CMD 1 STOP it is over" && ! pgrep -f "sleep 77.25" >/dev/null && [ -e $H5/done-y ]'
  t "null: a process that is no run of the box stays" 'pgrep -f "sleep 78.5" >/dev/null'; kill $(pgrep -f "sleep 78.5") 2>/dev/null || true
  t "a published record stays as the box left it, to the commit" '[ "$(git -C $R/seat5 log -1 --format=%s FETCH_HEAD)" = r ] && git -C $R/seat5 show FETCH_HEAD:RESULT.md | grep -q "^VERDICT: PART-PASS one"'
  for k in folder none local; do
    mk seat7$k; H7="$R/home7$k"; mkdir -p "$H7"; K() { (cd "$R/seat7$k" && HOME="$H7" ROUND=11 COMMS_HALT_S=5 COMMS_POLL_S=1 "$@"); }
    K bash "$SELF" init ciproxy-$k >/dev/null; was=
    if [ $k != none ]; then
      rb=$(printf 'VERDICT: PASS\n' | git -C "$R/seat7$k" hash-object -w --stdin); rt=$(printf '100644 blob %s\tRESULT.md\n' "$rb" | git -C "$R/seat7$k" mktree); rt=$(printf '040000 tree %s\tout-1\n' "$rt" | git -C "$R/seat7$k" mktree)
      was=$(git -C "$R/seat7$k" -c user.name=t -c user.email=t@e commit-tree "$rt" -m whole); git -C "$R/seat7$k" push -q origin "$was:refs/heads/ciproxy/$k"; fi
    [ $k != local ] || { sleep 1.2; printf 'later words\nVERDICT: PASS\n' > "$H7/RESULT.md"; }
    O_ send ciproxy-$k STOP enough >/dev/null; K perl -e 'alarm 60; exec @ARGV' bash "$SELF" loop 600 >/dev/null || true
    now=$(git -C "$R/seat7$k" ls-remote origin "refs/heads/ciproxy/$k" | cut -f1); git -C "$R/seat7$k" fetch -q origin "refs/heads/handoff-wip/r11-ciproxy-$k-comms"
    log=$(git -C "$R/seat7$k" show FETCH_HEAD:PROGRESS.log); kept=$(git -C "$R/seat7$k" show FETCH_HEAD:RESULT-at-stop.md 2>/dev/null || true)
    case $k in
      folder) t "a whole result in a folder of its own: the ref does not move, the log names it" '[ "$now" = "$was" ] && grep -q "HALT ciproxy/folder stays as the box published it, ${was:0:12}\$" <<< "$log" && [ -z "$kept" ]' ;;
      local) t "a newer record the box had not published: the ref does not move, the record is on the comms ref" '[ "$now" = "$was" ] && grep -q "^later words" <<< "$kept"' ;;
      none) git -C "$R/seat7$k" fetch -q origin refs/heads/ciproxy/none; t "null: nothing was published: INCOMPLETE (stopped) says so" 'git -C $R/seat7none show FETCH_HEAD:RESULT.md | grep -q "^VERDICT: INCOMPLETE (stopped .*enough)"' ;;
    esac
  done
  git -C "$R/seat5" fetch -q origin refs/heads/ciproxy/y
  t "the beat has ended with an ack" 'git -C $R/seat5 fetch -q origin refs/heads/handoff-wip/r11-ciproxy-y-comms && git -C $R/seat5 show FETCH_HEAD:PROGRESS.log | tail -1 | grep -q "DONE STOPPED: it is over" && git -C $R/seat5 show FETCH_HEAD:ACK.log | tail -1 | grep -q "STOP it is over"'
  mk seat6; H6="$R/home6"; mkdir -p "$H6"; F() { (cd "$R/seat6" && HOME="$H6" ROUND=11 COMMS_HALT_S=5 COMMS_POLL_S=1 "$@"); }
  F bash "$SELF" init fz >/dev/null; O_ send fz STOP >/dev/null; out=$(F perl -e 'alarm 30; exec @ARGV' bash "$SELF" loop 600) || true
  t "null: a fixer told STOP is told, and nothing of its is ended or published" 'echo "$out" | grep -q "loop: STOP" && [ -z "$(git -C $R/seat6 ls-remote origin refs/heads/ciproxy/fz)" ] && [ ! -d $H6/.seatcomms-r11-fz/halting ]'
  git -C "$R/orch" push -q origin :refs/heads/inbox/r11-fz; O_ send fz NOTE after >/dev/null
  t "send: counts on from the seat's ack after a deleted inbox" 'git -C $R/orch fetch -q origin refs/heads/inbox/r11-fz && git -C $R/orch show FETCH_HEAD:INBOX | grep -q "^2 "'
  git -C "$R/seat" fetch -q origin refs/heads/handoff-wip/r11-fx-comms
  t "fast-forward throughout: init's first commit is an ancestor of the tip" 'git -C $R/seat rev-list --first-parent FETCH_HEAD | tail -1 | xargs -I{} git -C $R/seat merge-base --is-ancestor {} FETCH_HEAD'
  t "a topic already round-scoped is kept (R11-VALVE-REFERENCE), a bare one is prefixed (rev-3659)" '[ "$(ROUND=11 bash $SELF --norm R11-VALVE-REFERENCE)" = "R11-VALVE-REFERENCE" ] && [ "$(ROUND=11 bash $SELF --norm rev-3659)" = "r11-rev-3659" ]'
  t "a bad topic is refused" '! ROUND=11 bash $SELF --norm "../handoff" 2>/dev/null'
  rm -rf "${R:?}"; [ $fail = 0 ] && echo "RESULT seat_comms self-test ok" || { echo "RESULT seat_comms self-test FAILED"; return 1; }
}

SELF=$(cd "$(dirname "$0")" && pwd)/$(basename "$0")
case "${1:-}" in
  --self-test) self_test;;
  --norm) _norm "$2";;
  send) shift; send "$@";;
  init) shift; init "$@";;
  hb|ckpt|inbox|loop|peek|halt) c=$1; shift; _env; "$c" "$@";;
  done) shift; done_ "$@";;
  *) sed -n '2,30p' "$0"; exit 2;;
esac
