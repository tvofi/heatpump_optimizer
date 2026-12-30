#!/bin/bash
# The merge-train launcher: one invocation shape for `merge_train.py batch`.
#
#   tools/audit/seat/train.sh --queue Q.json --repo OWNER/REPO --state-dir DIR \
#                             (--lease FILE | --owner-session S --end-time T --sign-of-effect E) \
#                             [--pinned-head SHA] [--live-head SHA | --head-ref REF] \
#                             [--checkout DIR] [--min-runs N] [--mandate ID | --no-mandate] \
#                             [--ignore-red CONTEXT]... [--no-overlap] [--no-approval-carry] \
#                             [--no-skip-bad] [--no-free-holders] [--no-bot-prs] \
#                             [--no-pre-flight] [--main-moved-tries N] [--self-test]
#   tools/audit/seat/train.sh add <pr> <verdict> --repo OWNER/REPO --state-dir DIR \
#                             [--verdict-comment ID] [--priority] [--front] [--only] [any flag above but --queue]
#
# `add` loads one verdicted pull request into the state dir's live train -- it
# joins the batch after the one running. With no train live, it starts one
# with the flags given whose first batch is the entry plus every ready verdicted
# pull request (merge_train.py's `add`, `Train.ready_batch`). `--only` below, or
# `--queue Q.json`, starts over a chosen set; `merge_train.py queue` prints the
# ready set without starting anything. One flock, one train per state dir,
# ALREADY for a pull request already queued, ADD REFUSED <rule> for one the
# admission refuses. It never takes the pidfile itself.
#
# `add ... --priority` marks the entry HOTFIX: the train drains its spool into the
# next batch priority entries first, then critical-path entries, then arrival order.
# `add ... --front` is merge_train.py's `add --front`: the entry goes first in the
# live train's next batch, never a fresh train over everything ready.
# `add ... --only` is merge_train.py's `add --only`: a train the add starts runs
# the entry alone, no other ready pull request joining its first batch.
#
# What it adds over calling merge_train.py by hand, which the orchestrator's
# scratch re-duplicated once per session before this existed:
#   * the seat venv (seat_venv.sh's venv-ci, the pinned 3.14) first on PATH --
#     prepr's no-copies and the f-string checks refuse on an ambient 3.11;
#   * the child python runs UNBUFFERED (`python3 -u`): a detached caller's log
#     shows a train stop, a SKIP line or an OVERLAP recarry in real time, not
#     after a block buffer fills;
#   * a pidfile per state dir refusing a second live train on the same state
#     (two concurrent trains on one state dir have corrupted a queue mid-run).
#     The train it runs takes merge_train.py's repository lock (`repo_train`),
#     so a second train on main under another state dir refuses too;
#   * the log and the exit code under the state dir (train.log, rc), so a
#     detached caller and the next session read the same places.
# A launch runs the recommended set, `RECOMMENDED` in merge_train.py (the merge
# seat's contract names it by reference): --overlap, --approval-carry,
# --skip-bad, --free-holders, --bot-prs, --pre-flight (merge_train.py's own
# help states each). Each has an off switch, --no-<flag>; the old --<flag>
# spelling is still accepted and changes nothing. `--main-moved-tries N` is
# no flag of the set and passes through. The effective set and the mandate are
# printed on the launch line. The mandate is --mandate ID, else the one line of
# $STATE_DIR/mandate (a comment id) when that file exists; --no-mandate turns
# both off. The gate still reads the id at every merge. Without
# --checkout the child runs from the repository root this script sits in.
# Foreground by design: the caller detaches (`nohup ... &`) and owns the
# schedule; this script owns only the invocation shape.

set -u

die() { echo "train.sh: REFUSE: $*" >&2; exit 2; }

usage() { sed -n '2,24p' "$0" >&2; exit 2; }

# The recommended set, read from the one definition (RECOMMENDED in
# merge_train.py); a source read, not an import, so no interpreter is needed.
recommended() {
  grep '^RECOMMENDED = (' "$(dirname -- "$0")/merge_train.py" | grep -o '"--[a-z-]*"' | tr -d '"'
}

# The checkout's tools against the promoted tools ref (PC-1113-10's first addendum: a train run from a
# checkout days behind main drove every recarry and merge with tools main had replaced). Every
# tool the train runs is <checkout>'s: merge_train.py, remerge_main.sh, the App push. So after a
# fetch of origin main INTO that checkout, pr_args.sh's pr_tools_fresh -- open_pr.sh's and
# update_pr.sh's rule, toolchain.py `behind --bound 0` -- refuses a checkout that toolchain/stable has
# seat-path commits over; HPO_ALLOW_STALE_TOOLS=1 names it and goes on. A plain git fetch, unretried: the
# seat venv's python3 is first on PATH by now, and a refused launch is relaunched by its caller.
checkout_fresh() { # <checkout>: rc 0 with any NOTICE printed, else the REFUSE via die
  local f r=0
  git -C "$1" fetch -q origin main 2>/dev/null \
    || die "could not fetch origin main into $1, so whether its tools are behind main is unknown (fail closed): fetch it, then relaunch"
  f=$(. "$(dirname -- "$0")/pr_args.sh" && PR_ARGS_DIR=$1 PR_NAME=train.sh pr_tools_fresh 2>&1) || r=$?
  [ "$r" = 0 ] || die "${f#train.sh: REFUSE: }"  # mut:trainfresh
  [ -z "$f" ] || printf '%s\n' "$f" >&2
}

# Every background train launch carries a loop lease (owner session, end time, one named sign of
# effect), checked and registered through the one owner hooks/liveness.py before writing train.pid or
# launching. A lease file goes alone: any field beside it is refused there.
lease_take() { # <guard> <out-file> <checkout>: registers the lease and sets lease_note, or refuses via die (fail closed)
  local la=(--check-lease)
  [ -z "$lease_file" ] || la+=("$lease_file")
  [ -z "$owner_session" ] || la+=(--owner-session "$owner_session")
  [ -z "$end_time" ] || la+=(--end-time "$end_time")
  [ -z "$sign_of_effect" ] || la+=(--sign-of-effect "$sign_of_effect")
  [ -z "$pinned_head" ] || la+=(--pinned-head "$pinned_head")
  [ -z "$live_head" ] || la+=(--live-head "$live_head")
  [ -z "$head_ref" ] || la+=(--head-ref "$head_ref")
  lease_note=$(python3 -I "$1" ${la[@]+"${la[@]}"} --name "train-$$" --repo "$3" --register "$2" 2>&1) || die "$lease_note"
}

