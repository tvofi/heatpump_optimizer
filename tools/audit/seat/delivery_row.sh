#!/bin/bash
# delivery_row.sh -- a pull request's own delivery row, written and committed
# by one function for every instrument that lands one (delivery-status-tracking.md).
#
#   . tools/audit/seat/delivery_row.sh     (open_pr.sh, update_pr.sh, bus.sh)
#   tools/audit/seat/delivery_row.sh --self-test
#
# THE ROW'S HOME (#1990's RCA, round 3). Rows are written to
# dev/programme/delivery/ only, never to the retired delivery directory, and
# the directory is made when a branch predates the lift. `bus.sh dispatch`
# refuses a head without its row, so the writer and that check key on this
# one ROW_DIR.
#
# WHY ensure_row EXISTS (2026-10-18, #2390 and #2391). open_pr.sh commits the
# row only after its first push opened the pull request, then pushes again; when
# that second push's prepr refused, the pull request existed with no row, and
# update_pr.sh, which never wrote one, left it so -- every later dispatch was
# refused. update_pr.sh now calls ensure_row, which adds the row when the head
# lacks it and adds nothing when the head carries it, with open_pr.sh's own
# commit identity and message, because both call commit_row.
# Sourcing defines functions, ROW_DIR and ROW_SEAT_DIR only; it runs nothing.
ROW_DIR=dev/programme/delivery
write_row() { # <worktree> <N> <line>; prints the repo-relative path written
  mkdir -p "$1/$ROW_DIR" && printf '%s\n' "$3" > "$1/$ROW_DIR/$2.md" && echo "$ROW_DIR/$2.md"
}
row_line() { # <N> <repo> <title> [group] -> the row's one line
  if [ -n "${4:-}" ]; then printf -- '- [#%s](https://github.com/%s/pull/%s) — **open**, %s (%s)' "$1" "$2" "$1" "$3" "$4"
  else printf -- '- [#%s](https://github.com/%s/pull/%s) — **open**, %s' "$1" "$2" "$1" "$3"; fi
}
ROW_SEAT_DIR=$(cd "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
commit_row() { # <worktree> <N> <line>: write, add and commit the row as tvofi and this session's hash (seat_name.sh); prints the path
  local p
  . "$ROW_SEAT_DIR/seat_name.sh" && seat_name tvofi
  p=$(write_row "$1" "$2" "$3") || return 1
  git -C "$1" add "$p" || return 1
  # The committer through the environment and the author through --author: an
  # exported GIT_COMMITTER_NAME beats `-c user.name`, and GIT_AUTHOR_NAME beats
  # it too, so a seat's identity variables cannot re-sign the row.
  GIT_COMMITTER_NAME=$SEAT_WHO GIT_COMMITTER_EMAIL=70032254+tvofi@users.noreply.github.com git -C "$1" commit -q \
    --author="$SEAT_WHO <70032254+tvofi@users.noreply.github.com>" -m "record: the delivery row for #$2" || return 1
  echo "$p"
}
has_row() { # <worktree> <N>: rc 0 when HEAD carries the row
  git -C "$1" cat-file -e "HEAD:$ROW_DIR/$2.md" 2>/dev/null
}
ensure_row() { # <worktree> <N> <line>: commit_row when HEAD lacks the row; prints the path only when it added one
  has_row "$1" "$2" && return 0
  commit_row "$1" "$2" "$3"
}

delivery_row_self_test() ( # a subshell: the throwaway git environment stays in it
  local t f=0 n=0 p h0 h1 who
  t=$(mktemp -d) || { echo "delivery_row self-test: no temporary directory"; return 1; }
  ck() { n=$((n + 1)); if [ "$2" = 0 ]; then echo "  ok   $1"; else f=$((f + 1)); echo "  FAIL $1"; fi; }
  p=$(write_row "$t/w" 7 "- [#7] row"); [ "$p" = "$ROW_DIR/7.md" ] && [ -f "$t/w/$p" ] && [ ! -e "$t/w/docs" ]
  ck "a row lands under dev/programme/delivery/<N>.md, and nothing is written under docs/" $?
  # Hermetic through the shared helper, whose identity variables (`IDENTITY` in tests/throwaway_git.py) are
  # exactly the ones the row's commit must not inherit.
  . "$(cd "$(dirname -- "${BASH_SOURCE[0]}")/../../.." && pwd)/tests/throwaway_git.sh" && throwaway_git_env
  { throwaway_git_init "$t/r" -q && printf 'x\n' > "$t/r/x" && git -C "$t/r" add x \
    && git -C "$t/r" commit -q -m base; } || { echo "  FAIL fixture"; rm -rf "$t"; return 1; }
  # Something else to stage: a stray untracked file and an unstaged edit. A
  # writer that staged more than its row (`git add -A`) would commit them, so
  # "only that row" is decided by the fixture, not by an empty work tree.
  printf 'stray\n' > "$t/r/stray" && printf 'edited\n' > "$t/r/x"
  h0=$(git -C "$t/r" rev-parse HEAD)
  unset CLAUDE_CODE_REMOTE_SESSION_ID HPO_SEAT_ID; export CLAUDE_CODE_SESSION_ID=cse_0123  # a known session, whatever runs this
  who="tvofi $(python3 -I -c 'import hashlib; print(hashlib.sha256(b"0123").hexdigest()[:12])')"
  p=$(ensure_row "$t/r" 9 "$(row_line 9 o/r "a title")")
  h1=$(git -C "$t/r" rev-parse HEAD)
  [ "$p" = "$ROW_DIR/9.md" ] && [ "$(git -C "$t/r" rev-parse HEAD~1)" = "$h0" ] \
    && [ "$(git -C "$t/r" diff --name-only "$h0" "$h1")" = "$ROW_DIR/9.md" ] \
    && [ "$(git -C "$t/r" log -1 --format='%an <%ae>|%cn|%s')" = "$who <70032254+tvofi@users.noreply.github.com>|$who|record: the delivery row for #9" ] \
    && [ "$(git -C "$t/r" show "$h1:$ROW_DIR/9.md")" = "- [#9](https://github.com/o/r/pull/9) — **open**, a title" ] \
    && [ "$(git -C "$t/r" status --porcelain | LC_ALL=C sort | tr '\n' ' ')" = " M x ?? stray " ]
  ck "a head without its row gains exactly one commit, adding only that row, as tvofi and this session's hash; the stray file and the edit stay out" $?
  p=$(ensure_row "$t/r" 9 "$(row_line 9 o/r "another")")
  [ -z "$p" ] && [ "$(git -C "$t/r" rev-parse HEAD)" = "$h1" ] \
    && git -C "$t/r" diff --quiet -- "$ROW_DIR" \
    && [ "$(git -C "$t/r" status --porcelain | LC_ALL=C sort | tr '\n' ' ')" = " M x ?? stray " ]
  ck "null control: a head that carries its row gains no commit, and its row file is not rewritten" $?
  ( unset CLAUDE_CODE_SESSION_ID; commit_row "$t/r" 10 row >/dev/null ) && [ "$(git -C "$t/r" log -1 --format='%an|%cn')" = "tvofi|tvofi" ]
  ck "null control: without a session id the row is committed as tvofi" $?
  for who in absent fails slow; do
    # Under errexit, as open_pr.sh and update_pr.sh run it.
    HPO_SEATS_PY=$(. "$ROW_SEAT_DIR/seat_name.sh"; seat_name_fake $who "$t") bash -ec '. "$1"; commit_row "$2" "$3" row' _ "$ROW_SEAT_DIR/delivery_row.sh" "$t/r" "11$who" >/dev/null 2> "$t/err" && has_row "$t/r" "11$who" \
      && [ "$(git -C "$t/r" log -1 --format='%an|%cn')" = "tvofi|tvofi" ] && [ "$(grep -c '^seat name: .* plain name tvofi' "$t/err")" = 1 ]
    ck "with a seats.py that is $who the row is committed as tvofi, and one line says so" $?
  done
  [ "$(row_line 3 o/r T)" = "- [#3](https://github.com/o/r/pull/3) — **open**, T" ]
  ck "no group writes no empty parentheses" $?
  [ "$(row_line 3 o/r T G)" = "- [#3](https://github.com/o/r/pull/3) — **open**, T (G)" ]
  ck "a group, when given, closes the row in parentheses (open_pr.sh's shape)" $?
  # The row commit's whole message, read by ref_privacy's own reader (not a copy of its pattern).
  [ -z "$(git -C "$t/r" log -1 --format=%B | python3 -I -c 'import sys; sys.path.insert(0, sys.argv[1]); import ref_privacy; print(" ".join(ref_privacy.attribution(sys.stdin.read())))' "$(dirname -- "${BASH_SOURCE[0]}")")" ]
  ck "the row commit's message carries no attribution trailer (ref_privacy's reader finds none)" $?
  rm -rf "$t"
  echo "delivery_row self-test: $n checks, $f failed"
  [ "$f" = 0 ]
)

if [ "${BASH_SOURCE[0]}" = "$0" ]; then
  case ${1:-} in
    --self-test) [ -n "${PR_BOUND:-}" ] || { . "$(dirname -- "$0")/pr_args.sh"; pr_bounded delivery_row bash "$0" --self-test; }; delivery_row_self_test; exit ;;
    *) sed -n '2,6p' "$0" >&2; exit 2 ;;
  esac
fi
