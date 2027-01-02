# shellcheck shell=bash
# seat_name.sh, sourced: the git name of this seat for the tools and the hook that commit under one, and what
# they use when tools/ci/seats.py gives none. A name is there for a count; no tool stops its work over it.
#
#   seat_name <base>               set SEAT_WHO to what `seats.py name <base>` prints. When seats.py is absent, fails,
#                                  prints no such name or has not answered after SEAT_NAME_S seconds, SEAT_WHO is <base>
#                                  and one line on stderr says so. Returns 0 always. One question per program: a later
#                                  call, also in a subshell, gives the same name, so a check compares what was used.
#   seat_name_fake <case> <dir>    for the callers' self-tests: the path of a seats.py that is `absent`, `fails`, is `slow` (a name, a
#                                  minute late), or exits 0 with `empty` or `rubbish` output
#
# HPO_SEATS_PY names another seats.py (a self-test's). Bash 3.2 and no `timeout`: a local seat's machine has neither newer.
declare -F seat_name >/dev/null && return 0  # sourced twice in one program: its answer stands
SEAT_WHO=; SEAT_NAME_S=5
SEAT_NAME_DIR=$(cd "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)

seat_name() {
  local py=${HPO_SEATS_PY:-$SEAT_NAME_DIR/../../ci/seats.py} out pid end rc got= line why=
  [ "${SEAT_WHO%% *}" != "$1" ] || return 0
  SEAT_WHO=$1
  if [ ! -f "$py" ]; then why="there is no seats.py"
  elif ! out=$(mktemp -d 2>/dev/null); then why="no temporary directory"
  else
    # Its output goes to files: a process it leaves behind would hold a pipe open, and the caller with it.
    # No command below may fail bare: most callers run under errexit, and a stop here is a stop over a name.
    python3 -I "$py" name "$1" > "$out/name" 2> "$out/err" < /dev/null &
    pid=$!; end=$((SECONDS + SEAT_NAME_S + 1))
    while kill -0 "$pid" 2>/dev/null; do
      if [ "$SECONDS" -ge "$end" ]; then why="seats.py gave no answer in $SEAT_NAME_S s"; kill -9 "$pid" 2>/dev/null || :; break; fi
      sleep 0.05 2>/dev/null || :
    done
    rc=0; wait "$pid" 2>/dev/null || rc=$?
    if [ -z "$why" ]; then
      IFS= read -r -n 200 got < "$out/name" || :  # a line without end would end the shell
      if [ "$rc" -ne 0 ]; then
        while IFS= read -r line; do got=$line; done < "$out/err"
        why="seats.py failed (rc $rc): ${got:0:200}"
      elif [[ $got =~ ^"$1"(\ [0-9a-f]{12})?$ ]]; then SEAT_WHO=$got
      else why="seats.py printed no name"; fi
    fi
    rm -rf "$out" 2>/dev/null || :
  fi
  [ -z "$why" ] || echo "seat name: $why; commits carry the plain name $1, which names no session" >&2
  return 0
}

seat_name_fake() {
  case $1 in
    fails) printf 'import sys\nsys.exit("broken")\n' > "$2/seats-fails.py" ;;
    empty) : > "$2/seats-empty.py" ;;
    rubbish) printf 'print("rubbish")\n' > "$2/seats-rubbish.py" ;;
    slow) printf 'import sys, time\ntime.sleep(60)\nprint(sys.argv[-1] + " 000000000000")\n' > "$2/seats-slow.py" ;;
  esac
  echo "$2/seats-$1.py"
}