selftest=0
add_pr="" add_verdict="" add_comment="" add_prio="" add_front="" add_only="" add_flags=()
if [ "${1:-}" = add ]; then
  [ $# -ge 3 ] || die "add needs <pr> <verdict>"
  add_pr=$2; add_verdict=$3; shift 3
  # The flags a started train gets: everything given but --verdict-comment.
  rest=("$@"); set --
  while [ ${#rest[@]} -gt 0 ]; do
    if [ "${rest[0]}" = --verdict-comment ]; then
      [ ${#rest[@]} -ge 2 ] || die "--verdict-comment needs a value"
      add_comment=${rest[1]}; rest=("${rest[@]:2}")
    elif [ "${rest[0]}" = --priority ]; then
      add_prio=--priority; rest=("${rest[@]:1}")  # the spool's drain order, not a train flag (P312)
    elif [ "${rest[0]}" = --front ]; then
      add_front=--front; rest=("${rest[@]:1}")    # merge_train.py add's, not a train flag (P112)
    elif [ "${rest[0]}" = --only ]; then
      add_only=--only; rest=("${rest[@]:1}")      # merge_train.py add's: the started train's first batch
    else
      [ "${rest[0]}" = --queue ] && die "add takes no --queue: a started train's first batch is the added entry plus every ready verdicted pull request; start over an exact set with train.sh --queue Q.json, or add --only"
      add_flags+=("${rest[0]}"); set -- "$@" "${rest[0]}"; rest=("${rest[@]:1}")
    fi
  done
fi
queue="" repo="" checkout="" state="" minruns=1 mandate="" nomandate=""
lease_file=${HPO_LOOP_LEASE:-} owner_session=${HPO_LOOP_OWNER:-} end_time=${HPO_LOOP_END_TIME:-}
sign_of_effect=${HPO_LOOP_EFFECT:-} pinned_head=${HPO_LOOP_PINNED_HEAD:-}
live_head=${HPO_LOOP_LIVE_HEAD:-} head_ref=${HPO_LOOP_HEAD_REF:-} lease_note=""
off=" " opts=()
ignores=()
while [ $# -gt 0 ]; do
  case $1 in
    --queue) [ $# -ge 2 ] || die "--queue needs a value"; queue=$2; shift 2 ;;
    --repo) [ $# -ge 2 ] || die "--repo needs a value"; repo=$2; shift 2 ;;
    --state-dir) [ $# -ge 2 ] || die "--state-dir needs a value"; state=$2; shift 2 ;;
    --checkout) [ $# -ge 2 ] || die "--checkout needs a value"; checkout=$2; shift 2 ;;
    --min-runs) [ $# -ge 2 ] || die "--min-runs needs a value"; minruns=$2; shift 2 ;;
    --mandate) [ $# -ge 2 ] || die "--mandate needs a value"; mandate=$2; shift 2 ;;
    --lease) [ $# -ge 2 ] || die "--lease needs a value"; lease_file=$2; shift 2 ;;
    --owner-session) [ $# -ge 2 ] || die "--owner-session needs a value"; owner_session=$2; shift 2 ;;
    --end-time) [ $# -ge 2 ] || die "--end-time needs a value"; end_time=$2; shift 2 ;;
    --sign-of-effect) [ $# -ge 2 ] || die "--sign-of-effect needs a value"; sign_of_effect=$2; shift 2 ;;
    --pinned-head) [ $# -ge 2 ] || die "--pinned-head needs a value"; pinned_head=$2; shift 2 ;;
    --live-head) [ $# -ge 2 ] || die "--live-head needs a value"; live_head=$2; shift 2 ;;
    --head-ref) [ $# -ge 2 ] || die "--head-ref needs a value"; head_ref=$2; shift 2 ;;
    --ignore-red) [ $# -ge 2 ] || die "--ignore-red needs a value"
      ignores+=("--ignore-red" "$2"); shift 2 ;;
    --no-mandate) nomandate=1; shift ;;
    --no-overlap|--no-approval-carry|--no-skip-bad|--no-free-holders|--no-bot-prs|--no-pre-flight)
      off="$off--${1#--no-} "; shift ;;
    --overlap|--approval-carry|--skip-bad|--free-holders|--bot-prs|--pre-flight) shift ;;  # on already
    --main-moved-tries) [ $# -ge 2 ] || die "--main-moved-tries needs a value"
      opts+=("$1" "$2"); shift 2 ;;
    --self-test) selftest=1; shift ;;
    --help|-h) usage ;;
    *) die "unknown argument '$1'" ;;
  esac
done

# The effective set: RECOMMENDED less what a --no-<flag> switched off.
set_flags=()
for f in $(recommended); do
  case $off in *" $f "*) : ;; *) set_flags+=("$f") ;; esac
done
[ ${#set_flags[@]} -gt 0 ] || [ "$off" != " " ] || die "RECOMMENDED could not be read from merge_train.py"

# The mandate: --mandate ID, else the state dir's one-line `mandate` file.
mandate_note="none (owner reviews only)"
if [ -n "$nomandate" ]; then
  mandate=""
elif [ -n "$mandate" ]; then
  mandate_note="$mandate (--mandate)"
elif [ -n "$state" ] && [ -f "$state/mandate" ]; then
  mandate=$(head -n 1 "$state/mandate" | tr -d '[:space:]')
  case $mandate in
    ''|*[!0-9]*) die "$state/mandate must hold one comment id (digits), got '$mandate'" ;;
  esac
  mandate_note="$mandate (from $state/mandate)"
fi
effective="${set_flags[*]:-none}"

if [ "$selftest" = 1 ]; then
  [ -n "${PR_BOUND:-}" ] || { . "$(dirname -- "$0")/pr_args.sh" && pr_bounded train bash "$0" --self-test; echo "train.sh: REFUSE: pr_args.sh bound did not take; self-test not run" >&2; exit 2; }  # mut:trainbound
  unset HPO_LOOP_LEASE HPO_LOOP_OWNER HPO_LOOP_END_TIME HPO_LOOP_EFFECT HPO_LOOP_PINNED_HEAD HPO_LOOP_LIVE_HEAD HPO_LOOP_HEAD_REF
  # 0. every arm runs this script from a throwaway clone of a local origin, so each launch's
  #    checkout_fresh fetches that origin, never this repository's: a branch behind main would
  #    otherwise refuse its own self-test. The copy is of "$0", so a mutant is what runs. The
  #    origin is a plain repository on main, and "main moved" is a commit made in it.
  . "$(dirname -- "$0")/../../../tests/throwaway_git.sh" && throwaway_git_env
  if [ -z "${TRAIN_FX:-}" ]; then
    fx=$(mktemp -d)
    throwaway_git_init "$fx/o" -q -b main && mkdir -p "$fx/o/tools/audit/seat/hooks" "$fx/o/tests" \
      && cp "$0" "$fx/o/tools/audit/seat/train.sh" \
      && cp "$(dirname -- "$0")/hooks/liveness.py" "$fx/o/tools/audit/seat/hooks/liveness.py" \
      && cp "$(dirname -- "$0")/pr_args.sh" "$(dirname -- "$0")/merge_train.py" "$(dirname -- "$0")/toolchain.py" "$fx/o/tools/audit/seat/" \
      && cp "$(dirname -- "$0")/../../../tests/throwaway_git.sh" "$fx/o/tests/" \
      && git -C "$fx/o" add -A && git -C "$fx/o" commit -qm fixture && git -C "$fx/o" branch toolchain/stable \
      && throwaway_git_clone -q "$fx/o" "$fx/c" \
      || { rm -rf "$fx"; die "self-test: the fixture checkout could not be built"; }
    TRAIN_FX=$fx bash "$fx/c/tools/audit/seat/train.sh" --self-test; rc=$?
    rm -rf "$fx"; exit "$rc"
  fi
  fxclone() { throwaway_git_clone -q "$TRAIN_FX/o" "$1"; }  # a checkout of the fixture's origin
  # A stub venv python3 hands toolchain.py's freshness call and liveness.py's lease check to the
  # real interpreter, so each stub records the child's argv alone.
  tcpy="case \"\$2\" in */toolchain.py|*/liveness.py) exec $(command -v python3) \"\$@\" ;; esac"
  st_now=$(date -u +%s)
  st_end=$((st_now + 3600))
  st_past=$((st_now - 60))
  st_lease=(--owner-session st-owner --end-time "$st_end" --sign-of-effect merge-completed)
  # 1. missing required arguments refuse.
  for miss in "--repo x" "--state-dir x"; do
    if "$0" --queue /dev/null $miss >/dev/null 2>&1; then
      die "self-test: '$miss' alone did not refuse"
    fi
  done
  # 2. a live pidfile refuses a second train on the same state dir.
  st=$(mktemp -d)
  echo $$ > "$st/train.pid"
  if "$0" --queue /dev/null --repo x/r --state-dir "$st" >/dev/null 2>&1; then
    rm -rf "$st"
    die "self-test: a live pidfile did not refuse"
  fi
  rm -rf "$st"
  # 3. an unknown argument refuses.
  if "$0" --frobnicate >/dev/null 2>&1; then
    die "self-test: an unknown argument did not refuse"
  fi
  # 4. --ignore-red must reach the child with no stray empty element (a
  #    bash-3.2 `${arr[@]:-}` guard put one there; argparse then refused the
  #    stray positional before the flags were ever read). A stub venv-ci
  #    python3 records the argv it receives; the assertion is on that record,
  #    not on which refusal text came back -- the queue check fires before
  #    the child runs, so a refusal-text observable cannot see the bug.
  st=$(mktemp -d)
  mkdir -p "$st/venv-ci/bin" "$st/state"
  printf '#!/bin/bash\n%s\nfor a in "$@"; do printf "%%s\\n" "$a" >> "%s/argv"; done\nexit 0\n' "$tcpy" "$st" \
    > "$st/venv-ci/bin/python3"
  chmod +x "$st/venv-ci/bin/python3"
  : > "$st/queue.json"
  if ! HPO_STATE_DIR="$st" "$0" --queue "$st/queue.json" --repo x/r \
      --state-dir "$st/state" ${st_lease[@]+"${st_lease[@]}"} --ignore-red ctx >/dev/null 2>&1; then
    rm -rf "$st"
    die "self-test: the stubbed --ignore-red run did not succeed"
  fi
  if [ ! -s "$st/argv" ]; then
    rm -rf "$st"
    die "self-test: the stubbed python3 never ran (ambient fallback?)"
  fi
  # adjacency: the element after --ignore-red must be ctx, and no element
  # anywhere in the argv may be empty (a stray empty element IS the bug).
  flags=$(tr '\n' '|' < "$st/argv")
  case $flags in
    *"--min-runs|1|--ignore-red|ctx|"*) : ;;
    *)
      rm -rf "$st"
      die "self-test: --ignore-red argv shape wrong: $flags"
      ;;
  esac
  if [ "$(grep -c '^$' "$st/argv")" -gt 0 ]; then
    rm -rf "$st"
    die "self-test: an empty element reached the child argv"
  fi
  rm -rf "$st"
  # 5. an absent seat venv refuses with the build instruction -- the tool
  #    exists to stop an ambient-python3 train, so the fallback is a defect.
  st=$(mktemp -d)
  : > "$st/q"
  out=$(HPO_STATE_DIR="$st" "$0" --queue "$st/q" --repo x/r \
    --state-dir "$st/s" 2>&1)
  rc=$?
  rm -rf "$st"
  [ "$rc" = 2 ] || die "self-test: an absent venv did not refuse (rc=$rc)"
  case $out in
    *seat_venv.sh*) : ;;
    *) die "self-test: an absent venv refused without naming seat_venv.sh: $out" ;;
  esac
  # 6. the child python runs unbuffered (-u): a detached caller's log shows a
  #    SKIP report or an OVERLAP recarry in real time, not after a buffer
  #    fills. The old --<flag> spellings are no-ops: an explicit launch of
  #    all six has the argv of a bare one (the null control of arm 8).
  #    Same stub-argv technique as arm 4.
  st=$(mktemp -d)
  mkdir -p "$st/venv-ci/bin" "$st/state"
  printf '#!/bin/bash\n%s\nfor a in "$@"; do printf "%%s\\n" "$a" >> "%s/argv"; done\nexit 0\n' "$tcpy" "$st" \
    > "$st/venv-ci/bin/python3"
  chmod +x "$st/venv-ci/bin/python3"
  : > "$st/queue.json"
  if ! HPO_STATE_DIR="$st" "$0" --queue "$st/queue.json" --repo x/r \
      --state-dir "$st/state" ${st_lease[@]+"${st_lease[@]}"} --skip-bad --overlap >/dev/null 2>&1; then
    rm -rf "$st"
    die "self-test: the stubbed --skip-bad/--overlap run did not succeed"
  fi
  [ -s "$st/argv" ] || { rm -rf "$st"; die "self-test: the stubbed python3 never ran (ambient fallback?)"; }
  flags=$(tr '\n' '|' < "$st/argv")
  case $flags in
    "-u|tools/audit/seat/merge_train.py|batch|"*) : ;;
    *) rm -rf "$st"; die "self-test: the child is not run unbuffered (-u first): $flags" ;;
  esac
  case $flags in
    *"|--overlap|--approval-carry|--skip-bad|--free-holders|--bot-prs|--pre-flight|") : ;;
    *) rm -rf "$st"; die "self-test: an explicit --skip-bad/--overlap launch is not the recommended set: $flags" ;;
  esac
  rm -rf "$st"
  # 7. launched WITHOUT --checkout, the child runs from the REPOSITORY ROOT,
  #    where tools/audit/seat/merge_train.py is (R10-TICK-TRAIN). The default
  #    resolved to tools/, and every launch without --checkout died with
  #    "can't open file '<repo>/tools/tools/audit/seat/merge_train.py'".
  #    Arm 4's stub records argv only, so it never saw the cwd. The stub
  #    records its cwd; the new options reach the child too.
  st=$(mktemp -d)
  mkdir -p "$st/venv-ci/bin" "$st/state"
  printf '#!/bin/bash\n%s\npwd > "%s/cwd"\nfor a in "$@"; do printf "%%s\\n" "$a" >> "%s/argv"; done\nexit 0\n' "$tcpy" "$st" "$st" \
    > "$st/venv-ci/bin/python3"
  chmod +x "$st/venv-ci/bin/python3"
  : > "$st/queue.json"
  HPO_STATE_DIR="$st" "$0" --queue "$st/queue.json" --repo x/r --state-dir "$st/state" ${st_lease[@]+"${st_lease[@]}"} \
    --approval-carry --bot-prs --pre-flight --free-holders --main-moved-tries 2 >/dev/null 2>&1
  top=$(git -C "$(dirname "$0")" rev-parse --show-toplevel)
  ran=$(cat "$st/cwd" 2>/dev/null)
  [ -n "$ran" ] && [ "$(cd "$ran" && pwd -P)" = "$(cd "$top" && pwd -P)" ] \
    && [ -f "$ran/tools/audit/seat/merge_train.py" ] \
    || { rm -rf "$st"; die "self-test: launched without --checkout the child ran in '$ran', not the repository root $top"; }
  flags=$(tr '\n' '|' < "$st/argv")
  case $flags in
    *"|--bot-prs|--pre-flight|--main-moved-tries|2|") : ;;
    *) rm -rf "$st"; die "self-test: the train options did not reach the child argv: $flags" ;;
  esac
  rm -rf "$st"
  # 8. a bare launch runs the recommended set, every flag RECOMMENDED names and
  #    no other: its argv ends at the six, in RECOMMENDED's order, with no
  #    --mandate (no mandate file). The stub's python3 records the argv; the
  #    expected set is read from merge_train.py, so a flag dropped there
  #    (the mutant) leaves the launch without it and this arm refuses.
  st=$(mktemp -d)
  mkdir -p "$st/venv-ci/bin" "$st/state"
  printf '#!/bin/bash\n%s\nfor a in "$@"; do printf "%%s\\n" "$a" >> "%s/argv"; done\nexit 0\n' "$tcpy" "$st" \
    > "$st/venv-ci/bin/python3"
  chmod +x "$st/venv-ci/bin/python3"
  : > "$st/queue.json"
  bare=$(HPO_STATE_DIR="$st" "$0" --queue "$st/queue.json" --repo x/r --state-dir "$st/state" ${st_lease[@]+"${st_lease[@]}"} 2>&1)
  flags=$(tr '\n' '|' < "$st/argv" 2>/dev/null)
  want="--overlap|--approval-carry|--skip-bad|--free-holders|--bot-prs|--pre-flight"
  case $flags in
    *"|--min-runs|1|$want|") : ;;
    *) rm -rf "$st"; die "self-test: a bare launch is not the six-flag recommended set: $flags" ;;
  esac
  case $bare in
    *"set: $(echo "$want" | tr '|' ' ')"*"mandate: none (owner reviews only)"*) : ;;
    *) rm -rf "$st"; die "self-test: the bare launch line does not print the effective set and the mandate: $bare" ;;
  esac
  # 8a. --no-skip-bad removes exactly that one; the old spelling beside it is a no-op.
  : > "$st/argv"
  HPO_STATE_DIR="$st" "$0" --queue "$st/queue.json" --repo x/r --state-dir "$st/state" ${st_lease[@]+"${st_lease[@]}"} \
    --no-skip-bad --overlap >/dev/null 2>&1
  flags=$(tr '\n' '|' < "$st/argv" 2>/dev/null)
  case $flags in
    *"|--min-runs|1|--overlap|--approval-carry|--free-holders|--bot-prs|--pre-flight|") : ;;
    *) rm -rf "$st"; die "self-test: --no-skip-bad did not remove exactly --skip-bad: $flags" ;;
  esac
  # 8c. the mandate: a state dir's one-line file passes --mandate <id> and prints its source;
  #     --no-mandate turns it off; an explicit --mandate beats the file; a bad file refuses.
  echo 4242 > "$st/state/mandate"
  : > "$st/argv"
  out=$(HPO_STATE_DIR="$st" "$0" --queue "$st/queue.json" --repo x/r --state-dir "$st/state" ${st_lease[@]+"${st_lease[@]}"} 2>&1)
  flags=$(tr '\n' '|' < "$st/argv" 2>/dev/null)
  case $flags in
    *"|--pre-flight|--mandate|4242|") : ;;
    *) rm -rf "$st"; die "self-test: the state dir's mandate file did not reach the child: $flags" ;;
  esac
  case $out in
    *"mandate: 4242 (from $st/state/mandate)"*) : ;;
    *) rm -rf "$st"; die "self-test: the mandate source was not printed: $out" ;;
  esac
  : > "$st/argv"
  HPO_STATE_DIR="$st" "$0" --queue "$st/queue.json" --repo x/r --state-dir "$st/state" ${st_lease[@]+"${st_lease[@]}"} --no-mandate >/dev/null 2>&1
  case $(tr '\n' '|' < "$st/argv") in
    *"--mandate"*) rm -rf "$st"; die "self-test: --no-mandate still passed a mandate" ;;
  esac
  : > "$st/argv"
  HPO_STATE_DIR="$st" "$0" --queue "$st/queue.json" --repo x/r --state-dir "$st/state" ${st_lease[@]+"${st_lease[@]}"} --mandate 7 >/dev/null 2>&1
  case $(tr '\n' '|' < "$st/argv") in
    *"|--mandate|7|") : ;;
    *) rm -rf "$st"; die "self-test: an explicit --mandate did not win over the file" ;;
  esac
  echo "not a number" > "$st/state/mandate"
  if HPO_STATE_DIR="$st" "$0" --queue "$st/queue.json" --repo x/r --state-dir "$st/state" ${st_lease[@]+"${st_lease[@]}"} >/dev/null 2>&1; then
    rm -rf "$st"; die "self-test: a malformed mandate file did not refuse"
  fi
  rm -rf "$st"
  # 8b. the child's exit status is the train's: it reaches TRAIN_RC, $state/rc and
  #     train.sh's own exit through the asynchronous launch's `wait` (a `|| :`
  #     there passed every other arm, #2524's round-4 review).
  st=$(mktemp -d)
  mkdir -p "$st/venv-ci/bin" "$st/state"
  printf '#!/bin/bash\n%s\nexit 3\n' "$tcpy" > "$st/venv-ci/bin/python3"
  chmod +x "$st/venv-ci/bin/python3"
  : > "$st/queue.json"
  HPO_STATE_DIR="$st" "$0" --queue "$st/queue.json" --repo x/r --state-dir "$st/state" ${st_lease[@]+"${st_lease[@]}"} >/dev/null 2>&1; rc=$?
  src=$(cat "$st/state/rc" 2>/dev/null); lrc=$(grep -o 'TRAIN_RC=[0-9]*' "$st/state/train.log" 2>/dev/null)
  rm -rf "$st"
  [ "$rc $src $lrc" = "3 3 TRAIN_RC=3" ] \
    || die "self-test: a child exiting 3 left train.sh rc $rc, state/rc '$src', log '$lrc'"
  # 9. a stopped train ends its whole tree (R10-PUSHER-REAP): TERM or HUP to the pid
  #    in train.pid reaches the merge_train.py child, the tree under it is reaped,
  #    and the pidfile goes only once that tree is gone. A pidfile removed while
  #    the train still runs lets a second train start on the same state dir. The
  #    child is a stub running a two-level tree (5 pids, the review's harness);
  #    the seat venv's python3 is the ambient one. "early": the pidfile was gone
  #    while a pid of the tree was still alive.
  for sig in TERM HUP; do
    st=$(mktemp -d)
    fxclone "$st/C"; mkdir -p "$st/venv-ci/bin" "$st/state" "$st/C/tools/audit/seat"
    ln -s "$(command -v python3)" "$st/venv-ci/bin/python3"
    printf '#!/bin/bash\necho $$ >> "%s/pids"\nbash -c '"'"'sleep 30; :'"'"' & echo $! >> "%s/pids"\nbash -c '"'"'sleep 30 & echo $! >> "$0"; wait'"'"' "%s/pids" & echo $! >> "%s/pids"\nwait\n' \
      "$st" "$st" "$st" "$st" > "$st/tree.sh"
    printf 'import os, subprocess\nopen("%s", "a").write("%%d\\n" %% os.getpid())\nsubprocess.Popen(["bash", "%s"]).wait()\n' \
      "$st/pids" "$st/tree.sh" > "$st/C/tools/audit/seat/merge_train.py"
    : > "$st/queue.json"; : > "$st/pids"
    HPO_STATE_DIR="$st" "$0" --queue "$st/queue.json" --repo x/r --state-dir "$st/state" --checkout "$st/C" ${st_lease[@]+"${st_lease[@]}"} >/dev/null 2>&1 &
    lp=$!; k=0
    while [ "$(wc -l < "$st/pids")" -lt 5 ] && [ $k -lt 200 ]; do sleep 0.05; k=$((k + 1)); done
    tn=$(wc -l < "$st/pids" | tr -d ' '); held=$(cat "$st/state/train.pid" 2>/dev/null)
    tlive() { live=0; for p in $(cat "$st/pids"); do
      kill -0 "$p" 2>/dev/null && [ "$(ps -o stat= -p "$p" | cut -c1)" != Z ] && live=$((live + 1)); done; }
    kill -"$sig" "$held" 2>/dev/null; early=none; k=0
    while [ $k -lt 100 ]; do
      [ -f "$st/state/train.pid" ] && pf=1 || pf=0
      tlive
      [ "$pf" = 0 ] && [ "$live" -gt 0 ] && early=early
      [ "$pf" = 0 ] && [ "$live" = 0 ] && ! kill -0 "$lp" 2>/dev/null && break
      sleep 0.05; k=$((k + 1))
    done 2>/dev/null  # the shell reports the launcher's signal death here
    { wait "$lp"; } 2>/dev/null; tlive
    for p in $(cat "$st/pids"); do kill -KILL "$p" 2>/dev/null; done
    pf=$([ -f "$st/state/train.pid" ] && echo present || echo removed)
    rm -rf "$st"
    [ "$tn $held $live $pf $early" = "5 $lp 0 removed none" ] \
      || die "self-test: $sig to the train (pid $held, launcher $lp) left $live of $tn pids of its tree alive (pidfile $pf, $early)"
  done
  # 10. merge_train.py stops first, as the reap's lead: its own stop TERMs the tool it
  #     runs and releases the train's hold, which a TERM to the whole tree at once
  #     would cut short. The stub's child G marks a TERM it gets; the stub, TERMed,
  #     waits 0.5 s, writes "early" when G was TERMed beside it, then ends G.
  st=$(mktemp -d)
  fxclone "$st/C"; mkdir -p "$st/venv-ci/bin" "$st/state" "$st/C/tools/audit/seat"
  ln -s "$(command -v python3)" "$st/venv-ci/bin/python3"
  printf 'import os, signal, subprocess, sys, time\nopen("%s/pids", "a").write("%%d\\n" %% os.getpid())\ng = subprocess.Popen(["bash", "-c", "trap \\"echo G >> %s/marks; exit 0\\" TERM; while :; do sleep 0.1; done"])\nopen("%s/pids", "a").write("%%d\\n" %% g.pid)\ndef stop(*_):\n    time.sleep(0.5)\n    if "G" in open("%s/marks").read(): open("%s/marks", "a").write("early\\n")\n    g.terminate(); g.wait(); sys.exit(143)\nsignal.signal(signal.SIGTERM, stop)\nwhile True: time.sleep(0.1)\n' \
    "$st" "$st" "$st" "$st" "$st" > "$st/C/tools/audit/seat/merge_train.py"
  : > "$st/queue.json"; : > "$st/pids"; : > "$st/marks"
  HPO_STATE_DIR="$st" "$0" --queue "$st/queue.json" --repo x/r --state-dir "$st/state" --checkout "$st/C" ${st_lease[@]+"${st_lease[@]}"} >/dev/null 2>&1 &
  lp=$!; k=0
  while [ "$(wc -l < "$st/pids")" -lt 2 ] && [ $k -lt 200 ]; do sleep 0.05; k=$((k + 1)); done
  kill -TERM "$(cat "$st/state/train.pid" 2>/dev/null)" 2>/dev/null
  { wait "$lp"; } 2>/dev/null
  tlive
  for p in $(cat "$st/pids"); do kill -KILL "$p" 2>/dev/null; done
  marks=$(tr '\n' ' ' < "$st/marks"); pf=$([ -f "$st/state/train.pid" ] && echo present || echo removed)
  rm -rf "$st"
  [ "$live $marks$pf" = "0 G removed" ] \
    || die "self-test: a TERMed train did not stop merge_train.py first (alive $live, marks '$marks', pidfile $pf)"
  # 11. `add` hands merge_train.py's `add` the pull request, the verdict and its
  #     comment. It also hands it the train.sh flags a started train gets after `--` (the comment
  #     not among them, --front and --only before `--`). It takes no pidfile: it is no train.
  #     --queue is refused.
  st=$(mktemp -d)
  mkdir -p "$st/venv-ci/bin" "$st/state"
  printf '#!/bin/bash\n%s\nfor a in "$@"; do printf "%%s\\n" "$a" >> "%s/argv"; done\nexit 0\n' "$tcpy" "$st" \
    > "$st/venv-ci/bin/python3"
  chmod +x "$st/venv-ci/bin/python3"
  sha=$(printf 'a%.0s' $(seq 40))
  HPO_STATE_DIR="$st" "$0" add 7 "$sha" --repo x/r --state-dir "$st/state" --verdict-comment 42 --front --only --overlap \
    >/dev/null 2>&1; rc=$?
  flags=$(tr '\n' '|' < "$st/argv" 2>/dev/null)
  pidf=$([ -f "$st/state/train.pid" ] && echo present || echo absent)
  HPO_STATE_DIR="$st" "$0" add 7 "$sha" --repo x/r --state-dir "$st/state" --queue q >/dev/null 2>&1; qrc=$?
  rm -rf "$st"
  [ "$rc $pidf $qrc" = "0 absent 2" ] || die "self-test: add left rc $rc, pidfile $pidf, --queue rc $qrc"
  case $flags in
    "-u|tools/audit/seat/merge_train.py|add|7|$sha|--repo|x/r|--state-dir|"*"|--verdict-comment|42|--front|--only|--|--repo|x/r|--state-dir|"*"|--overlap|") : ;;
    *) die "self-test: add's argv shape wrong: $flags" ;;
  esac
  # 12. the checkout's tools against the promoted toolchain/stable (checkout_fresh). A commit lands on
  #     the fixture origin's main after the checkout was cut. Under docs/, promoted, the launch runs
  #     (null control). Under tools/pr unpromoted it runs too (null control: main moving stales no
  #     seat). But promoted, the launch and `add` refuse STALE CHECKOUT before the child runs, and
  #     HPO_ALLOW_STALE_TOOLS=1 names it and goes on. Last, because the origin stays moved.
  st=$(mktemp -d)
  mkdir -p "$st/venv-ci/bin" "$st/state"
  printf '#!/bin/bash\n%s\nfor a in "$@"; do printf "%%s\\n" "$a" >> "%s/argv"; done\nexit 0\n' "$tcpy" "$st" \
    > "$st/venv-ci/bin/python3"
  chmod +x "$st/venv-ci/bin/python3"
  : > "$st/queue.json"
  mainadds() { mkdir -p "$TRAIN_FX/o/$(dirname "$1")" && echo m > "$TRAIN_FX/o/$1" && git -C "$TRAIN_FX/o" add "$1" \
    && git -C "$TRAIN_FX/o" commit -qm "main: $1"; }
  promote() { git -C "$TRAIN_FX/o" branch -f toolchain/stable main; }
  launch() { rm -f "$st/argv"; out=$(HPO_STATE_DIR="$st" "$@" 2>&1); rc=$?; ran=$([ -s "$st/argv" ] && echo ran || echo unrun); }
  mainadds docs/zz && promote
  launch "$0" --queue "$st/queue.json" --repo x/r --state-dir "$st/state" ${st_lease[@]+"${st_lease[@]}"}
  case "$rc $ran $out" in "0 ran "*STALE*) bad="docs: $rc $ran stale" ;; "0 ran "*) bad="" ;; *) bad="docs: $rc $ran $out" ;; esac
  mainadds tools/pr/zz
  launch "$0" --queue "$st/queue.json" --repo x/r --state-dir "$st/state" ${st_lease[@]+"${st_lease[@]}"}
  case "$rc $ran $out" in "0 ran "*STALE*) bad="$bad|unpromoted: $rc $ran stale" ;; "0 ran "*) : ;; *) bad="$bad|unpromoted: $rc $ran $out" ;; esac
  promote
  launch "$0" --queue "$st/queue.json" --repo x/r --state-dir "$st/state" ${st_lease[@]+"${st_lease[@]}"}
  case "$rc $ran $out" in "2 unrun "*"train.sh: REFUSE: STALE CHECKOUT "*" behind toolchain/stable "*" by 1 commit(s) touching tools/audit/seat tools/pr tools/audit/carry_audit.py"*) : ;; *) bad="$bad|stale: $rc $ran $out" ;; esac
  launch "$0" add 7 "$sha" --repo x/r --state-dir "$st/state"
  case "$rc $ran $out" in "2 unrun "*"REFUSE: STALE CHECKOUT"*) : ;; *) bad="$bad|add: $rc $ran $out" ;; esac
  HPO_ALLOW_STALE_TOOLS=1 launch "$0" --queue "$st/queue.json" --repo x/r --state-dir "$st/state" ${st_lease[@]+"${st_lease[@]}"}
  case "$rc $ran $out" in "0 ran "*"train.sh: NOTICE: STALE CHECKOUT"*) : ;; *) bad="$bad|allow: $rc $ran $out" ;; esac
  rm -rf "$st"
  [ -z "$bad" ] || die "self-test: the checkout's freshness misjudged: $bad"
  # 13. loop lease required: missing, partial (each field), and expired leases refuse rc 2
  #     before writing train.pid or launching merge_train.py.
  st=$(mktemp -d)
  mkdir -p "$st/venv-ci/bin" "$st/state"
  printf '#!/bin/bash\n%s\nfor a in "$@"; do printf "%%s\\n" "$a" >> "%s/argv"; done\nexit 0\n' "$tcpy" "$st" \
    > "$st/venv-ci/bin/python3"
  chmod +x "$st/venv-ci/bin/python3"
  : > "$st/queue.json"
  bad=""
  for spec in \
    "none|" \
    "no-owner|--end-time|$st_end|--sign-of-effect|merge-completed" \
    "no-end|--owner-session|s|--sign-of-effect|merge-completed" \
    "no-effect|--owner-session|s|--end-time|$st_end" \
    "expired|--owner-session|s|--end-time|$st_past|--sign-of-effect|merge-completed"; do
    tag=${spec%%|*}; rest=${spec#*|}
    rm -f "$st/argv" "$st/state/train.pid"
    if [ -n "$rest" ]; then
      IFS='|' read -r -a lopts <<< "$rest"
      out=$(HPO_STATE_DIR="$st" "$0" --queue "$st/queue.json" --repo x/r --state-dir "$st/state" ${lopts[@]+"${lopts[@]}"} 2>&1); rc=$?
    else
      out=$(HPO_STATE_DIR="$st" "$0" --queue "$st/queue.json" --repo x/r --state-dir "$st/state" 2>&1); rc=$?
    fi
    if [ "$rc" != 2 ] || [ -s "$st/argv" ] || [ -f "$st/state/train.pid" ]; then
      bad="$bad|$tag: rc=$rc ran=$([ -s "$st/argv" ] && echo y || echo n) pid=$([ -f "$st/state/train.pid" ] && echo y || echo n)"
    fi
  done
  # 14. moved head refuses rc 2 (both inline --live-head and --head-ref against a moved repo ref).
  old_h=$(printf '1%.0s' $(seq 40)); new_h=$(printf '2%.0s' $(seq 40))
  rm -f "$st/argv" "$st/state/train.pid"
  out=$(HPO_STATE_DIR="$st" "$0" --queue "$st/queue.json" --repo x/r --state-dir "$st/state" ${st_lease[@]+"${st_lease[@]}"} \
    --pinned-head "$old_h" --live-head "$new_h" 2>&1); rc=$?
  case "$rc:$out:$([ -s "$st/argv" ] && echo y || echo n):$([ -f "$st/state/train.pid" ] && echo y || echo n)" in
    2:*"head moved"*:n:n) : ;;
    *) bad="$bad|moved-inline: rc=$rc out=$out" ;;
  esac
  # 15. valid --lease FILE (including a watcher silent for 24h) starts rc 0 and logs LEASE OK.
  fxclone "$st/C"
  cur_h=$(git -C "$st/C" rev-parse HEAD)
  touch -t 202001010000 "$st/quiet.log" 2>/dev/null || :
  printf '{"name":"quiet-train","owner_session":"orch-s13","end_time":%s,"sign_of_effect":"merge-completed","log":"%s/quiet.log","pinned_head":"%s","head_ref":"refs/heads/main"}\n' \
    "$st_end" "$st" "$cur_h" > "$st/lease.json"
  rm -f "$st/argv" "$st/state/train.pid"
  out=$(HPO_STATE_DIR="$st" "$0" --queue "$st/queue.json" --repo x/r --state-dir "$st/state" --checkout "$st/C" --lease "$st/lease.json" 2>&1); rc=$?
  case "$rc:$out:$([ -s "$st/argv" ] && echo y || echo n)" in
    0:*"LEASE OK quiet-train"*:y) : ;;
    *) bad="$bad|valid-lease: rc=$rc out=$out" ;;
  esac
  # Moved head via --head-ref against the fixture checkout refuses rc 2.
  printf '{"name":"moved-train","owner_session":"orch-s13","end_time":%s,"sign_of_effect":"merge-completed","pinned_head":"%s","head_ref":"refs/heads/main"}\n' \
    "$st_end" "$old_h" > "$st/moved.json"
  rm -f "$st/argv" "$st/state/train.pid"
  out=$(HPO_STATE_DIR="$st" "$0" --queue "$st/queue.json" --repo x/r --state-dir "$st/state" --checkout "$st/C" --lease "$st/moved.json" 2>&1); rc=$?
  case "$rc:$out:$([ -s "$st/argv" ] && echo y || echo n):$([ -f "$st/state/train.pid" ] && echo y || echo n)" in
    2:*"head moved"*:n:n) : ;;
    *) bad="$bad|moved-ref: rc=$rc out=$out" ;;
  esac
  rm -rf "$st"
  [ -z "$bad" ] || die "self-test: loop lease guard failed: $bad"
  # 15b. B5: --lease mixed with an inline field or a pin refuses rc 2 with "not both"; missing hooks/liveness.py refuses rc 2 naming it;
  #      a lease that cannot be registered refuses rc 2.
  st=$(mktemp -d)
  mkdir -p "$st/venv-ci/bin" "$st/state" "$st/noguard/tools/audit/seat"
  printf '#!/bin/bash\n%s\nfor a in "$@"; do printf "%%s\\n" "$a" >> "%s/argv"; done\nexit 0\n' "$tcpy" "$st" \
    > "$st/venv-ci/bin/python3"
  chmod +x "$st/venv-ci/bin/python3"
  : > "$st/queue.json"
  fxclone "$st/C"
  printf '{"name":"mx","owner_session":"s","end_time":%s,"sign_of_effect":"e"}\n' "$st_end" > "$st/mx.json"
  bad=""
  for mix in "--owner-session|x" "--end-time|$st_end" "--sign-of-effect|e" "--pinned-head|$new_h" "--head-ref|refs/heads/main" "--live-head|$new_h"; do
    mk=${mix%%|*}; mv=${mix#*|}
    rm -f "$st/argv" "$st/state/train.pid"
    out=$(HPO_STATE_DIR="$st" "$0" --queue "$st/queue.json" --repo x/r --state-dir "$st/state" --checkout "$st/C" --lease "$st/mx.json" "$mk" "$mv" 2>&1); rc=$?
    case "$rc:$out:$([ -s "$st/argv" ] && echo y || echo n):$([ -f "$st/state/train.pid" ] && echo y || echo n)" in
      2:*"not both"*:n:n) : ;;
      *) bad="$bad|mix-$mk: rc=$rc out=$out" ;;
    esac
  done
  : > "$st/leases"  # a file where the registrations go
  rm -f "$st/argv" "$st/state/train.pid"
  out=$(HPO_STATE_DIR="$st" "$0" --queue "$st/queue.json" --repo x/r --state-dir "$st/state" --checkout "$st/C" --lease "$st/mx.json" 2>&1); rc=$?
  case "$rc:$out:$([ -s "$st/argv" ] && echo y || echo n):$([ -f "$st/state/train.pid" ] && echo y || echo n)" in
    2:*"could not register"*:n:n) : ;;
    *) bad="$bad|unregistered: rc=$rc out=$out" ;;
  esac
  rm -f "$st/leases"
  cp "$0" "$st/noguard/tools/audit/seat/train.sh"
  cp "$(dirname -- "$0")/pr_args.sh" "$(dirname -- "$0")/merge_train.py" "$(dirname -- "$0")/toolchain.py" "$st/noguard/tools/audit/seat/"
  rm -f "$st/argv" "$st/state/train.pid"
  out=$(HPO_STATE_DIR="$st" bash "$st/noguard/tools/audit/seat/train.sh" --queue "$st/queue.json" --repo x/r --state-dir "$st/state" --checkout "$st/C" ${st_lease[@]+"${st_lease[@]}"} 2>&1); rc=$?
  case "$rc:$out:$([ -s "$st/argv" ] && echo y || echo n):$([ -f "$st/state/train.pid" ] && echo y || echo n)" in
    2:*"$st/noguard/tools/audit/seat/hooks/liveness.py"*:n:n) : ;;
    *) bad="$bad|noguard: rc=$rc out=$out" ;;
  esac
  rm -rf "$st"
  [ -z "$bad" ] || die "self-test: B5 lease guard refusals failed: $bad"
  # 15c. B2 + origin head: running train registers leases/train-<pid>.json, ends its whole tree on expiry
  #      and on moved origin head (without local fetch), and removes pidfile + lease file on exit.
  st=$(mktemp -d)
  throwaway_git_init "$st/o2" -q -b main && mkdir -p "$st/o2/tools/audit/seat/hooks" "$st/venv-ci/bin" "$st/state"
  cp "$0" "$st/o2/tools/audit/seat/train.sh"
  cp "$(dirname -- "$0")/pr_args.sh" "$(dirname -- "$0")/toolchain.py" "$st/o2/tools/audit/seat/"
  cp "$(dirname -- "$0")/hooks/liveness.py" "$st/o2/tools/audit/seat/hooks/liveness.py"
  cat > "$st/o2/tools/audit/seat/merge_train.py" <<PYEOF
RECOMMENDED = ("--overlap", "--approval-carry", "--skip-bad", "--free-holders", "--bot-prs", "--pre-flight")
import os, subprocess, time
pf = "$st/tpids"
open(pf, "a").write("%d\n" % os.getpid())
g = subprocess.Popen(["bash", "-c", "sleep 30"])
open(pf, "a").write("%d\n" % g.pid)
g.wait()
PYEOF
  git -C "$st/o2" add -A && git -C "$st/o2" commit -qm fx2 && git -C "$st/o2" branch toolchain/stable
  throwaway_git_clone -q "$st/o2" "$st/c2"
  c1_h=$(git -C "$st/o2" rev-parse HEAD)
  ln -s "$(command -v python3)" "$st/venv-ci/bin/python3"
  : > "$st/queue.json"
  pid_alive_nz() { kill -0 "$1" 2>/dev/null && [ "$(ps -o stat= -p "$1" 2>/dev/null | cut -c1)" != Z ]; }
  bad=""
  # 15c-1: end_time 2 s ahead ends launcher, child and grandchild, removes pidfile + lease registration.
  : > "$st/tpids"; rm -f "$st/state/train.pid" "$st/state/train.log" "$st/leases"/*.json
  end2=$(($(date -u +%s) + 2))
  HPO_STATE_DIR="$st" HPO_LOOP_POLL_S=0.2 bash "$st/c2/tools/audit/seat/train.sh" --queue "$st/queue.json" --repo x/r --state-dir "$st/state" --checkout "$st/c2" \
    --owner-session orch-s13 --end-time "$end2" --sign-of-effect merge-completed >/dev/null 2>&1 &
  lp=$!; k=0
  while [ "$(wc -l < "$st/tpids" 2>/dev/null || echo 0)" -lt 2 ] && [ $k -lt 100 ]; do sleep 0.05; k=$((k + 1)); done
  [ -f "$st/leases/train-$lp.json" ] && reg=yes || reg=no
  k=0
  while kill -0 "$lp" 2>/dev/null && [ $k -lt 120 ]; do sleep 0.05; k=$((k + 1)); done
  { wait "$lp"; } 2>/dev/null
  alive2=0; for p in $(cat "$st/tpids"); do pid_alive_nz "$p" && alive2=$((alive2 + 1)); kill -KILL "$p" 2>/dev/null; done
  if [ "$reg" != yes ] || [ "$alive2" != 0 ] || [ -f "$st/state/train.pid" ] || [ -f "$st/leases/train-$lp.json" ] \
     || ! grep -qF "LEASE END" "$st/state/train.log" 2>/dev/null; then
    bad="b2-expiry: reg=$reg alive=$alive2 pid=$([ -f "$st/state/train.pid" ] && echo y || echo n) lease=$([ -f "$st/leases/train-$lp.json" ] && echo y || echo n)"
  fi
  # 15c-2: origin moves ahead (no local fetch) while running -> train ends its tree and removes pidfile + lease registration.
  : > "$st/tpids"; rm -f "$st/state/train.pid" "$st/state/train.log" "$st/leases"/*.json
  end60=$(($(date -u +%s) + 60))
  HPO_STATE_DIR="$st" HPO_LOOP_POLL_S=0.2 bash "$st/c2/tools/audit/seat/train.sh" --queue "$st/queue.json" --repo x/r --state-dir "$st/state" --checkout "$st/c2" \
    --owner-session orch-s13 --end-time "$end60" --sign-of-effect merge-completed --pinned-head "$c1_h" --head-ref refs/remotes/origin/main >/dev/null 2>&1 &
  lp=$!; k=0
  while [ "$(wc -l < "$st/tpids" 2>/dev/null || echo 0)" -lt 2 ] && [ $k -lt 100 ]; do sleep 0.05; k=$((k + 1)); done
  [ -f "$st/leases/train-$lp.json" ] && reg=yes || reg=no
  echo mv > "$st/o2/mv" && git -C "$st/o2" add mv && git -C "$st/o2" commit -qm moved2
  k=0
  while kill -0 "$lp" 2>/dev/null && [ $k -lt 140 ]; do sleep 0.05; k=$((k + 1)); done
  { wait "$lp"; } 2>/dev/null
  alive2=0; for p in $(cat "$st/tpids"); do pid_alive_nz "$p" && alive2=$((alive2 + 1)); kill -KILL "$p" 2>/dev/null; done
  if [ "$reg" != yes ] || [ "$alive2" != 0 ] || [ -f "$st/state/train.pid" ] || [ -f "$st/leases/train-$lp.json" ] \
     || ! grep -qF "head moved" "$st/state/train.log" 2>/dev/null; then
    bad="$bad|b2-origin: reg=$reg alive=$alive2 pid=$([ -f "$st/state/train.pid" ] && echo y || echo n) lease=$([ -f "$st/leases/train-$lp.json" ] && echo y || echo n)"
  fi
  # 15c-4: the running train reads its --lease FILE itself: an end time its owner moves to the past ends it.
  : > "$st/tpids"; rm -f "$st/state/train.pid" "$st/state/train.log" "$st/leases"/*.json
  printf '{"owner_session":"s","end_time":%s,"sign_of_effect":"e"}\n' "$end60" > "$st/own.json"
  HPO_STATE_DIR="$st" HPO_LOOP_POLL_S=0.2 bash "$st/c2/tools/audit/seat/train.sh" --queue "$st/queue.json" --repo x/r --state-dir "$st/state" --checkout "$st/c2" \
    --lease "$st/own.json" >/dev/null 2>&1 &
  lp=$!; k=0
  while [ "$(wc -l < "$st/tpids" 2>/dev/null || echo 0)" -lt 2 ] && [ $k -lt 100 ]; do sleep 0.05; k=$((k + 1)); done
  printf '{"owner_session":"s","end_time":%s,"sign_of_effect":"e"}\n' "$st_past" > "$st/own.new" && mv "$st/own.new" "$st/own.json"
  k=0
  while kill -0 "$lp" 2>/dev/null && [ $k -lt 140 ]; do sleep 0.05; k=$((k + 1)); done
  kill -KILL "$lp" 2>/dev/null; { wait "$lp"; } 2>/dev/null
  n2=0 alive2=0; for p in $(cat "$st/tpids"); do n2=$((n2 + 1)); pid_alive_nz "$p" && alive2=$((alive2 + 1)); kill -KILL "$p" 2>/dev/null; done
  if [ "$n2 $alive2" != "2 0" ] || ! grep -qF "LEASE END" "$st/state/train.log" 2>/dev/null; then
    bad="$bad|b2-file: ran=$n2 alive=$alive2"
  fi
  # 15c-3: pre-launch check sees moved origin without local fetch and refuses rc 2.
  out=$(HPO_STATE_DIR="$st" bash "$st/c2/tools/audit/seat/train.sh" --queue "$st/queue.json" --repo x/r --state-dir "$st/state" --checkout "$st/c2" \
    --owner-session orch-s13 --end-time "$end60" --sign-of-effect merge-completed --pinned-head "$c1_h" --head-ref refs/remotes/origin/main 2>&1); rc=$?
  case "$rc:$out" in
    2:*"head moved"*) : ;;
    *) bad="$bad|prelaunch-origin: rc=$rc out=$out" ;;
  esac
  rm -rf "$st"
  [ -z "$bad" ] || die "self-test: B2 live lease termination failed: $bad"
  # 16. self-test bound fails closed: missing pr_args.sh or invalid PR_SELFTEST_SECONDS (0, abc)
  #     refuses rc 2 and never runs the self-test body unbounded.
  st=$(mktemp -d)
  mkdir -p "$st/no-bound/tools/audit/seat/hooks" "$st/bad-lim/tools/audit/seat/hooks"
  for d in no-bound bad-lim; do
    cp "$0" "$st/$d/tools/audit/seat/train.sh"
    cp "$(dirname -- "$0")/merge_train.py" "$(dirname -- "$0")/toolchain.py" "$st/$d/tools/audit/seat/"
    cp "$(dirname -- "$0")/hooks/liveness.py" "$st/$d/tools/audit/seat/hooks/liveness.py"
    awk -v m="$st/$d/ran" '{print} /^  # 0\. every arm runs/ {print "  : > \"" m "\"; exit 99"}' \
      "$st/$d/tools/audit/seat/train.sh" > "$st/$d/tools/audit/seat/train.sh.new"
    mv "$st/$d/tools/audit/seat/train.sh.new" "$st/$d/tools/audit/seat/train.sh"
  done
  cp "$(dirname -- "$0")/pr_args.sh" "$st/bad-lim/tools/audit/seat/pr_args.sh"
  bad=""
  env -u PR_BOUND bash "$st/no-bound/tools/audit/seat/train.sh" --self-test >/dev/null 2>&1; rc=$?
  [ "$rc" = 2 ] && [ ! -e "$st/no-bound/ran" ] || bad="no-pr-args: rc=$rc ran=$([ -e "$st/no-bound/ran" ] && echo y || echo n)"
  for lim in 0 abc; do
    env -u PR_BOUND PR_SELFTEST_SECONDS="$lim" bash "$st/bad-lim/tools/audit/seat/train.sh" --self-test >/dev/null 2>&1; rc=$?
    [ "$rc" = 2 ] && [ ! -e "$st/bad-lim/ran" ] || bad="$bad|lim=$lim: rc=$rc ran=$([ -e "$st/bad-lim/ran" ] && echo y || echo n)"
  done
  rm -rf "$st"
  [ -z "$bad" ] || die "self-test: pr_bounded fail-closed check failed: $bad"
  echo "train.sh self-test: effective set of a bare launch: $want"
  echo "train.sh self-test: ok (5 refusals shown, root and options reach the child, a bare launch runs the six-flag recommended set, --no-<flag> and the mandate file switch it, the child's exit is the train's, a stop reaps the tree, merge_train.py first, add takes no pidfile, a checkout behind the promoted toolchain/stable under the seat paths refuses, missing/partial/expired/mixed/unguarded/unregistered leases and moved origin heads refuse before pidfile/launch, valid quiet lease registers and cleans up, live train ends on expiry, on moved origin head and on its lease file's new end time, self-test bound fails closed)"
  exit 0
fi

if [ -n "$add_pr" ]; then
  [ -n "$repo" ] || usage
  [ -n "$state" ] || usage
  _HPO_STATE=${HPO_STATE_DIR:-$HOME/.local/state/hpo}
  [ -f "$_HPO_STATE/venv-ci/bin/python3" ] \
    || die "no seat venv at $_HPO_STATE/venv-ci/bin/python3; build it first: bash tools/audit/seat/seat_venv.sh venv-ci"
  PATH=$_HPO_STATE/venv-ci/bin:$PATH; export PATH
  [ -n "$checkout" ] || checkout=$(git -C "$(dirname "$0")" rev-parse --show-toplevel) || die "no repository around $0; pass --checkout"
  cd "$checkout" || die "checkout directory not found: $checkout"
  checkout_fresh "$checkout"  # add starts a train when none is live
  mkdir -p "$state" || die "cannot create state dir $state"
  echo "mandate: $mandate_note"
  # No pidfile: `add` is no train. Its own lines go to the caller and to the train's log.
  python3 -u tools/audit/seat/merge_train.py add "$add_pr" "$add_verdict" --repo "$repo" --state-dir "$state" \
    ${mandate:+--mandate "$mandate"} ${add_comment:+--verdict-comment "$add_comment"} ${add_prio:+"$add_prio"} ${add_front:+"$add_front"} ${add_only:+"$add_only"} \
    -- ${add_flags[@]+"${add_flags[@]}"} 2>&1 | tee -a "$state/train.log"
  exit "${PIPESTATUS[0]}"
fi

[ -n "$queue" ] || usage
[ -n "$repo" ] || usage
[ -n "$state" ] || usage
[ -f "$queue" ] || die "queue file not found: $queue"

# The pinned seat interpreter first: the checks merge_train drives through
# prepr and no-copies need the repo's 3.14, not an ambient 3.11. There is no
# ambient fallback: this launcher exists to keep the train off the ambient
# interpreter, so an absent venv refuses rather than silently running.
_HPO_STATE=${HPO_STATE_DIR:-$HOME/.local/state/hpo}
if [ -f "$_HPO_STATE/venv-ci/bin/python3" ]; then
  PATH=$_HPO_STATE/venv-ci/bin:$PATH
  export PATH
else
  die "no seat venv at $_HPO_STATE/venv-ci/bin/python3; build it first: bash tools/audit/seat/seat_venv.sh venv-ci"
fi
unset _HPO_STATE

if [ -z "$checkout" ]; then
  # This script is tools/audit/seat/train.sh: the root is three levels up
  # (two named tools/, and every launch without --checkout died there).
  checkout=$(git -C "$(dirname "$0")" rev-parse --show-toplevel) || die "no repository around $0; pass --checkout"
fi
[ -d "$checkout" ] || die "checkout directory not found: $checkout"

mkdir -p "$state" || die "cannot create state dir $state"
pidfile=$state/train.pid
if [ -f "$pidfile" ]; then
  held=$(cat "$pidfile" 2>/dev/null || true)
  [ -n "$held" ] && kill -0 "$held" 2>/dev/null &&
    die "a live train holds $pidfile (pid $held); one train per state dir"
  echo "train.sh: stale pidfile ($held), taking over" >&2
fi
lease_reg="${HPO_STATE_DIR:-$HOME/.local/state/hpo}/leases/train-$$.json"
guard_py="$(dirname -- "$0")/hooks/liveness.py"
# A stopped train ends its whole tree, and frees the state dir only after
# that (R10-PUSHER-REAP). pr_args.sh's EXIT trap runs when TERM, INT or HUP end this
# shell, TERMs merge_train.py first as the lead. Its own stop TERMs the tool it
# runs and releases the train's hold. The trap then reaps whatever is left, and only
# then removes the pidfile and lease registration. A bare `rm` trap removed it at once, while the
# child, which no signal reached, went on pushing.
. "$(dirname -- "$0")/pr_args.sh"
PR_AFTER_REAP='rm -f "$pidfile" "$lease_reg"'
pr_exit_trap
lease_take "$guard_py" "$lease_reg" "$checkout"
echo $$ > "$pidfile"

checkout_fresh "$checkout"

log=$state/train.log
echo "train.sh: queue=$queue repo=$repo state=$state pid=$$ start=$(date -u +%FT%TZ)" >> "$log"
echo "train.sh: $lease_note" | tee -a "$log"
echo "train.sh: set: $effective" | tee -a "$log"
echo "mandate: $mandate_note" | tee -a "$log"
(
  cd "$checkout" || exit 2
  # shellcheck disable=SC2086 # minruns is a plain integer
  exec python3 -u tools/audit/seat/merge_train.py batch "$queue" \
    --repo "$repo" \
    --state-dir "$state" \
    --min-runs "$minruns" \
    ${ignores[@]+"${ignores[@]}"} \
    ${set_flags[@]+"${set_flags[@]}"} \
    ${mandate:+--mandate "$mandate"} \
    ${opts[@]+"${opts[@]}"}
) >> "$log" 2>&1 &
# Asynchronous, then `wait`: a stop signal interrupts the wait, where it would
# wait behind a foreground child. The exec makes this pid merge_train.py itself.
PR_REAP_LEAD=$!
# The watcher is this shell's own child, by which it knows whose number $$ is; its SIGTERM runs the exit trap, which reaps the tree.
python3 -I "$guard_py" --watch-lease "$lease_reg" --pid $$ </dev/null >> "$log" 2>&1 &
rc=0; wait "$PR_REAP_LEAD" || rc=$?
echo "TRAIN_RC=$rc end=$(date -u +%FT%TZ)" >> "$log"
echo "$rc" > "$state/rc"
exit "$rc"
