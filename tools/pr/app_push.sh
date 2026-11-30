#!/bin/bash
{ set +x; } 2>/dev/null # before anything: a caller's `bash -x` would trace the token
# Push one branch and open or re-body its pull request as the App `hpo-author`
# -- the author identity decision 0011 built this tool for, with the body's
# contract check FIRST so nothing reaches the remote until the body passes.
#
#   tools/pr/app_push.sh [--dry-run] [--recarry|--row-only|--reuse] <owner/repo> <worktree> <branch> <body.md> [issue-numbers...]
#   tools/pr/app_push.sh --branch-only <owner/repo> <worktree> batch/<name>|handoff/selftest-absorb
#   tools/pr/app_push.sh --self-test
#
# WHY THIS EXISTS. The seat account that authored pull requests is spam-flagged:
# its #1256 returned 201 then 404 within about a minute and left branch
# `fix/d11-gov` wedged, and about eleven of its merged pull requests now 404
# retroactively (dev/governance/decisions/0011). Authorship moves to the `hpo-author`
# App and MINTING IS ORCHESTRATOR-CENTRAL: seats never hold the App's key,
# hand their branch off locally, and the orchestrator runs this script. The
# trailing issue numbers go to `prepr.sh`, whose step 7 ignores them and
# derives the intended list from the rosters as pr-contract does (#2838).
#
# IT REFUSES, AND TOUCHES NOTHING REMOTE, UNLESS ALL OF THESE HOLD:
#   - the App id file holds digits only and the private key file exists
#     (fail closed, before any call);
#   - `tools/pr/prepr.sh <body.md> <issues...>` passes, run from the
#     worktree, BEFORE anything is minted (#678's ordering: nothing reaches
#     the remote until the body passes);
#   - the worktree's HEAD is exactly the branch's committed tip and the
#     worktree is clean -- only a committed tip is pushed;
#   - the open-pull-request query over the branch answers: `none` or a
#     number. Anything else -- no `gh`, a failed call, an unparseable
#     listing -- refuses before minting (push.sh's "no answer, no push").
#
# WHAT IT DOES AFTER THOSE PASS: mints a JWT and an installation token into
# mode-600 header files inside a mode-700 mktemp directory; pushes the branch
# over https as the App; POSTs /pulls as the App when no pull request is open
# for the branch (title = the tip commit's subject, base = main), else PATCHes
# the body of the open one; then reads the pull request back -- open, its head
# sha the pushed sha, its body byte-identical to <body.md> modulo one trailing
# newline (GitHub appends one; measured 2026-09-18) -- over a BOUNDED poll, so a
# push GitHub has not yet indexed is told from a refused one (three outcomes:
# confirmed / pushed-and-not-visible / refused; see confirm_readback). Not
# atomic against GitHub: a push whose POST then fails leaves the branch pushed,
# and the refusal message says so.
#
# THE SECRETS. The key files are `$HPO_IDENTITY_DIR/hpo-author.appid.txt` and
# `hpo-author.pem` (default directory `~/.zcode`). The JWT and the
# installation token are written only as curl header files inside the private
# mode-700 directory, never onto a command line and never printed. An EXIT
# trap revokes the installation token (DELETE /installation/token) and removes
# that directory on every path, the refusals and a failed POST included.
# Every exit, TERM/INT/HUP included, ends the whole descendant tree too
# (pr_args.sh's pr_exit_trap): prepr runs asynchronously so an INT does not wait
# behind it, and an orphaned prepr must not keep burning CPU after the pusher is
# stopped. The
# one read that is not an App call -- the open-pull-request query -- goes
# through `gh` as whatever GH_TOKEN the caller set, exactly as `app_approve.sh`
# reads; only the App calls carry the JWT or the token.
#
# HOW THE APP AUTHENTICATES THE PUSH, and why a credential helper. An
# installation token can ride a push three ways and two of them leak it:
#   * `git -c http.<url>.extraheader="Authorization: Bearer <token>"` puts
#     the token on git's command line, readable from any process listing;
#   * the same key through GIT_CONFIG_KEY_n/VALUE_n keeps it off argv but
#     plants it in git's environment, which every child of the push
#     inherits;
#   * a credential helper is executed by git with the fixed argv `get` (plus
#     `store`/`erase`, ignored here) and answers over its stdout pipe, so the
#     token travels file -> pipe -> git and never sits on any command line.
#     Measured with GIT_TRACE=1 and `git credential fill` on this host's git:
#     the helper answered and the only run_command line was `<helper> get`.
# `credential.helper=` (the empty reset) clears the host's own helpers first
# -- osxkeychain answered before the App's helper without it, from the
# keychain, in the same measurement -- so the App's token is the only
# credential this push can use, and no other credential leaks into it. An
# askpass would also keep the token off argv, but git consults credential
# helpers BEFORE askpass, so any configured helper shadows one; the reset
# plus exactly one helper is the deterministic form. The helper is generated
# inside the private directory, reads only the token header file, and ignores
# `store`/`erase`, so the token is persisted nowhere.
#
# --dry-run runs every refusal above, then stops before signing anything.
#
# --branch-only pushes a `batch/` branch and opens nothing: merge_train.py's
# proof commit, a merge of pull requests already past prepr, so there is no
# body to check and no pull request to open. Any other branch name refuses,
# so the flag cannot carry a fix branch past prepr -- but one: the standing
# ref `handoff/selftest-absorb` the selftest-absorb beat row
# (tools/audit/seat/selftest_absorb.py) re-cuts at main's tip each beat. It is
# a handoff ref, so no pull request opens from it here (the opener's
# open_pr.sh runs prepr on it), and it alone is FORCE-pushed: each beat's
# commit has main's newer tip for its parent, never the last beat's commit.
#
# --recarry is remerge_main.sh's push of origin/main merged into an open pull
# request (merge_train.py's recarry; decision on #201, comment 6070202495).
# It prefixes `## Head` with the note naming the new head, which pr-contract
# requires (REMERGE_WHY adds the occasion in one clause), and SKIPS prepr only
# when every one of these holds, each read here and failing closed:
#   (a) HEAD has exactly two parents; parent 1 is the pull request's live head
#       from the open-pull-request listing; parent 2 is on origin/main's
#       first-parent chain, fetched here (an ancestor alone can be a merged
#       branch's intermediate commit, a tree main never had);
#   (b) HEAD's tree is what `git merge-tree --write-tree <p1> <p2>` writes,
#       with that merge clean -- a resolution, or any commit on top, fails it;
#   (c) the body file, before the note, is the live body modulo trailing
#       newlines -- so the only body change is the note this script writes.
# Anything else runs prepr exactly as without the flag, so the flag carries no
# fix-branch change and no body edit past prepr. One `app_push: RECARRY:`
# line names the path taken and why. The verdict judges one HEAD sha, which
# the push must still be. The branch's own diff and body passed
# prepr and review, main's commits passed on main, and CI's pr-contract and
# suite run at the new head before the train merges.
#
# --row-only is update_pr.sh's push of a pull request's own delivery row onto
# its live head (R10-ROW-ONLY-UPDATE: on a loaded box the full prepr held a
# one-line row 30+ minutes, and `bus.sh dispatch` refuses a head without it).
# It REPLACES prepr with two of pr-contract's body checks (`row_only_checks`:
# step 7's contract, red history included, and the carry check) only when
# every one of these holds, each read here and failing closed:
#   (a) HEAD has exactly one parent, the pull request's live head from the
#       open-pull-request listing;
#   (b) `git diff --name-status <live> HEAD` is exactly one added or modified
#       file, delivery_row.sh's `$ROW_DIR/<N>.md` for the listing's number <N>
#       (commit_row writes an add and an edit alike, P123);
#   (c) that file is one line, an open row anchored on <N>, as
#       tests/delivery_status.py's `anchored` reads a row;
#   (d) the body file is the live body under one new `## Head` note, the
#       caller's: `head_note.py`'s `prefix(live, note)` -- no other edit.
# Anything else runs prepr exactly as without the flag. It writes no note of
# its own; one `app_push: ROW-ONLY:` line names the path taken and why, and
# the push must still be the HEAD the verdict judged.
#
# --reuse is open_pr.sh's first push and update_pr.sh's code push (P386, owner
# directive 2026-11-04: a fixer's prepr is not repeated at open or update). It
# runs prepr under PREPR_SKIP_CODE=<C> -- no heavy slot, the steps keyed to the
# code alone dropped, the steps keyed to main, the body or the merge kept, with
# tests/structure.py and ci predict on HEAD merged with main -- and then
# `row_only_checks`, only when every one of these holds, each read here and
# failing closed:
#   (a) the branch is fix/<topic>, and the tip of origin's handoff-body/<topic>
#       carries exactly one `Prepr: <C> <T>` trailer, body_push.sh's copy of
#       prepr.sh's receipt of a passing full run;
#   (b) C's tree is T, so the run it records was over this code;
#   (c) C is in HEAD, and C merges cleanly with the live head (when a pull
#       request is open) and then with the origin/main commit HEAD holds, which
#       is on the freshly fetched main's first-parent chain -- no resolution;
#   (d) HEAD's tree is that clean merge's, or it plus this pull request's own
#       delivery row and nothing else;
#   (e) no commit outside C, the live head and main but that one row commit.
# Not keyed to main standing still under a closure, which fired on 0 of 4 code
# opens (s6-batch95.md#P346): main's commits passed on main, CI gates the merged
# head. Anything else runs the full prepr exactly as without the flag. One
# `app_push: REUSE:` line names the path taken and why, and the push must still
# be the HEAD the verdict judged.
set -uo pipefail

# pr_args.sh's reap: a stopped pusher ends the whole tree it started, and prepr
# below runs asynchronously so an INT does not wait behind it. The one EXIT trap
# also runs app_mint.sh's mint_cleanup, which is a no-op until $PRIV exists.
PR_ARGS=$(cd "$(dirname -- "$0")/../audit/seat" 2>/dev/null && pwd)/pr_args.sh
[ -f "$PR_ARGS" ] || { printf 'app_push: REFUSE: no pr_args.sh beside this script at %s\n' "$PR_ARGS" >&2; exit 1; }
. "$PR_ARGS"

API=https://api.github.com
ACCEPT='Accept: application/vnd.github+json'
die() { printf 'app_push: REFUSE: %s\n' "$*" >&2; exit 1; }

MINT_NAME=app_push
MINT_TRAP=caller  # the EXIT trap is pr_exit_trap's, below: the mint must not replace it
. "$(dirname -- "$0")/app_mint.sh" # the token mint, shared with seat/body_patch.sh
pr_exit_trap mint_cleanup  # revokes the token (a no-op before the mint), then reaps the tree

# push.sh's classification, over a JSON listing: `[]` POSITIVELY means no
# pull request is open, an array naming a number names one, and anything
# else -- prose, an empty string, a broken filter -- is `unknown`, which
# refuses. Reading "nothing" out of an unasked question is the defect the
# three-outcome shape exists to prevent.
pr_from_listing() { # listing text -> number, 'none' or 'unknown'
  printf '%s' "${1:-}" | python3 -c '
import sys, json
try:
    d = json.loads(sys.stdin.read() or "null")
except ValueError:
    d = None
if isinstance(d, list) and not d:
    print("none")
elif isinstance(d, list) and d and isinstance(d[0], dict) and isinstance(d[0].get("number"), int):
    print(d[0]["number"])
else:
    print("unknown")'
}

# The --recarry verdict: (a), (b) and (c) of the header, in that order, the
# first failure named. It reads HEAD ONCE and judges that sha, never HEAD
# again, and leaves RV_HEAD (the sha judged), RV_P2 (its parent 2, when it has
# two) and RV_WHY set for the caller, which pins RV_HEAD at push time. It also
# prints RV_WHY, so a self-test can drive it from a command substitution.
recarry_verdict() { # worktree listing body -> RV_*; rc 0 = skip prepr
  local wt=$1 listing=$2 body=$3 live p1 p2 tree ps
  RV_P2="" RV_HEAD=$(git -C "$wt" rev-parse HEAD 2>/dev/null) || RV_HEAD=""
  _rv_no() { RV_WHY=$*; echo "$*"; }
  [[ $RV_HEAD =~ ^[0-9a-f]{40}$ ]] || { _rv_no "HEAD does not read back"; return 1; }
  live=$(printf '%s' "$listing" | python3 -c 'import sys, json; print(json.load(sys.stdin)[0]["head"]["sha"])' 2>/dev/null) \
    && [[ $live =~ ^[0-9a-f]{40}$ ]] || { _rv_no "no open pull request whose live head reads back"; return 1; }
  ps=($(git -C "$wt" rev-parse "$RV_HEAD^@" 2>/dev/null)) # shas: word splitting is the parse
  [ "${#ps[@]}" -eq 2 ] || { _rv_no "HEAD has ${#ps[@]} parent(s), not a 2-parent merge"; return 1; }
  p1=${ps[0]} p2=${ps[1]}
  [ "$p1" = "$live" ] || { _rv_no "parent 1 ${p1:0:8} is not the live pull-request head ${live:0:8}"; return 1; }
  git -C "$wt" fetch -q origin main 2>/dev/null || { _rv_no "origin/main could not be fetched"; return 1; }
  # ON MAIN'S FIRST-PARENT CHAIN, not merely an ancestor: main merges pull
  # requests with merge commits, so an ancestor can be a merged branch's
  # intermediate commit, a tree main never had (review of #2069). grep reads
  # to EOF: `grep -q` would quit at main's tip, and under pipefail rev-list's
  # SIGPIPE then refused every honest recarry (round 2).
  git -C "$wt" rev-list --first-parent refs/remotes/origin/main 2>/dev/null | grep -x "$p2" >/dev/null \
    || { _rv_no "parent 2 ${p2:0:8} is not on the freshly fetched origin/main's first-parent chain"; return 1; }
  tree=$(git -C "$wt" merge-tree --write-tree "$p1" "$p2" 2>/dev/null) \
    || { _rv_no "parent 1 and parent 2 do not merge cleanly; a resolution goes through prepr"; return 1; }
  [ "$tree" = "$(git -C "$wt" rev-parse "$RV_HEAD^{tree}" 2>/dev/null)" ] \
    || { _rv_no "HEAD's tree is not the clean merge of its parents: it carries more than the merge"; return 1; }
  printf '%s' "$listing" | python3 -c 'import sys, json
live = json.load(sys.stdin)[0].get("body") or ""
sys.exit(open(sys.argv[1]).read().rstrip("\n") != live.rstrip("\n"))' "$body" 2>/dev/null \
    || { _rv_no "the body file is not the live pull-request body"; return 1; }
  RV_P2=$p2
  _rv_no "HEAD ${RV_HEAD:0:8} is the clean merge of the live head ${p1:0:8} and origin/main's ${p2:0:8}, and the body is the live one"
}

# The --row-only verdict: (a), (b), (c) and (d) of the header, in that order,
# the first failure named; recarry_verdict's shape. It reads HEAD ONCE and
# judges that sha, leaves RV_HEAD, RV_TITLE (the live title, the one
# pr-contract reads) and RV_WHY set, and prints RV_WHY.
row_only_verdict() { # worktree listing body -> RV_*; rc 0 = the row-only checks replace prepr
  local wt=$1 listing=$2 body=$3 live="" num="" row d ps
  RV_TITLE="" RV_HEAD=$(git -C "$wt" rev-parse HEAD 2>/dev/null) || RV_HEAD=""
  _rv_no() { RV_WHY=$*; echo "$*"; }
  [[ $RV_HEAD =~ ^[0-9a-f]{40}$ ]] || { _rv_no "HEAD does not read back"; return 1; }
  read -r live num RV_TITLE < <(printf '%s' "$listing" | python3 -c 'import sys, json
d = json.load(sys.stdin)[0]; print(d["head"]["sha"], int(d["number"]), " ".join(str(d.get("title") or "").split()))' 2>/dev/null)
  [[ $live =~ ^[0-9a-f]{40}$ ]] || { _rv_no "no open pull request whose live head reads back"; return 1; }
  ps=($(git -C "$wt" rev-parse "$RV_HEAD^@" 2>/dev/null)) # shas: word splitting is the parse
  [ "${#ps[@]}" -eq 1 ] || { _rv_no "HEAD has ${#ps[@]} parent(s), not one commit on the live head"; return 1; }
  [ "${ps[0]}" = "$live" ] || { _rv_no "parent 1 ${ps[0]:0:8} is not the live pull-request head ${live:0:8}"; return 1; }
  . "$(dirname -- "$0")/../audit/seat/delivery_row.sh" || { _rv_no "delivery_row.sh did not load, so the row's path is unknown"; return 1; }
  row=$ROW_DIR/$num.md
  d=$(git -C "$wt" diff --no-renames --name-status "$live" "$RV_HEAD" 2>/dev/null) \
    || { _rv_no "the diff against the live head could not be read"; return 1; }
  [ "$d" = "$(printf 'A\t%s' "$row")" ] || [ "$d" = "$(printf 'M\t%s' "$row")" ] \
    || { _rv_no "the head adds or changes more than this pull request's own row $row (git diff --name-status: $(printf '%s' "$d" | tr '\t' ' ' | paste -sd';' - | sed 's/;/; /g'))"; return 1; }
  git -C "$wt" show "$RV_HEAD:$row" 2>/dev/null | python3 -I -c 'import sys
sys.path.insert(0, sys.argv[2] + "/tests")
from delivery_status import OPEN_STATUS, anchored
ls = sys.stdin.read().splitlines()
sys.exit(not (len(ls) == 1 and anchored(int(sys.argv[1]), ls[0]) and OPEN_STATUS in ls[0]))' "$num" "$wt" 2>/dev/null \
    || { _rv_no "$row is not one open row anchored on #$num (tests/delivery_status.py's anchored)"; return 1; }
  printf '%s' "$listing" | python3 -c 'import json, sys
sys.path.insert(0, sys.argv[2])
from head_note import head_offset, prefix
live = json.load(sys.stdin)[0].get("body") or ""
b = open(sys.argv[1]).read()
i = head_offset(b)
j = b.find("\n\n", i) if i >= 0 else -1
sys.exit(not (j > i and prefix(live, b[i:j]).rstrip("\n") == b.rstrip("\n")))' "$body" "$(dirname -- "$0")" 2>/dev/null \
    || { _rv_no "the body file is not the live pull-request body under one new \`## Head\` note"; return 1; }
  _rv_no "HEAD ${RV_HEAD:0:8} is the live head ${live:0:8} plus one commit adding or editing only $row, one open row for #$num, and the body is the live one under one new \`## Head\` note"
}

# The --reuse verdict: (a) to (e) of the header, in that order, the first
# failure named; recarry_verdict's shape. It reads HEAD ONCE and leaves RV_HEAD,
# RV_C (the receipted code sha), RV_TITLE (the live title, else empty) and RV_WHY
# set, and prints RV_WHY. The merges it computes are unreferenced commits.
reuse_verdict() { # worktree listing branch -> RV_*; rc 0 = the receipt replaces prepr's code steps
  local wt=$1 listing=$2 br=$3 topic tip tr c t live="" num="" mb x y mt d xs n row=""
  RV_C="" RV_TITLE="" RV_HEAD=$(git -C "$wt" rev-parse HEAD 2>/dev/null) || RV_HEAD=""
  _rv_no() { RV_WHY=$*; echo "$*"; }
  [[ $RV_HEAD =~ ^[0-9a-f]{40}$ ]] || { _rv_no "HEAD does not read back"; return 1; }
  topic=${br#fix/}
  [ "$topic" != "$br" ] && [ -n "$topic" ] || { _rv_no "$br is not fix/<topic>, so no handoff-body ref holds its receipt"; return 1; }
  # open_pr.sh names the branch fix/<topic>-pr when the seat holds fix/<topic>; the
  # trailer, not the name, decides, so a wrong ref only fails (b) to (e).
  tip=$(git -C "$wt" ls-remote origin "refs/heads/handoff-body/$topic" 2>/dev/null | awk 'NF { print $1; exit }')
  if [ -z "$tip" ] && [ "${topic%-pr}" != "$topic" ]; then
    topic=${topic%-pr}; tip=$(git -C "$wt" ls-remote origin "refs/heads/handoff-body/$topic" 2>/dev/null | awk 'NF { print $1; exit }')
  fi
  [[ $tip =~ ^[0-9a-f]{40}$ ]] || { _rv_no "origin holds no handoff-body/$topic, so no receipt"; return 1; }
  git -C "$wt" fetch -q origin "refs/heads/handoff-body/$topic" 2>/dev/null || { _rv_no "handoff-body/$topic could not be fetched"; return 1; }
  tr=$(git -C "$wt" log -1 --format='%(trailers:key=Prepr,valueonly)' "$tip" 2>/dev/null | sed '/^[[:space:]]*$/d')
  [ "$(printf '%s\n' "$tr" | grep -c .)" = 1 ] && read -r c t <<<"$tr" && [[ $c =~ ^[0-9a-f]{40}$ && $t =~ ^[0-9a-f]{40}$ ]] \
    || { _rv_no "handoff-body/$topic's tip ${tip:0:8} carries no one \`Prepr: <sha> <tree>\` trailer, so no receipt"; return 1; }
  [ "$(git -C "$wt" rev-parse "$c^{tree}" 2>/dev/null)" = "$t" ] \
    || { _rv_no "the receipt's tree ${t:0:8} is not code ${c:0:8}'s tree, so the run it records was not over this code"; return 1; }
  git -C "$wt" merge-base --is-ancestor "$c" "$RV_HEAD" 2>/dev/null \
    || { _rv_no "the receipted code ${c:0:8} is not in HEAD ${RV_HEAD:0:8}"; return 1; }
  read -r live num RV_TITLE < <(printf '%s' "$listing" | python3 -c 'import sys, json
l = json.load(sys.stdin)
if not l: print("none")
else: d = l[0]; print(d["head"]["sha"], int(d["number"]), " ".join(str(d.get("title") or "").split()))' 2>/dev/null)
  if [ "$live" = none ]; then live=""
  else
    [[ $live =~ ^[0-9a-f]{40}$ ]] || { _rv_no "the open-pull-request listing names no live head that reads back"; return 1; }
    . "$(dirname -- "$0")/../audit/seat/delivery_row.sh" || { _rv_no "delivery_row.sh did not load, so the row's path is unknown"; return 1; }
    row=$ROW_DIR/$num.md
  fi
  git -C "$wt" fetch -q origin main 2>/dev/null || { _rv_no "origin/main could not be fetched"; return 1; }
  mb=$(git -C "$wt" merge-base "$RV_HEAD" refs/remotes/origin/main 2>/dev/null) || { _rv_no "HEAD has no merge base with origin/main"; return 1; }
  git -C "$wt" rev-list --first-parent refs/remotes/origin/main 2>/dev/null | grep -x "$mb" >/dev/null \
    || { _rv_no "the main HEAD holds, ${mb:0:8}, is not on the freshly fetched origin/main's first-parent chain"; return 1; }
  x=$c
  for y in $live $mb; do
    mt=$(git -C "$wt" merge-tree --write-tree "$x" "$y" 2>/dev/null) \
      || { _rv_no "code ${c:0:8} does not merge cleanly with ${y:0:8}; a resolution goes through the full prepr"; return 1; }
    x=$(git -C "$wt" -c user.name=app_push -c user.email=app_push@invalid commit-tree "$mt" -p "$x" -p "$y" -m "app_push: reuse verdict merge" 2>/dev/null) \
      || { _rv_no "the clean merge could not be written"; return 1; }
  done
  d=$(git -C "$wt" diff --no-renames --name-status "$x" "$RV_HEAD" 2>/dev/null) || { _rv_no "the diff against the clean merge could not be read"; return 1; }
  [ -z "$d" ] || { [ -n "$row" ] && { [ "$d" = "$(printf 'A\t%s' "$row")" ] || [ "$d" = "$(printf 'M\t%s' "$row")" ]; }; } \
    || { _rv_no "HEAD's tree is not the clean merge of code ${c:0:8}${live:+, the live head ${live:0:8}} and main's ${mb:0:8}${row:+ plus $row} (git diff --name-status: $(printf '%s' "$d" | tr '\t' ' ' | paste -sd';' -))"; return 1; }
  xs=$(git -C "$wt" rev-list --no-merges "$RV_HEAD" --not "$c" $live "$mb" 2>/dev/null) || { _rv_no "HEAD's own commits could not be listed"; return 1; }
  n=$(printf '%s' "$xs" | grep -c .)
  [ "$n" = 0 ] || { [ "$n" = 1 ] && [ -n "$row" ] && [ "$(git -C "$wt" diff-tree --no-commit-id --no-renames --name-only -r "$xs" 2>/dev/null)" = "$row" ]; } \
    || { _rv_no "HEAD carries $n commit(s) beyond code ${c:0:8}, the live head and main, not only this pull request's own row"; return 1; }
  RV_C=$c
  _rv_no "HEAD ${RV_HEAD:0:8} is the clean merge of the receipted code ${c:0:8} (tree ${t:0:8})${live:+, the live head ${live:0:8}} and main's ${mb:0:8}${row:+, plus at most its own row}"
}

# What --row-only runs in prepr's place: two of the body checks pr-contract runs,
# at the head the verdict judged and with the live title -- step 7's body
# contract (`policy_lint.mjs --pr-body`) and the carry check
# (`carry_audit.py check`, pr-contract's reading: the tree's roster and the
# round branch's; prepr's step 7e reads the round branch alone). The contract is fed the
# credential prepr's step 7c reads (`gh_credential`: GITHUB_TOKEN, GH_TOKEN,
# else `gh auth token`), so its red-history walk -- the ancestry reds 7c
# answers, read from the same check runs -- reads them rather than printing
# its UNCHECKED skip. The other prepr steps read what the verdict has already
# pinned to the live head, which passed them: one added row moves no claim
# file, VERSION, code or closure, and (d) leaves the body the live one plus
# the caller's note -- so pr-contract's and prepr's figure lint and preflight,
# which read only that body and that tree, are not re-run either. The contract
# gets prepr's own `--base` (its BASE, the same merge base): without it a diff
# touching a `*_budgets.json` is refused unread (R10-FLY-ROWONLY-BASE).
row_only_checks() { # worktree body head title -> rc 0 when both checks pass
  ( cd "$1" || exit 1
    base=$(git merge-base origin/main HEAD 2>/dev/null) || { echo "no merge base with origin/main" >&2; exit 1; }
    p=$(mktemp) e=$(mktemp)
    git diff --no-renames --name-only "$base"...HEAD > "$p" && git diff --no-renames --name-only --diff-filter=a "$base"...HEAD > "$e" \
      || { rm -f "$p" "$e"; echo "the changed-path list did not derive from $base...HEAD" >&2; exit 1; }
    lint=tools/policy/policy_lint.mjs; test -f .claude/workflows/policy_lint.mjs && lint=.claude/workflows/policy_lint.mjs
    tok=${GITHUB_TOKEN:-${GH_TOKEN:-}}; [ -n "$tok" ] || tok=$(gh auth token 2>/dev/null) || tok=""
    GH_TOKEN=$tok node "$lint" --pr-body "$2" --head "$3" --title "$4" --paths-file "$p" --existing-file "$e" --base "$base"; rc=$?
    rm -f "$p" "$e"; [ "$rc" = 0 ] || exit "$rc"
    python3 -I tools/audit/carry_audit.py check --body "$2" )
}

# --- the bounded read-back (R9-RC-RECARRY-READBACK) -------------------------
# A push's new head is not always visible on GET /pulls/{n} the instant the
# push returns: GitHub's index lags the push, so a SINGLE read races it.
# Measured 2026-10-09T21:4xZ on the recarry of #2071: the push landed (the
# merge of the live head 1f9d606d with main 23d35497, sha 61617145), the one
# read answered the OLD sha, app_push refused "did not read back", and
# merge_train stopped the whole pass -- four other verdicted pull requests down
# with it (#2072, #2073, #2063, #2010, rc=1). The read-back exists on purpose
# (comment-readback.md, decision 0011's #1256 incident: a mint returned 201
# then 404 and left a branch wedged), so it is KEPT and made to DISTINGUISH --
# not deleted. Poll a fixed, stated budget and resolve to THREE outcomes, so an
# operator can tell a race from a wedge:
#   pushed and confirmed                      rc 0   (open at HEAD, body ok)
#   pushed and not visible within the budget  refuse (every read answered; none
#       at HEAD -- a race GitHub had not settled, not a refused push)
#   refused                                   refuse (no read could be performed)
# A silent retry-forever is the opposite failure -- a genuinely refused push
# would read as slow success -- so the budget is bounded and every settle it
# spends is printed, never implied. The clean case confirms on the first read
# and never sleeps (the loop breaks). The pin on the sha the verdict judged is
# unchanged: this reads the live head, never HEAD again.
#
# TRANSPORT vs MISMATCH (2026-10-12): the two refusal causes are kept apart.
# A *transport* failure -- the read could not be performed (HTTP 5xx, network
# error, timeout), an empty or unparseable answer where a PR document was
# expected, or the index still answering the old head -- retries within the
# budget: 4 reads (the first read plus 3 retries) settling 5s/15s/45s (~65s of
# sleeps), which rides out the measured transient (two train stops of ~90s
# recovery each, 2026-10-12). A *mismatch* -- a COMPLETED read that differs from what
# was meant to be posted (a body not byte-identical at the pushed sha, a read
# answering state=closed) -- NEVER retries: it refuses at once, because the
# byte-identical read-back (comment-readback.md) is the safety property and a
# retry would read as slow success. Both exhausted-transport refusals keep
# their own wording, so a race is still told from a wedge.
RB_TRIES=${APP_PUSH_READBACK_TRIES:-4}
RB_SLEEP=${APP_PUSH_READBACK_SLEEP:-5}

# One read of the pull request. On stdout, one verdict token:
#   ok            open, head == $2, body identical to $3 modulo one newline
#   stale <sha>   open, but the live head is <sha>, not $2 (the index is behind)
#   body          open at $2, but the body is not byte-identical
#   bad <why>     the API answered a shape this read does not vouch for
#   error <why>   the read could not be performed at all
read_once() { # url head body -> verdict token
  local url=$1 head=$2 body=$3 out
  out=$(curl -fsS -H @"$PRIV/token.h" -H "$ACCEPT" "$url" 2>/dev/null) \
    || { printf 'error curl-exit-%s' "$?"; return 0; }
  printf '%s' "$out" | python3 -c '
import sys, json
head, f = sys.argv[1], sys.argv[2]
try:
    d = json.loads(sys.stdin.read())
except ValueError:
    print("bad unparseable response"); sys.exit(0)
state = d.get("state"); live = (d.get("head") or {}).get("sha") or ""
if state != "open":
    print("bad state=%s" % state); sys.exit(0)
if live != head:
    print("stale %s" % live); sys.exit(0)
want = open(f).read(); got = d.get("body") or ""
# equal, or differing by EXACTLY ONE trailing newline on either side -- the
# measured shape (GitHub appends one; measured 2026-09-18); the both-sides-
# strip form would refuse the measured shape (live == want + "\n") because
# stripping want too hides the difference it exists to allow.
def eq1(a, b):
    return a == b or (a.endswith("\n") and a[:-1] == b) or (b.endswith("\n") and b[:-1] == a)
print("ok" if eq1(got, want) else "body")' "$head" "$body"
}

# The bounded read-back. Returns 0 when the push is confirmed visible; refuses
# (dies) otherwise, naming which of the two failure states it found. The loop
# breaks on the first `ok`, so a push already visible costs one read and no
# sleep. `stale` is the racing case and keeps polling. TRANSPORT (`error`,
# `bad unparseable`, other unvouchable answers) retries within the budget,
# sleeping RB_SLEEP * 3^(attempt-1) -- 5s/15s/45s at the defaults. A MISMATCH
# never retries: `body` at the right sha is settled, not a race, and `bad
# state=...` is a completed read that answers a state the posted push did not
# create -- both refuse at once as before.
confirm_readback() { # url num head body
  local url=$1 num=$2 head=$3 body=$4 attempt=1 v notvisible=0 detail="" delay
  delay=$RB_SLEEP
  while :; do
    v=$(read_once "$url" "$head" "$body")
    case "$v" in
      ok) return 0 ;;
      body) die "pull request #$num's body is not byte-identical to $body modulo one trailing newline" ;;
      bad\ state=*) die "the pull request did not read back at $head and the read was refused (the read answered ${v#bad }) -- re-read #$num by hand before touching anything" ;;
      stale\ *) notvisible=1; detail="the live head is still ${v#stale }" ;;
      error\ *) detail="the read could not be performed (${v#error })" ;;
      bad\ *) detail="the read answered ${v#bad }" ;;
      *) detail="the read answered <<$v>>" ;;
    esac
    [ "$attempt" -lt "$RB_TRIES" ] || break
    printf 'app_push: read-back %s/%s: %s; sleeping %ss\n' "$attempt" "$RB_TRIES" "$detail" "$delay"
    sleep "$delay"
    delay=$((delay * 3))
    attempt=$((attempt + 1))
  done
  if [ "$notvisible" = 1 ]; then
    die "pushed $head but the pull request did not read back at it: pushed and not visible within the budget ($RB_TRIES attempts over ~$(((delay - RB_SLEEP) / 2))s; $detail) -- a race GitHub had not indexed, not a refused push; re-read #$num by hand"
  fi
  die "the pull request did not read back at $head and the read was refused ($detail) -- re-read #$num by hand before touching anything"
}

# The branch name and every commit the pull request adds over main: one naming
# this host, or carrying a tool's attribution (a session link or trailer, the
# generated-by footer), is refused before anything is minted (#2310,
# R10-FLY-NO-FOOTERS). Over main, not only what this push publishes first: a
# commit first published on a ci-probe/* or handoff/* ref is the PR's too
# (R10-FLY-NO-FOOTERS-PUSH-PATHS). Main is fetched first, since a stale
# origin/main would charge the PR with main's own history; a failed fetch refuses.
judge_commits() { # worktree branch head -> rc 0 when ref_privacy's guard passes
  git -C "$1" fetch -q origin main 2>/dev/null || { echo "app_push: origin/main could not be fetched" >&2; return 1; }
  python3 -I "$(cd "$(dirname -- "$0")/../audit/seat" && pwd)/ref_privacy.py" guard --ref "$2" --commits "$3" \
    --over refs/remotes/origin/main -C "$1"
}

#: The one standing ref --branch-only force-pushes (selftest_absorb.py's STANDING).
STANDING_ABSORB=handoff/selftest-absorb

push_and_open() {
  local dry=0 bonly=0 recarry=0 rowonly=0 reuse=0 reused=0
  [ "${1:-}" = "--dry-run" ] && { dry=1; shift; }
  [ "${1:-}" = "--recarry" ] && { recarry=1; shift; }
  [ "${1:-}" = "--row-only" ] && { rowonly=1; shift; }
  [ "${1:-}" = "--reuse" ] && { reuse=1; shift; }
  if [ "${1:-}" = "--branch-only" ]; then
    bonly=1; shift
    [ $# -eq 3 ] || die "usage: app_push.sh --branch-only <owner/repo> <worktree> batch/<name>|$STANDING_ABSORB"
    [[ ${3:-} == batch/* || ${3:-} == "$STANDING_ABSORB" ]] \
      || die "--branch-only pushes a batch/ branch or $STANDING_ABSORB only, never '${3:-}'"
    set -- "$1" "$2" "$3" /dev/null
  fi
  [ "$recarry$bonly" != 11 ] || die "--recarry and --branch-only do not combine: a batch/ branch has no pull request to recarry"
  [ "$recarry$rowonly" != 11 ] || die "--recarry and --row-only do not combine: a recarry's head is a merge, a row's is one commit"
  [ "$rowonly$bonly" != 11 ] || die "--row-only and --branch-only do not combine: a batch/ branch has no pull request to row"
  [ "$reuse" = 0 ] || [ "$recarry$rowonly$bonly" = 000 ] || die "--reuse combines with none of --recarry, --row-only and --branch-only: each is its own verdict"
  [ $# -ge 4 ] || die "usage: app_push.sh [--dry-run] [--recarry|--row-only|--reuse] <owner/repo> <worktree> <branch> <body.md> [issue-numbers...]"
  local repo=$1 wt=$2 br=$3 body=$4
  shift 4
  [[ $repo =~ ^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$ ]] || die "repo '$repo' is not owner/repo"
  [[ $br =~ ^[A-Za-z0-9._][A-Za-z0-9._/-]*$ ]] || die "branch name '$br' is not a plain ref name"
  [ "$br" != "main" ] || die "refusing to push main: a push to main forces the full gate (CLAUDE.md rule 1); a pull request is not opened on it either"
  local issue
  for issue in "$@"; do
    [[ $issue =~ ^[0-9]+$ ]] || die "issue number '$issue' is not a number"
  done
  # The body is a path the caller typed; resolve it before any cd changes
  # what it means (push.sh's #622 rule: one expansion, no re-quoting). The
  # refusal names $body -- after `shift 4` the positional $4 is an issue
  # number or unset, and `set -u` trips on the unset one before die prints.
  local body_abs
  body_abs=$(cd "$(dirname -- "$body")" 2>/dev/null && printf '%s/%s\n' "$(pwd)" "$(basename -- "$body")") \
    || die "no body at $body"
  body=$body_abs
  [ "$bonly" = 1 ] || [ -f "$body" ] || die "no body file at $body"
  wt=$(cd "$wt" 2>/dev/null && pwd) || die "cannot enter worktree '$wt'"

  mint_identity

  # Is a pull request open on this branch? Read through `gh` before minting,
  # so a query that cannot answer refuses while nothing is minted. The head
  # filter is percent-encoded: a slash in a branch name is legal in a query
  # string but `gh api` passes the path through unexamined, and asking for
  # `head=o:fix/x` and being handed GitHub's reading of `o:fix` is a silence,
  # not an answer.
  local owner=${repo%/*} listing prnum=none
  [ "$bonly" = 1 ] || {
  command -v gh >/dev/null 2>&1 || die "no gh on PATH, so the open-pull-request query cannot be asked and NOTHING was pushed (push.sh's no-answer rule)"
  local headq; headq=$(printf '%s:%s' "$owner" "$br" | sed 's|:|%3A|g; s|/|%2F|g')
  listing=$(gh api "repos/$repo/pulls?head=$headq&state=open" 2>/dev/null) \
    || die "could not ask whether a pull request is open on $br (gh exited $?), so NOTHING was minted or pushed"
  prnum=$(pr_from_listing "$listing")
  [ "$prnum" != "unknown" ] \
    || die "the open-pull-request query on $br answered <<$listing>>, which names no pull request and states none is open; NOTHING was minted or pushed"
  }

  # --recarry: the verdict reads the live head and body from that listing,
  # then the note is written in both paths, naming the head the verdict judged.
  # Only the skip path's note says the merge took no resolution: on the other,
  # the verdict has just found it is not that merge, and prepr checks the head.
  local skip=0 RV_HEAD="" RV_P2="" RV_WHY="" RV_TITLE="" flag=recarry
  if [ "$recarry" = 1 ]; then
    recarry_verdict "$wt" "$listing" "$body" >/dev/null && skip=1
    if [ "$skip" = 1 ]; then echo "app_push: RECARRY: prepr SKIPPED: $RV_WHY"; else echo "app_push: RECARRY: prepr RUNS: $RV_WHY"; fi
    [ -n "$RV_HEAD" ] || die "--recarry: HEAD in $wt does not read back"
    # The note goes under the `## Head` HEADING pr-contract reads, never the
    # first substring `## Head`: prose quoting it took both of #2400's notes.
    local note why=""; [ -z "${REMERGE_WHY:-}" ] || why=" ($REMERGE_WHY)"
    if [ -n "$RV_P2" ]; then
      note="\`$RV_HEAD\` merges main \`${RV_P2:0:7}\` into the previous head: an automatic merge by the orchestrator, no resolution$why. The reviewed code is unchanged."
    else
      note="\`$RV_HEAD\` is the orchestrator's recarry of main into the previous head$why. It is not a clean merge of the live head and main ($RV_WHY), so prepr checked this head."
    fi
    [ "$dry" = 1 ] || python3 "$(dirname -- "$0")/head_note.py" "$body" "$note" \
      || die "--recarry: head_note.py named no new head under a ## Head heading in $body; nothing was minted or pushed"
  fi
  if [ "$rowonly" = 1 ]; then
    flag=row-only
    row_only_verdict "$wt" "$listing" "$body" >/dev/null && skip=1
    if [ "$skip" = 1 ]; then echo "app_push: ROW-ONLY: prepr SKIPPED: $RV_WHY"; else echo "app_push: ROW-ONLY: prepr RUNS: $RV_WHY"; fi
    [ -n "$RV_HEAD" ] || die "--row-only: HEAD in $wt does not read back"
  fi
  local RV_C=""
  if [ "$reuse" = 1 ]; then
    flag=reuse
    reuse_verdict "$wt" "$listing" "$br" >/dev/null && reused=1
    if [ "$reused" = 1 ]; then echo "app_push: REUSE: prepr's code steps SKIPPED, no heavy slot: $RV_WHY"; else echo "app_push: REUSE: full prepr RUNS: $RV_WHY"; fi
    [ -n "$RV_HEAD" ] || die "--reuse: HEAD in $wt does not read back"
  fi

  # THE #678 ORDERING: the body passes BEFORE anything is minted. prepr.sh
  # derives its diff from the worktree it runs in, so it runs with the
  # worktree as cwd; a refusal here leaves nothing minted, pushed or posted.
  # Asynchronous, so a stop signal interrupts the `wait` and the EXIT trap reaps
  # the tree (pr_args.sh's why).
  local prepr prepr_pid="" prepr_rc=0
  prepr="$(cd "$(dirname -- "$0")" && pwd)/prepr.sh"
  [ -f "$prepr" ] || die "no prepr.sh beside this script at $prepr"
  if [ "$bonly" = 0 ] && [ "$skip" = 0 ]; then
    # shellcheck disable=SC2030,SC2031 # the receipt's sha reaches prepr's environment alone
    ( cd "$wt" && if [ "$reused" = 1 ]; then export PREPR_SKIP_CODE=$RV_C; fi && bash "$prepr" "$body" "$@" ) & prepr_pid=$!
    wait "$prepr_pid" || prepr_rc=$?
    [ "$prepr_rc" = 0 ] \
      || die "the body did not pass tools/pr/prepr.sh, so NOTHING was minted, pushed or posted; repair it and run this again"
  fi
  [ "$rowonly$skip" != 11 ] || row_only_checks "$wt" "$body" "$RV_HEAD" "$RV_TITLE" \
    || die "--row-only: the body contract (policy_lint.mjs --pr-body) or the carry check (carry_audit.py) refused $body, so NOTHING was minted, pushed or posted"
  [ "$reused" = 0 ] || row_only_checks "$wt" "$body" "$RV_HEAD" "${RV_TITLE:-$(git -C "$wt" log -1 --format=%s)}" \
    || die "--reuse: the body contract (policy_lint.mjs --pr-body) or the carry check (carry_audit.py) refused $body, so NOTHING was minted, pushed or posted"

  # Only a committed tip is pushed: HEAD is the branch's tip, and the tree is
  # clean. A dirty worktree would push a sha whose tree the body never
  # measured, and a HEAD elsewhere would push a branch the seat is not on.
  local head tip
  head=$(git -C "$wt" rev-parse HEAD 2>/dev/null) || die "'$wt' is not a git worktree"
  tip=$(git -C "$wt" rev-parse --verify "refs/heads/$br" 2>/dev/null) \
    || die "no local branch '$br' in $wt"
  [ "$head" = "$tip" ] || die "worktree HEAD ($head) is not the committed tip of '$br' ($tip); commit or check out first"
  [ -z "$(git -C "$wt" status --porcelain 2>/dev/null)" ] \
    || die "worktree $wt is dirty; only a committed tip is pushed -- commit or clean it first"
  [ "$recarry$rowonly$reuse" = 000 ] || [ "$head" = "$RV_HEAD" ] \
    || die "--$flag: HEAD moved to $head after the verdict judged $RV_HEAD; nothing was minted or pushed"
  local subject; subject=$(git -C "$wt" log -1 --format=%s) || die "could not read the tip commit's subject"
  judge_commits "$wt" "$br" "$head" \
    || die "the branch or a commit the pull request adds would publish this host (#2310) or a tool's attribution; NOTHING was minted or pushed"

  if [ "$dry" = 1 ]; then
    if [ "$prnum" = "none" ]; then
      printf 'app_push: DRY-RUN: every refusal passed; would mint a token, push %s to %s, and CREATE a pull request from %s with %s; signed, minted, pushed and posted nothing\n' "$br" "$repo" "$br" "$body"
    else
      printf 'app_push: DRY-RUN: every refusal passed; would mint a token, push %s to %s, and PATCH #%s'"'"'s body from %s; signed, minted, pushed and posted nothing\n' "$br" "$repo" "$prnum" "$body"
    fi
    exit 0
  fi

  mint_token "$repo"

  # The App's push credential: generated, file-fed, and the only helper. See
  # the header for why a helper rather than extraheader or askpass. `get` is
  # the argv git actually passes (measured); `store`/`erase` are no-ops.
  cat > "$PRIV/credhelper.sh" <<HELPER
#!/bin/sh
case "\$1" in
  get) printf 'username=x-access-token\npassword=%s\n' "\$(sed 's/^Authorization: Bearer //' '$PRIV/token.h')" ;;
esac
HELPER
  chmod 700 "$PRIV/credhelper.sh"

  # The URL carries no credential; the token rides the helper's stdout pipe.
  # http.postBuffer=64m (bounded): git's 1 MiB default sends a larger push
  # chunked, and the remote hung up on every screenshot branch that hit it
  # (#1267) -- 64 MiB keeps such a push in one Content-Length request.
  # Asynchronous, as prepr above, so a stop signal interrupts the `wait`.
  local push_rc=0
  # Under gh_read's git retry (git_transient only: a 5xx, a reset, a timeout; a
  # rejection answers at once), as remerge_main.sh's fetches are.
  GIT_TERMINAL_PROMPT=0 python3 "$(cd "$(dirname -- "$0")/../audit/seat" && pwd)/gh_read.py" --git-retry \
    git -C "$wt" -c credential.helper= -c "credential.helper=$PRIV/credhelper.sh" \
    -c http.postBuffer=64m push "https://github.com/$repo.git" "$([ "$br" = "$STANDING_ABSORB" ] && echo +)$br" &
  wait $! || push_rc=$?
  [ "$push_rc" = 0 ] || die "the App's push of $br to $repo was refused; no pull request was opened or re-bodied"
  if [ "$bonly" = 1 ]; then
    printf 'app_push: PUSHED %s to %s:%s as the App; --branch-only, no pull request\n' "$head" "$repo" "$br"
    return 0
  fi

  local num url
  if [ "$prnum" = "none" ]; then
    python3 -c 'import sys, json
d = {"title": sys.argv[1], "head": sys.argv[2], "base": "main", "body": open(sys.argv[3]).read()}
json.dump(d, open(sys.argv[4], "w"))' "$subject" "$br" "$body" "$PRIV/pr.json" || die "could not write the pull-request payload"
    num=$(curl -fsS -X POST -H @"$PRIV/token.h" -H "$ACCEPT" "$API/repos/$repo/pulls" \
      --data-binary @"$PRIV/pr.json" \
      | python3 -c 'import sys,json; d=json.load(sys.stdin); print(d["number"], d["html_url"])') \
      || die "the pull-request POST was refused; the branch IS pushed as the App -- open or re-body the pull request by hand from $body"
  else
    num=$prnum
    python3 -c 'import sys, json
json.dump({"body": open(sys.argv[1]).read()}, open(sys.argv[2], "w"))' "$body" "$PRIV/pr.json" || die "could not write the body payload"
    curl -fsS -X PATCH -H @"$PRIV/token.h" -H "$ACCEPT" "$API/repos/$repo/pulls/$num" \
      --data-binary @"$PRIV/pr.json" >/dev/null \
      || die "the body PATCH on #$num was refused; the branch IS pushed as the App -- set the body by hand from $body"
  fi
  read -r num url <<<"$num"

  # The bounded read-back (R9-RC-RECARRY-READBACK): read the pull request back
  # -- open, at the pushed sha, body byte-identical modulo ONE trailing newline
  # -- polling a fixed, stated budget so a push GitHub has not yet indexed is
  # told from a push that was refused. Three outcomes; see confirm_readback.
  confirm_readback "$API/repos/$repo/pulls/$num" "$num" "$head" "$body"

  printf 'app_push: PUSHED %s to %s:%s as the App; pull request #%s is open at %s with the body read back: %s\n' \
    "$head" "$repo" "$br" "$num" "$head" "$url"
}

if [ "${1:-}" != "--self-test" ]; then
  push_and_open "$@"
  exit $?
fi

# ---------------------------------------------------------------------------
# --self-test: `gh`, `git`, `curl` and `openssl` are stubs on PATH; no network,
# no key, no real git. The script under test is a byte-identical COPY in a
# scratch directory beside a stub prepr.sh -- $0 resolves prepr.sh next to
# itself, so the copy drives the real ordering with a stub rather than a seam
# in the production code. Every refusal is paired with the healthy run it must
# NOT refuse, and every run gets its own TMPDIR, so "the private directory is
# gone" is read off the tree.
SELF="$(cd "$(dirname -- "$0")" && pwd)/$(basename -- "$0")"
W=$(mktemp -d) || exit 2
trap 'rm -rf "$W"' EXIT
mkdir -p "$W/bin" "$W/id" "$W/nokey" "$W/badid" "$W/tool" "$W/tool-wt"
cp "$SELF" "$W/tool/app_push.sh"
cp "$(dirname -- "$SELF")/head_note.py" "$W/tool/"
cp "$(dirname -- "$SELF")/app_mint.sh" "$W/tool/"
# The real guard, at the path the copy resolves it by (../audit/seat/), and the
# signal reap it sources from there.
mkdir -p "$W/audit/seat" && cp "$(dirname -- "$SELF")/../audit/seat/ref_privacy.py" "$W/audit/seat/" \
  && cp "$(dirname -- "$SELF")/../audit/seat/pr_args.sh" "$W/audit/seat/" \
  && cp "$(dirname -- "$SELF")/../audit/seat/gh_read.py" "$W/audit/seat/"
FAILS=0; N=0
st() { N=$((N + 1)); if [ "$1" = "$2" ]; then echo "ok   $3"; else echo "FAIL $3 (got '$1', want '$2')"; FAILS=$((FAILS + 1)); fi; }
SHA=1111111111111111111111111111111111111111
OTHER=2222222222222222222222222222222222222222
TOKEN=ghs_STUBTOKEN_must_never_print
JWTHEAD=eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9   # base64url of the JWT header
SIGB64=U1RVQlNJR05BVFVSRQ                      # base64url of STUBSIGNATURE
BR=fix/stub-x                                  # a slash: the head filter is encoded
printf '%s\n' "$SHA" > "$W/head.sha"
printf '424242\n' > "$W/id/hpo-author.appid.txt"; cp "$W/id/hpo-author.appid.txt" "$W/nokey/"
printf -- '-----BEGIN STUB KEY-----\nSTUBKEYMATERIAL\n-----END STUB KEY-----\n' > "$W/id/hpo-author.pem"
cp "$W/id/hpo-author.pem" "$W/badid/"; printf '4242a\n' > "$W/badid/hpo-author.appid.txt"
printf '## Head\n\n`%s`\n\n## Mutation proof\n\nm\n\n## Null control\n\nn\n\n## Figures\n\nnone\n\n## Red checks\n\nnone\n\n## Forward-carry\n\nnone\n\n## Friction\n\nnone\n' "$SHA" > "$W/body.md"

# The stub prepr.sh: logs its arguments, passes, or refuses on a marker file;
# on `prepr-tree` it starts a two-level sleep tree recorded by pid and blocks,
# so a stopped app_push can be judged by what survives it.
cat > "$W/tool/prepr.sh" <<'STUB'
#!/bin/bash
printf 'prepr %s%s\n' "${PREPR_SKIP_CODE:+PREPR_SKIP_CODE=$PREPR_SKIP_CODE }" "$*" >> "$STUB/log"
[ -f "$STUB/prepr-fails" ] && { echo "prepr: REFUSE" >&2; exit 1; }
if [ -f "$STUB/prepr-tree" ]; then
  echo $$ >> "$STUB/pids"
  bash -c 'sleep 30 & echo $! >> "$0"; wait' "$STUB/pids" & echo $! >> "$STUB/pids"
  wait; exit 1
fi
echo "PRE-PR: stub ok"
STUB
# The stub gh: only the open-pull-request query, answered from a fixture.
cat > "$W/bin/gh" <<'STUB'
#!/bin/bash
printf 'gh %s\n' "$*" >> "$STUB/log"
case "$*" in
  "api repos/o/r/pulls?head=o%3Afix%2Fstub-x&state=open")
    [ -f "$STUB/gh-fails" ] && exit 1
    if [ -f "$STUB/listing.json" ]; then cat "$STUB/listing.json"; else printf '[]'; fi ;;
  "auth token") [ -f "$STUB/gh-store" ] && printf 'gho_GHSTORE_stub\n' ;;
  *) exit 9 ;;
esac
STUB
# The stub git: worktree state from markers; the push logs its argv, runs the
# real generated helper once with `get` (the argv git passes), and can fail.
cat > "$W/bin/git" <<'STUB'
#!/bin/bash
printf 'git %s\n' "$*" >> "$STUB/log"
case "$*" in
  *"diff --no-renames --name-status "*) cat "$STUB/namestatus" ;;
  *"show "*":dev/programme/delivery/"*) cat "$STUB/row" ;;
  *"merge-base origin/main HEAD") echo 8888888888888888888888888888888888888888 ;;
  *"diff --no-renames --name-only"*) [[ $* == *--diff-filter=a* ]] || echo dev/programme/delivery/7.md ;;
  *"rev-parse HEAD")    # head-moves: the first read (the verdict's) is head.sha, every later one OTHER
    if [ -f "$STUB/head-moves" ] && [ -f "$STUB/head-read" ]; then printf '%s\n' "$OTHER_SHA_STUB"
    else : > "$STUB/head-read"; cat "$STUB/../head.sha"; fi ;;
  *"^@")  if [ -f "$STUB/parents" ]; then cat "$STUB/parents"; else printf '%s\n%s\n' "$P1_STUB" "$P2_STUB"; fi ;;
  *"^{tree}") if [ -f "$STUB/tree-differs" ]; then echo 4444; else echo 3333; fi ;;
  *"fetch -q origin main") ;;
  *"rev-list --first-parent refs/remotes/origin/main")
    printf '7777777777777777777777777777777777777777\n'; [ -f "$STUB/p2-off-main" ] || printf '%s\n' "$P2_STUB" ;;
  *"merge-tree --write-tree $P1_STUB $P2_STUB")
    if [ -f "$STUB/conflict" ]; then printf '3333\n\nCONFLICT (content): Merge conflict in x\n'; exit 1; fi
    echo 3333 ;;
  *"rev-parse --verify"*)
    if [ -f "$STUB/tip-moved" ]; then printf '%s\n' "$OTHER_SHA_STUB"; else cat "$STUB/../head.sha"; fi ;;
  *"status --porcelain") [ -f "$STUB/dirty" ] && printf ' M tools/audit/x.sh'; true ;;
  *"log -1 --format=%s") printf 'fix: the stub subject' ;;
  *"--not refs/remotes/origin/main")  # ref_privacy.py's read of the commits the PR adds: sha, emails, message
    if [ -f "$STUB/leaky-log" ]; then printf 'a\0371+t@users.noreply.github.com\0371+t@users.noreply.github.com\037fix: notes in /%s/exampleuser/x\036' Users
    else printf 'a\0371+t@users.noreply.github.com\0371+t@users.noreply.github.com\037fix: the stub subject\036'; fi ;;
  *"push https://github.com/"*)
    if [ -f "$STUB/push-fails" ]; then echo "error: stub push refused" >&2; exit 1; fi
    if [ -f "$STUB/push-flaky" ]; then rm -f "$STUB/push-flaky"; echo "error: RPC failed; HTTP 502 curl 22 The requested URL returned error: 502" >&2; exit 1; fi
    if [ -f "$STUB/push-tree" ]; then  # a push still running when the pusher is stopped
      echo $$ >> "$STUB/pids"
      bash -c 'sleep 30 & echo $! >> "$0"; wait' "$STUB/pids" & echo $! >> "$STUB/pids"
      wait; exit 1
    fi
    for a in "$@"; do
      case "$a" in credential.helper=*)
        sh "${a#credential.helper=}" get > "$STUB/credout" 2>&1 ;; esac
    done ;;
  *) exit 9 ;;
esac
STUB
OTHER_SHA_STUB=$OTHER P1_STUB=5555555555555555555555555555555555555555 P2_STUB=6666666666666666666666666666666666666666
# OLD_SHA_STUB is the head a racing read-back answers (the pre-push live head).
OLD_SHA_STUB=$OTHER
export OTHER_SHA_STUB P1_STUB P2_STUB OLD_SHA_STUB
# The stub curl: answers the App's calls; logs METHOD and path for the pulls
# endpoints so create/patch/read-back are distinguishable in the log.
cat > "$W/bin/curl" <<'STUB'
#!/bin/bash
url=""; data=""; hdr=""; method="GET"; prev=""
for a in "$@"; do
  [ "$prev" = "-X" ] && method="$a"
  case "$a" in https://*) url="$a" ;; @*.json) data="${a#@}" ;; @*.h) hdr="${a#@}" ;; esac
  prev="$a"
done
printf 'curl %s %s\n' "$method" "${url#https://api.github.com/}" >> "$STUB/log"
case "$url" in
  */repos/o/r/installation) cp "$hdr" "$STUB/jwtcopy"; printf '{"id": 99}' ;;
  */app/installations/99/access_tokens)
    printf '{"token": "ghs_STUBTOKEN_must_never_print", "permissions": {"contents": "write", "pull_requests": "write"}}' ;;
  */installation/token) grep -q 'ghs_STUBTOKEN' "$hdr" || exit 22; : ;;
  *"repos/o/r/pulls?head="*) exit 9 ;;  # the listing query goes through gh, never curl
  */repos/o/r/pulls)
    [ -n "$data" ] || exit 9            # a bare GET here is not a call this script makes
    cp "$hdr" "$STUB/tokencopy"; ls -l "$hdr" | cut -c1-10 > "$STUB/tokenmode"
    python3 "$STUB/../prjson.py" store "$data" "$STUB/live-body" "$STUB/../head.sha" ;;
  */repos/o/r/pulls/[0-9]*)
    cp "$hdr" "$STUB/tokencopy"; ls -l "$hdr" | cut -c1-10 > "$STUB/tokenmode"
    if [ -n "$data" ]; then              # PATCH
      [ -f "$STUB/refuse-patch" ] && { echo "curl: (22) error: 422" >&2; exit 22; }
      python3 "$STUB/../prjson.py" store "$data" "$STUB/live-body" "$STUB/../head.sha"
    else                                 # GET read-back
      [ -f "$STUB/refuse-get" ] && exit 22
      n=$(cat "$STUB/get-n" 2>/dev/null || echo 0); n=$((n + 1)); printf '%s' "$n" > "$STUB/get-n"
      # fail-get-first: the FIRST read answers a transport failure (a 502), a
      # later one the pushed pull request. closed-pr: the read answers a
      # pull request that is not open -- a completed read that differs.
      if [ -f "$STUB/fail-get-first" ] && [ "$n" -eq 1 ]; then
        echo "curl: (22) error: 502 Bad Gateway" >&2; exit 22
      fi
      # read-race: the head index lags the push, so the FIRST read answers the
      # OLD sha and a later one the pushed sha. read-stale: it never catches up.
      if [ -f "$STUB/closed-pr" ]; then
        printf '{"number": 7, "state": "closed", "head": {"sha": "%s"}, "html_url": "https://example.test/pr7", "body": "b\\n"}' "$(cat "$STUB/../head.sha")"
      elif [ -f "$STUB/read-stale" ] || { [ -f "$STUB/read-race" ] && [ "$n" -le 1 ]; }; then
        python3 "$STUB/../prjson.py" stale "$STUB/live-body" "$OLD_SHA_STUB"
      elif [ -f "$STUB/mangle-body" ]; then
        printf '{"number": 7, "state": "open", "head": {"sha": "%s"}, "html_url": "https://example.test/pr7", "body": "edited by someone else\\n"}' "$(cat "$STUB/../head.sha")"
      else
        python3 "$STUB/../prjson.py" get "$STUB/live-body" "$STUB/../head.sha"
      fi
    fi ;;
  *) exit 9 ;;
esac
STUB
# prjson.py: `store <json> <live> <sha>` records a posted payload's body and
# echoes a pull-request json; `get <live> <sha>` echoes one whose body is the
# stored body plus ONE trailing newline -- the form GitHub was measured to
# return.
cat > "$W/prjson.py" <<'PY'
import json, sys
v = sys.argv[1:]
if v[0] == "store":
    body = json.load(open(v[1])).get("body", "")
    open(v[2], "w").write(body)
    sha = open(v[3]).read().strip()
elif v[0] == "stale":
    # an open pull request whose live head is a DIFFERENT sha: the index has not
    # caught the push. This is the racing first read (R9-RC-RECARRY-READBACK).
    body = open(v[1]).read() + "\n"
    sha = v[2]
else:
    body = open(v[1]).read() + "\n"
    sha = open(v[2]).read().strip()
print(json.dumps({"number": 7, "state": "open", "head": {"sha": sha},
                  "html_url": "https://example.test/pr7", "body": body}))
PY
cat > "$W/bin/openssl" <<'STUB'
#!/bin/bash
printf 'openssl %s\n' "$*" >> "$STUB/log"
case "$1" in
  base64) base64 | tr -d '\n' ;;
  dgst) [ -s "$4" ] || exit 1; cat >/dev/null; printf 'STUBSIGNATURE' ;;
  *) exit 9 ;;
esac
STUB
chmod +x "$W/tool/prepr.sh" "$W/bin/gh" "$W/bin/git" "$W/bin/curl" "$W/bin/openssl"

mkcase() { # name -> a stub dir with its own log and TMPDIR
  local d="$W/$1"; mkdir -p "$d/tmp"; : > "$d/log"
}
run() { # name args... -> rc; out/err captured in the case dir
  local d="$W/$1"; shift
  ( export STUB="$d" PATH="$W/bin:$PATH" TMPDIR="$d/tmp" HPO_IDENTITY_DIR="${IDDIR:-$W/id}"
    bash "$W/tool/app_push.sh" "$@" > "$d/out" 2> "$d/err" )
}
calls() { grep -c "^$2" "$W/$1/log"; }
leftover() { find "$W/$1/tmp" -mindepth 1 | wc -l | tr -d ' '; }
leaks() { cat "$W/$1/out" "$W/$1/err" | grep -c -e "$TOKEN" -e STUBKEYMATERIAL -e STUBSIGNATURE -e "$JWTHEAD" -e "$SIGB64"; }
firstline() { grep -n "$2" "$W/$1/log" | head -1 | cut -d: -f1; }
# The settles the bounded read-back printed: the budget a case spent (0 = the
# first read confirmed, R9-RC-RECARRY-READBACK).
settles() { grep -c '^app_push: read-back ' "$W/$1/out"; }

# The happy path: no pull request open, so push, then create, then read back.
mkcase ok
run ok o/r "$W/tool-wt" "$BR" "$W/body.md" 1234; st $? 0 "a passing body, a clean tip and no open pull request: pushed and created"
lp=$(firstline ok '^prepr ');      lm=$(firstline ok '^curl GET repos/o/r/installation$')
lu=$(firstline ok '^git -C .* -c credential.helper= .*push '); lpr=$(firstline ok '^curl POST repos/o/r/pulls$')
if [ -n "$lp" ] && [ -n "$lm" ] && [ -n "$lu" ] && [ -n "$lpr" ] \
   && [ "$lp" -lt "$lm" ] && [ "$lm" -lt "$lu" ] && [ "$lu" -lt "$lpr" ]; then ORD=ordered; else ORD="prepr=$lp mint=$lm push=$lu pr=$lpr"; fi
st "$ORD" ordered "prepr ran before the mint, the mint before the push, the push before the pull request (#678's ordering)"
st "$(grep -c 'credential.helper= -c credential.helper=' "$W/ok/log")" 1 "the push resets the host's credential helpers before adding the App's"
st "$(grep -c -- '-c http.postBuffer=64m push ' "$W/ok/log")" 1 "the push argv carries -c http.postBuffer=64m, so an over-1-MiB branch does not go chunked (#1267)"
st "$(grep -c " push https://github.com/o/r.git $BR" "$W/ok/log")" 1 "and pushes over a token-free https URL to the branch"
st "$(grep -c "$TOKEN\|Authorization:" "$W/ok/log")" 0 "the token and header text appear on NO stubbed command line, push included"
st "$(python3 -c 'import sys; sys.stdout.write(open(sys.argv[1]).read())' "$W/ok/live-body")" "$(cat "$W/body.md")" "the created pull request carries the body file's exact bytes"
st "$(grep -c '^curl GET repos/o/r/pulls/7$' "$W/ok/log")" 1 "the pull request is read back once, through the App token"
st "$(grep -c "Bearer $TOKEN" "$W/ok/tokencopy")" 1 "(null control: the token did reach GitHub, from a mode-600 header file)"
st "$(cat "$W/ok/tokenmode")" "-rw-------" "and that header file was mode 600 while it existed"
st "$(grep -c "password=$TOKEN" "$W/ok/credout")" 1 "(null control: the credential helper delivered the token from the file, over its stdout)"
st "$(calls ok 'curl DELETE installation/token')" 1 "the installation token is revoked on exit"
st "$(leftover ok)" 0 "the private directory is gone after a success"
st "$(leaks ok)" 0 "no token, JWT, key or signature text in stdout or stderr after a success"
st "$(grep -c '^app_push: PUSHED ' "$W/ok/out")" 1 "and the read-back success line is printed"

# A pull request already open: PATCH its body instead of creating one.
mkcase prexist; printf '[{"number": 7}]' > "$W/prexist/listing.json"
run prexist o/r "$W/tool-wt" "$BR" "$W/body.md"; st $? 0 "an open pull request on the branch: pushed and re-bodied, not duplicated"
st "$(grep -c '^curl PATCH repos/o/r/pulls/7$' "$W/prexist/log")" 1 "its body is PATCHed with one call"
st "$(grep -c '^curl POST repos/o/r/pulls$' "$W/prexist/log")" 0 "and no create POST is made"
st "$(grep -c "$TOKEN" "$W/prexist/live-body" 2>/dev/null)" 0 "the PATCHed body carries no token"

# Refusals, each before anything is minted.
mkcase preprfail; : > "$W/preprfail/prepr-fails"
run preprfail o/r "$W/tool-wt" "$BR" "$W/body.md"; st $? 1 "REFUSE: prepr fails, so nothing is minted, pushed or posted"
st "$(calls preprfail curl)" 0 "no curl call at all: the refusal precedes the mint"
st "$(grep -c '^git .*push' "$W/preprfail/log")" 0 "and no push either (the ok case above is the healthy arm: it pushes exactly once)"

# R10-PUSHER-REAP: app_push TERMed while prepr runs ends prepr's whole tree.
# Its own pid, not a wrapping subshell's, gets the signal; every pid is
# polled, since a killed child can be a zombie for a moment.
alive_of() { local p n k=0; while :; do n=0
  for p in $(cat "$1" 2>/dev/null); do kill -0 "$p" 2>/dev/null && n=$((n + 1)); done
  if [ "$n" = 0 ] || [ "$k" -ge 30 ]; then echo "$n"; return; fi; sleep 0.1; k=$((k + 1)); done; }
mkcase stopped; : > "$W/stopped/prepr-tree"; : > "$W/stopped/pids"
( export STUB="$W/stopped" PATH="$W/bin:$PATH" TMPDIR="$W/stopped/tmp" HPO_IDENTITY_DIR="$W/id"
  exec bash "$W/tool/app_push.sh" o/r "$W/tool-wt" "$BR" "$W/body.md" > "$W/stopped/out" 2> "$W/stopped/err" ) & ap=$!
k=0; while [ "$(wc -l < "$W/stopped/pids")" -lt 3 ] && [ $k -lt 300 ]; do sleep 0.05; k=$((k + 1)); done
st "$(wc -l < "$W/stopped/pids" | tr -d ' ')" 3 "the stopped case's prepr tree started (three pids)"
kill -TERM "$ap"; wait "$ap"; st $? 143 "app_push TERMed mid-prepr exits 143"
st "$(alive_of "$W/stopped/pids")" 0 "and leaves none of prepr's tree alive (R10-PUSHER-REAP)"
st "$(calls stopped curl)" 0 "and minted nothing"
for p in $(cat "$W/stopped/pids"); do case $p in ''|*[!0-9]*) ;; *) kill -KILL "$p" 2>/dev/null ;; esac; done
# ... and INT too: prepr runs asynchronously, so the INT does not wait behind it.
# A background job starts with INT ignored, which bash cannot undo; the exec resets it.
mkcase stoppedint; : > "$W/stoppedint/prepr-tree"; : > "$W/stoppedint/pids"
( export STUB="$W/stoppedint" PATH="$W/bin:$PATH" TMPDIR="$W/stoppedint/tmp" HPO_IDENTITY_DIR="$W/id"
  exec python3 -I -c 'import os, signal, sys; signal.signal(signal.SIGINT, signal.SIG_DFL); os.execvp("bash", sys.argv[1:])' \
    bash "$W/tool/app_push.sh" o/r "$W/tool-wt" "$BR" "$W/body.md" > "$W/stoppedint/out" 2> "$W/stoppedint/err" ) & ap=$!
k=0; while [ "$(wc -l < "$W/stoppedint/pids")" -lt 3 ] && [ $k -lt 300 ]; do sleep 0.05; k=$((k + 1)); done
st "$(wc -l < "$W/stoppedint/pids" | tr -d ' ')" 3 "the INT case's prepr tree started (three pids)"
kill -INT "$ap"; k=0
while kill -0 "$ap" 2>/dev/null && [ "$(ps -o stat= -p "$ap" | tr -d ' ' | cut -c1)" != Z ] && [ $k -lt 40 ]; do sleep 0.1; k=$((k + 1)); done
st "$(ps -o stat= -p "$ap" 2>/dev/null | tr -d ' ' | cut -c1 | grep -qv Z && echo alive || echo gone)" gone "app_push INTed mid-prepr ends within 4 s, not behind prepr"
st "$(alive_of "$W/stoppedint/pids")" 0 "and leaves none of prepr's tree alive"
kill -KILL "$ap" 2>/dev/null; wait "$ap" 2>/dev/null
for p in $(cat "$W/stoppedint/pids"); do case $p in ''|*[!0-9]*) ;; *) kill -KILL "$p" 2>/dev/null ;; esac; done
# ... and stopped after the mint, mid-push: app_mint.sh's own traps would replace the
# reap's EXIT trap (MINT_TRAP=caller keeps it), so the push would outlive the pusher.
for sig in TERM INT; do
  c=stoppedpush$sig; mkcase $c; : > "$W/$c/push-tree"; : > "$W/$c/pids"
  ( export STUB="$W/$c" PATH="$W/bin:$PATH" TMPDIR="$W/$c/tmp" HPO_IDENTITY_DIR="$W/id"
    exec python3 -I -c 'import os, signal, sys; signal.signal(signal.SIGINT, signal.SIG_DFL); os.execvp("bash", sys.argv[1:])' \
      bash "$W/tool/app_push.sh" o/r "$W/tool-wt" "$BR" "$W/body.md" > "$W/$c/out" 2> "$W/$c/err" ) & ap=$!
  k=0; while [ "$(wc -l < "$W/$c/pids")" -lt 3 ] && [ $k -lt 300 ]; do sleep 0.05; k=$((k + 1)); done
  st "$(wc -l < "$W/$c/pids" | tr -d ' ')" 3 "the mid-push $sig case's push tree started (three pids)"
  kill -$sig "$ap"; k=0
  while kill -0 "$ap" 2>/dev/null && [ "$(ps -o stat= -p "$ap" | tr -d ' ' | cut -c1)" != Z ] && [ $k -lt 40 ]; do sleep 0.1; k=$((k + 1)); done
  st "$(ps -o stat= -p "$ap" 2>/dev/null | tr -d ' ' | cut -c1 | grep -qv Z && echo alive || echo gone)" gone "app_push ${sig}ed mid-push, after the mint, ends within 4 s"
  st "$(alive_of "$W/$c/pids")" 0 "and leaves none of the push's tree alive"
  st "$(grep -c '^curl DELETE installation/token' "$W/$c/log")" 1 "and revokes the token it minted"
  kill -KILL "$ap" 2>/dev/null; wait "$ap" 2>/dev/null
  for p in $(cat "$W/$c/pids"); do case $p in ''|*[!0-9]*) ;; *) kill -KILL "$p" 2>/dev/null ;; esac; done
done

mkcase leaky; : > "$W/leaky/leaky-log"
run leaky o/r "$W/tool-wt" "$BR" "$W/body.md"; st $? 1 "REFUSE: a commit message naming a host path (#2310)"
st "$(grep -c 'would publish this host (#2310)' "$W/leaky/err")" 1 "naming the reason"
st "$(calls leaky curl)$(grep -c '^git .*push' "$W/leaky/log")" 00 "and nothing was minted or pushed"
mkcase dirty; : > "$W/dirty/dirty"
run dirty o/r "$W/tool-wt" "$BR" "$W/body.md"; st $? 1 "REFUSE: a dirty worktree, prepr passed"
st "$(grep -c 'dirty; only a committed tip' "$W/dirty/err")" 1 "naming the dirty worktree"
st "$(calls dirty curl)" 0 "and nothing was minted"

mkcase tipmoved; : > "$W/tipmoved/tip-moved"
run tipmoved o/r "$W/tool-wt" "$BR" "$W/body.md"; st $? 1 "REFUSE: HEAD is not the branch's committed tip"
st "$(grep -c 'is not the committed tip' "$W/tipmoved/err")" 1 "naming the mismatch"
st "$(calls tipmoved curl)" 0 "and nothing was minted"

mkcase nokey
IDDIR="$W/nokey" run nokey o/r "$W/tool-wt" "$BR" "$W/body.md"; st $? 1 "REFUSE: the App private key is missing"
st "$(wc -l < "$W/nokey/log" | tr -d ' ')" 0 "before any prepr, gh, git, openssl or curl call"

mkcase badid
IDDIR="$W/badid" run badid o/r "$W/tool-wt" "$BR" "$W/body.md"; st $? 1 "REFUSE: an App id with a non-digit in it"
st "$(grep -c 'digits only' "$W/badid/err")" 1 "refused as malformed, not stripped to digits"
st "$(wc -l < "$W/badid/log" | tr -d ' ')" 0 "before any prepr, gh, git, openssl or curl call"

mkcase ghfail; : > "$W/ghfail/gh-fails"
run ghfail o/r "$W/tool-wt" "$BR" "$W/body.md"; st $? 1 "REFUSE: the open-pull-request query did not answer"
st "$(calls ghfail curl)" 0 "no answer, no mint: nothing was minted or pushed"
mkcase ghunknown; printf 'GraphQL: Could not resolve to a Repository' > "$W/ghunknown/listing.json"
run ghunknown o/r "$W/tool-wt" "$BR" "$W/body.md"; st $? 1 "REFUSE: prose is not a listing (the fail-open shape push.sh refuses)"

mkcase mainbr
run mainbr o/r "$W/tool-wt" main "$W/body.md"; st $? 1 "REFUSE: pushing main is not this tool's job"
mkcase usage
run usage o/r "$W/tool-wt" "$BR"; st $? 1 "REFUSE: four arguments are required"
mkcase nobody
run nobody o/r "$W/tool-wt" "$BR" "$W/nobody/missing/body.md"; st $? 1 "REFUSE: a body path that does not resolve"
st "$(grep -c '^app_push: REFUSE: no body at ' "$W/nobody/err")" 1 "naming the body path itself, not the pre-shift \$4 that set -u trips on after shift 4"

# After the mint: the push and the pull request can still fail, and the trap
# still revokes and removes.
mkcase pushfail; : > "$W/pushfail/push-fails"
run pushfail o/r "$W/tool-wt" "$BR" "$W/body.md"; st $? 1 "a refused push exits non-zero"
st "$(grep -c 'was refused' "$W/pushfail/err")" 1 "with the refused wording on the push itself (the read-back is never reached for a refused push)"
st "$(grep -c '^curl \(POST\|PATCH\) repos/o/r/pulls' "$W/pushfail/log")" 0 "and no pull request was created or re-bodied"
st "$(calls pushfail 'curl DELETE installation/token')" 1 "the token is revoked after the failed push"
st "$(leftover pushfail)" 0 "and the private directory is gone, token and all"

# R10-GH-READ-RESIDUE: one transient push failure is ridden out (gh_read's
# git_transient); a refusal is pushed once and answered at once (the null control).
mkcase pushflaky; : > "$W/pushflaky/push-flaky"
run pushflaky o/r "$W/tool-wt" "$BR" "$W/body.md"; st $? 0 "a push that fails once on a 502 still lands and opens the pull request"
st "$(grep -c '^git .*push https://github.com/' "$W/pushflaky/log")" 2 "the push was tried twice (one transient failure, one success)"
st "$(grep -c '^git .*push https://github.com/' "$W/pushfail/log")" 1 "a refused push is tried once, never retried"

mkcase mangle; : > "$W/mangle/mangle-body"
run mangle o/r "$W/tool-wt" "$BR" "$W/body.md"; st $? 1 "a body that reads back different refuses, though the POST returned 0"
st "$(grep -c 'modulo one trailing newline' "$W/mangle/err")" 1 "naming the byte-identity rule it failed"
st "$(calls mangle 'curl DELETE installation/token')" 1 "the token is revoked after the failed read-back"
st "$(leaks mangle)" 0 "and no token, JWT, key or signature text reached stdout or stderr"

# --dry-run: every refusal, then nothing signed.
mkcase dry
run dry --dry-run o/r "$W/tool-wt" "$BR" "$W/body.md" 1234; st $? 0 "--dry-run passes every refusal"
st "$(calls dry curl)" 0 "and makes no curl call: nothing minted, pushed or posted"
st "$(calls dry openssl)" 0 "and signs nothing"
st "$(grep -c '^git .*push' "$W/dry/log")" 0 "and pushes nothing"
st "$(grep -c '^app_push: DRY-RUN' "$W/dry/out")" 1 "reporting what it would do"
mkcase dryfail; : > "$W/dryfail/prepr-fails"
run dryfail --dry-run o/r "$W/tool-wt" "$BR" "$W/body.md"; st $? 1 "--dry-run still refuses what a real run would"

# --branch-only: merge_train.py's batch proof. It pushes a batch/ branch and
# nothing else; prepr-fails is set, so a prepr call would refuse it.
mkcase bonly; : > "$W/bonly/prepr-fails"
run bonly --branch-only o/r "$W/tool-wt" batch/proof-1; st $? 0 "--branch-only pushes a batch/ branch without a body"
st "$(grep -c ' push https://github.com/o/r.git batch/proof-1' "$W/bonly/log")" 1 "through the App's helper, once"
st "$(grep -c '^curl \(POST\|PATCH\|GET\) repos/o/r/pulls' "$W/bonly/log")$(calls bonly prepr)$(calls bonly gh)" 000 "and opens, re-bodies and reads no pull request, runs no prepr and asks gh nothing"
st "$(calls bonly 'curl DELETE installation/token')$(leftover bonly)$(leaks bonly)" 100 "the token is revoked, the private directory gone, nothing leaked"
# The selftest-absorb beat row's standing ref: pushed the same way, forced.
mkcase bstand; : > "$W/bstand/prepr-fails"
run bstand --branch-only o/r "$W/tool-wt" handoff/selftest-absorb; st $? 0 "--branch-only pushes the standing handoff/selftest-absorb ref without a body"
st "$(grep -c ' push https://github.com/o/r.git +handoff/selftest-absorb$' "$W/bstand/log")$(grep -c ' push https://github.com/o/r.git +batch/' "$W/bonly/log")" 10 "force-pushed, it alone (a batch/ branch is not forced)"
st "$(grep -c '^curl \(POST\|PATCH\|GET\) repos/o/r/pulls' "$W/bstand/log")$(calls bstand prepr)" 00 "and opens no pull request and runs no prepr"
mkcase bhand
run bhand --branch-only o/r "$W/tool-wt" handoff/selftest-absorb-x; st $? 1 "REFUSE: --branch-only on any other handoff ref (null control: one character more)"
st "$(wc -l < "$W/bhand/log" | tr -d ' ')" 0 "before any call"
mkcase bonlyfix
run bonlyfix --branch-only o/r "$W/tool-wt" "$BR"; st $? 1 "REFUSE: --branch-only on a fix branch, which would skip its prepr"
st "$(wc -l < "$W/bonlyfix/log" | tr -d ' ')" 0 "before any call (null control for the pair above: same flag, another branch)"

# --recarry (decision on #201, comment 6070202495). Every case has its own
# body copy and a listing whose live head is P1 and whose live body is the
# body less its trailing newline (the normalisation (c) allows).
recase() { # name [live-head] [live-body-file] -> a case with its listing
  mkcase "$1"; cp "$W/body.md" "$W/$1/body.md"
  python3 -c 'import json, sys
print(json.dumps([{"number": 7, "head": {"sha": sys.argv[1]}, "body": open(sys.argv[2]).read().rstrip("\n")}]))' \
    "${2:-$P1_STUB}" "${3:-$W/body.md}" > "$W/$1/listing.json"
}
noted() { grep -c "^\`$SHA\` merges main \`6666666\` into the previous head: an automatic merge" "$W/$1/live-body" 2>/dev/null; }
runs_noted() { # the RUNS note: no "no resolution" claim, and the verdict's reason
  grep -c "^\`$SHA\` is the orchestrator's recarry of main into the previous head\. It is not a clean merge of the live head and main ($2.*), so prepr checked this head\.$" "$W/$1/live-body" 2>/dev/null; }
recase rok; : > "$W/rok/prepr-fails"
run rok --recarry o/r "$W/tool-wt" "$BR" "$W/rok/body.md"; st $? 0 "--recarry: a clean 2-parent merge of the live head and main, live body: pushed (prepr-fails set, so a prepr call would refuse it)"
st "$(calls rok prepr)" 0 "and prepr was skipped"
st "$(grep -c '^app_push: RECARRY: prepr SKIPPED: HEAD 11111111 is the clean merge of the live head 55555555' "$W/rok/out")" 1 "naming the path and why in one line"
st "$(noted rok)" 1 "the PATCHed body names the new head, and main by parent 2's sha, under ## Head, which pr-contract requires"
st "$(python3 -c 'import sys; a, b = (open(f).read() for f in sys.argv[1:]); print(a.replace(a[a.index("`"):a.index("unchanged.") + 12], "", 1) == b)' "$W/rok/live-body" "$W/body.md")" True "and nothing else in it moved: less the note, it is the live body"
st "$(grep -c '^curl PATCH repos/o/r/pulls/7$' "$W/rok/log")" 1 "and the open pull request is re-bodied, not duplicated"
st "$(settles rok)$(cat "$W/rok/get-n" 2>/dev/null)" 01 "(null control: a --recarry whose head is already current confirms on the FIRST read and prints no settle)"
refused() { # name want-reason -- each refusal arm runs prepr once, exactly as without the flag
  run "$1" --recarry o/r "$W/tool-wt" "$BR" "$W/$1/body.md"; st $? 0 "--recarry REFUSES the skip ($1): prepr runs and passes, so it pushes"
  st "$(calls "$1" prepr)$(grep -c "^app_push: RECARRY: prepr RUNS: $2" "$W/$1/out")$(runs_noted "$1" "$2")$(noted "$1")" 1110 "... prepr ran once, the one line names why ($2), and the note names the head without claiming no resolution"
}
recase rp1 "$OTHER";        refused rp1 "parent 1 55555555 is not the live pull-request head 22222222"
recase rone; printf '%s\n' "$P1_STUB" > "$W/rone/parents"; refused rone "HEAD has 1 parent(s), not a 2-parent merge"
recase rp2; : > "$W/rp2/p2-off-main"; refused rp2 "parent 2 66666666 is not on the freshly fetched origin/main's first-parent chain"
recase rtree; : > "$W/rtree/tree-differs"; refused rtree "HEAD's tree is not the clean merge of its parents"
recase rconf; : > "$W/rconf/conflict"; refused rconf "parent 1 and parent 2 do not merge cleanly"
printf 'an edited body\n' > "$W/edited.md"
recase rbody "" "$W/edited.md"; refused rbody "the body file is not the live pull-request body"
mkcase rnone; cp "$W/body.md" "$W/rnone/body.md"; refused rnone "no open pull request whose live head reads back"
recase rbodyfail "" "$W/edited.md"; : > "$W/rbodyfail/prepr-fails"
run rbodyfail --recarry o/r "$W/tool-wt" "$BR" "$W/rbodyfail/body.md"; st $? 1 "--recarry: a body edit goes to prepr, and prepr's refusal stands"
st "$(grep -c '^git .*push' "$W/rbodyfail/log")$(calls rbodyfail curl)" 00 "and nothing was minted or pushed"
# The stubs above encode what git prints; this drives the production
# recarry_verdict, extracted from this file, against REAL git: a bare origin,
# a clean main merge (skips), that merge amended with one more file, and a
# conflicted merge resolved by hand (both refuse).
R="$W/real"; mkdir -p "$R"
. "$(dirname -- "$SELF")/../../tests/throwaway_git.sh" && throwaway_git_env || { echo "FAIL tests/throwaway_git.sh did not load"; exit 1; }
rgit() { git "$@" >/dev/null 2>&1; }
eval "$(sed -n '/^recarry_verdict() {/,/^}/p' "$SELF")"
rv() { recarry_verdict "$R/wt" "$(python3 -c 'import json, sys
print(json.dumps([{"number": 7, "head": {"sha": sys.argv[1]}, "body": "b"}]))' "$(git -C "$R/wt" rev-parse "origin/$1")")" "$W/rbody.md"; }
printf 'b\n' > "$W/rbody.md"
throwaway_git_init "$R/origin.git" -q --bare -b main && throwaway_git_clone -q "$R/origin.git" "$R/wt" >/dev/null 2>&1 \
  && (cd "$R/wt" && printf 'x\n' > x && rgit add x && rgit commit -qm base && rgit push -q origin HEAD:main \
      && rgit checkout -q -b fix && printf 'f\n' > f && printf 'fx\n' > x && rgit add f x && rgit commit -qm fix && rgit push -q origin fix \
      && rgit checkout -q -b other main && printf 'rm -rf\n' > evil.py && rgit add evil.py && rgit commit -qm evil && rgit tag evil \
      && rgit rm -q evil.py && printf 'o\n' > o && rgit add o && rgit commit -qm "other: final" \
      && rgit checkout -q main && rgit merge -q --no-ff --no-edit other && rgit push -q origin main \
      && rgit checkout -q -b conf origin/main~1 && printf 'cm\n' > o && rgit add o && rgit commit -qm conf && rgit push -q origin conf \
      && rgit checkout -q fix && rgit merge -q --no-edit evil)
# MAIN LONGER THAN A PIPE BUFFER (review of #2069, round 2): 6000 first-parent
# commits, ~240 KB of rev-list output, written by one fast-import. A reader
# that quits at main's tip (`| grep -q`) kills rev-list with SIGPIPE, and
# pipefail reads that as "not on the chain" for the honest merge below.
python3 -c 'import sys
tip = sys.argv[1]
for i in range(6000):
    sys.stdout.write("commit refs/heads/main\ncommitter t <1+t@users.noreply.github.com> %d +0000\ndata 2\nc\n%s\n" % (1700000000 + i, "from %s\n" % tip if i == 0 else ""))' \
  "$(git -C "$R/wt" rev-parse main)" | git -C "$R/wt" fast-import --quiet && rgit -C "$R/wt" push -q origin main
st "$(git -C "$R/wt" rev-list --first-parent origin/main | wc -c | awk '{print ($1 > 65536) ? "over" : "under"}')" over "real git: main's first-parent list is over 64 KB, past any pipe buffer"
st "$(git -C "$R/wt" merge-base --is-ancestor evil origin/main && echo ancestor)$(git -C "$R/wt" ls-tree --name-only HEAD | grep -c evil.py)" ancestor1 "real git (review of #2069): parent 2 is a merged branch's intermediate commit, an ancestor of origin/main, and HEAD carries its evil.py"
st "$(rv fix)" "parent 2 $(git -C "$R/wt" rev-parse --short=8 evil) is not on the freshly fetched origin/main's first-parent chain" "real git: that side-branch parent 2 refuses (a)"
(cd "$R/wt" && rgit reset -q --hard origin/fix && rgit merge -q --no-edit origin/main)
st "$(rv fix >/dev/null; echo $?)" 0 "real git: the honest merge of origin/main into the same live head passes (a), (b) and (c) (null control)"
(cd "$R/wt" && printf 'y\n' > y && rgit add y && rgit commit -q --amend --no-edit)
st "$(rv fix)" "HEAD's tree is not the clean merge of its parents: it carries more than the merge" "real git: the same merge amended with one more file refuses (b)"
(cd "$R/wt" && rgit checkout -q conf && rgit merge -q --no-edit origin/main; printf 'resolved\n' > o && rgit add o && rgit commit -qm resolved)
st "$(rv conf)" "parent 1 and parent 2 do not merge cleanly; a resolution goes through prepr" "real git: a conflicted merge resolved by hand refuses (b)"
# R10-FLY-NO-FOOTERS-PUSH-PATHS, real git: the production judge_commits over a
# commit first published on ci-probe/*, so no first-publish scope would see it.
# The trailer is built, so this file states none of its own.
eval "$(sed -n '/^judge_commits() {/,/^}/p' "$SELF")"
J="$W/jc"; TR=$(printf 'fix: x\n\nCo-Authored-%s: Claude <noreply@example.test>' By)
jc() { judge_commits "$J/wt" fix/jc HEAD 2>&1 >/dev/null | grep -c 'co-author-trailer in the message of'; }
jrc() { judge_commits "$J/wt" fix/jc HEAD >/dev/null 2>&1; echo $?; }
throwaway_git_init "$J/origin.git" -q --bare -b main && throwaway_git_clone -q "$J/origin.git" "$J/wt" >/dev/null 2>&1 \
  && (cd "$J/wt" && rgit commit -q --allow-empty -m "$TR" && rgit push -q origin HEAD:main \
      && rgit checkout -q -b jc && rgit commit -q --allow-empty -m "clean: on main" \
      && rgit push -q origin HEAD:refs/heads/ci-probe/jc-clean)
st "$(jc)$(jrc)" 00 "real git: a clean commit first published on ci-probe/*, over a trailer main holds, passes (null control: main is not charged)"
(cd "$J/wt" && rgit commit -q --allow-empty -m "$TR" && rgit push -q origin HEAD:refs/heads/ci-probe/jc && rgit fetch -q origin)
st "$(jc)$(jrc)" 13 "real git: a trailer commit first published on ci-probe/* is refused when the PR carries it"

recase rmoved; : > "$W/rmoved/head-moves"; : > "$W/rmoved/tip-moved"; : > "$W/rmoved/prepr-fails"
run rmoved --recarry o/r "$W/tool-wt" "$BR" "$W/rmoved/body.md"; st $? 1 "REFUSE: HEAD moved after the --recarry verdict judged it (the tip check agrees with the moved HEAD)"
st "$(grep -c 'HEAD moved to 2222222222222222222222222222222222222222 after the verdict judged 1111111111111111111111111111111111111111' "$W/rmoved/err")$(grep -c '^git .*push' "$W/rmoved/log")$(calls rmoved curl)" 100 "naming both shas, and nothing was minted or pushed"

mkcase rbonly
run rbonly --recarry --branch-only o/r "$W/tool-wt" batch/proof-1; st $? 1 "REFUSE: --recarry does not combine with --branch-only"

# --row-only (R10-ROW-ONLY-UPDATE): update_pr.sh's push of the pull request's
# own delivery row onto its live head. The stubbed arms drive the wiring: the
# skip runs the body contract (a stub node) and never prepr; every refusal of
# the skip runs prepr exactly as without the flag. The real-git block after
# them drives the production row_only_verdict.
ROW='- [#7](https://github.com/o/r/pull/7) — **open**, the title'
mkdir -p "$W/tool-wt/tests" && cp "$(dirname -- "$SELF")/../../tests/delivery_status.py" "$(dirname -- "$SELF")/../../tests/layout.py" \
  "$(dirname -- "$SELF")/../../tests/layout.json" "$W/tool-wt/tests/"
cp "$(dirname -- "$SELF")/../audit/seat/delivery_row.sh" "$W/audit/seat/"
cat > "$W/bin/node" <<'STUB'
#!/bin/bash
printf 'node %s\n' "$*" >> "$STUB/log"
printf 'node-cred GITHUB_TOKEN=%s GH_TOKEN=%s\n' "${GITHUB_TOKEN:-}" "${GH_TOKEN:-}" >> "$STUB/log"
[ -f "$STUB/node-fails" ] && { echo "policy_lint: REFUSE stub" >&2; exit 1; }
exit 0
STUB
chmod +x "$W/bin/node"
mkdir -p "$W/tool-wt/tools/audit" && cat > "$W/tool-wt/tools/audit/carry_audit.py" <<'STUB'
import os, sys
open(os.environ["STUB"] + "/log", "a").write("carry_audit " + " ".join(sys.argv[1:]) + "\n")
sys.exit(os.path.exists(os.environ["STUB"] + "/carry-fails"))
STUB
cp "$W/body.md" "$W/rolive.md"
python3 "$W/tool/head_note.py" "$W/rolive.md" "\`$P1_STUB\` an earlier note." >/dev/null
rocase() { # name [live-body-file] -> a --row-only case: one parent, the live head P1, its row added
  mkcase "$1"; cp "$W/rolive.md" "$W/$1/body.md"
  python3 "$W/tool/head_note.py" "$W/$1/body.md" "\`$SHA\` adds this PR's own row." >/dev/null
  python3 -c 'import json, sys
print(json.dumps([{"number": 7, "title": "the title", "head": {"sha": sys.argv[1]}, "body": open(sys.argv[2]).read().rstrip("\n")}]))' \
    "$P1_STUB" "${2:-$W/rolive.md}" > "$W/$1/listing.json"
  printf '%s\n' "$P1_STUB" > "$W/$1/parents"; printf 'A\tdev/programme/delivery/7.md\n' > "$W/$1/namestatus"
  printf '%s\n' "$ROW" > "$W/$1/row"; : > "$W/$1/prepr-fails"
}
rocase ook
run ook --row-only o/r "$W/tool-wt" "$BR" "$W/ook/body.md"; st $? 0 "--row-only: the live head plus one commit adding only its own open row, the live body under one new note: pushed (prepr-fails set)"
st "$(calls ook prepr)$(grep -c '^app_push: ROW-ONLY: prepr SKIPPED: HEAD 11111111 is the live head 55555555 plus one commit adding or editing only dev/programme/delivery/7.md' "$W/ook/out")" 01 "and prepr was skipped, naming the path and why in one line"
st "$(grep -c "^node tools/policy/policy_lint.mjs --pr-body $W/ook/body.md --head $SHA --title the title --paths-file .* --existing-file " "$W/ook/log")" 1 "the body contract ran in its place, pr-contract's command at the head, with the pull request's own title"
st "$(grep -c "^carry_audit check --body $W/ook/body.md$" "$W/ook/log")" 1 "and the carry check pr-contract runs (carry_audit.py check), on the same body"
st "$(grep -c '^curl PATCH repos/o/r/pulls/7$' "$W/ook/log")$(cmp -s "$W/ook/live-body" "$W/ook/body.md" && echo same)" 1same "the open pull request is re-bodied with the body file unchanged: --row-only writes no note of its own"
rorefused() { # name want-reason -- prepr runs once, as without the flag, and passes
  rm -f "$W/$1/prepr-fails"
  run "$1" --row-only o/r "$W/tool-wt" "$BR" "$W/$1/body.md"; st $? 0 "--row-only REFUSES the skip ($1): prepr runs and passes, so it pushes"
  st "$(calls "$1" prepr)$(grep -c "^app_push: ROW-ONLY: prepr RUNS: $2" "$W/$1/out")$(calls "$1" node)" 110 "... prepr ran once, the one line names why ($2), and no row-only check ran"
}
rocase omore; printf 'A\tdev/programme/delivery/7.md\nM\ttools/x.py\n' > "$W/omore/namestatus"
rorefused omore "the head adds or changes more than"
rocase oother; printf 'A\tdev/programme/delivery/8.md\n' > "$W/oother/namestatus"; rorefused oother "the head adds or changes more than"
rocase oedit; printf 'M\tdev/programme/delivery/7.md\n' > "$W/oedit/namestatus"
run oedit --row-only o/r "$W/tool-wt" "$BR" "$W/oedit/body.md"; st $? 0 "--row-only: one commit editing only its own row is pushed with prepr skipped (P123)"
st "$(calls oedit prepr)" 0 "... prepr skipped for the edit"
rocase oeditmore; printf 'M\tdev/programme/delivery/7.md\nA\ty\n' > "$W/oeditmore/namestatus"; rorefused oeditmore "the head adds or changes more than"
rocase otwo; printf '%s\n%s\n' "$P1_STUB" "$P2_STUB" > "$W/otwo/parents"; rorefused otwo "HEAD has 2 parent(s), not one commit on the live head"
rocase olive "$W/body.md"; printf '%s\n' "$OTHER" > "$W/olive/parents"; rorefused olive "parent 1 22222222 is not the live pull-request head 55555555"
rocase orow; printf -- '- [#8](https://github.com/o/r/pull/8) — **open**, t\n' > "$W/orow/row"; rorefused orow "dev/programme/delivery/7.md is not one open row anchored on #7"
rocase obody "$W/edited.md"; rorefused obody "the body file is not the live pull-request body under one new"
mkcase onone; cp "$W/body.md" "$W/onone/body.md"; rorefused onone "no open pull request whose live head reads back"
rocase ofail; : > "$W/ofail/node-fails"
run ofail --row-only o/r "$W/tool-wt" "$BR" "$W/ofail/body.md"; st $? 1 "--row-only: a body the contract refuses refuses, though prepr was skipped"
st "$(calls ofail prepr)$(grep -c '^git .*push' "$W/ofail/log")$(calls ofail curl)" 000 "and nothing was minted or pushed"
rocase ocarry; : > "$W/ocarry/carry-fails"
run ocarry --row-only o/r "$W/tool-wt" "$BR" "$W/ocarry/body.md"; st $? 1 "--row-only: a body whose finding names no destination refuses (carry_audit.py), though the contract passed"
st "$(calls ocarry prepr)$(grep -c '^git .*push' "$W/ocarry/log")$(calls ocarry curl)" 000 "and nothing was minted or pushed"
# prepr step 7c reads the ancestry reds with gh_credential's token; the contract's
# red-history walk reads the same check runs, but only from GITHUB_TOKEN/GH_TOKEN.
rocase ocred; : > "$W/ocred/gh-store"
(unset GITHUB_TOKEN GH_TOKEN; run ocred --row-only o/r "$W/tool-wt" "$BR" "$W/ocred/body.md"); st $? 0 "--row-only, no token in the environment, one in gh's store: pushed"
st "$(grep -c '^node-cred GITHUB_TOKEN= GH_TOKEN=gho_GHSTORE_stub$' "$W/ocred/log")$(calls ocred 'gh auth token')" 11 "the contract was handed gh's stored token, so its red-history walk reads the ancestry reds prepr's 7c reads"
rocase oenvcred; : > "$W/oenvcred/gh-store"
(unset GH_TOKEN; export GITHUB_TOKEN=ghs_ENV_stub; run oenvcred --row-only o/r "$W/tool-wt" "$BR" "$W/oenvcred/body.md"); st $? 0 "--row-only, GITHUB_TOKEN set: pushed"
st "$(grep -c '^node-cred GITHUB_TOKEN=ghs_ENV_stub GH_TOKEN=ghs_ENV_stub$' "$W/oenvcred/log")$(calls oenvcred 'gh auth token')" 10 "null control: an environment token is the one handed on, and gh's store is not read"
rocase oclosed; printf -- '- [#7](https://github.com/o/r/pull/7) — **merged**, the title\n' > "$W/oclosed/row"
rorefused oclosed "dev/programme/delivery/7.md is not one open row anchored on #7"
rocase omulti; printf '%s\n- [#9](https://github.com/o/r/pull/9) — **open**, t\n' "$ROW" > "$W/omulti/row"
rorefused omulti "dev/programme/delivery/7.md is not one open row anchored on #7"
rocase romoved; : > "$W/romoved/head-moves"; : > "$W/romoved/tip-moved"; : > "$W/romoved/prepr-fails"
run romoved --row-only o/r "$W/tool-wt" "$BR" "$W/romoved/body.md"; st $? 1 "REFUSE: HEAD moved after the --row-only verdict judged it (the tip check agrees with the moved HEAD)"
st "$(grep -c -- '--row-only: HEAD moved to 2222222222222222222222222222222222222222 after the verdict judged 1111111111111111111111111111111111111111' "$W/romoved/err")$(grep -c '^git .*push' "$W/romoved/log")$(calls romoved curl)" 100 "naming both shas, and nothing was minted or pushed"
mkcase orecarry
run orecarry --recarry --row-only o/r "$W/tool-wt" "$BR" "$W/body.md"; st $? 1 "REFUSE: --recarry does not combine with --row-only"
st "$(wc -l < "$W/orecarry/log" | tr -d ' ')" 0 "before any call"
# The production row_only_verdict, extracted from this file, against REAL git:
# a fix branch (the live head) and the row commit update_pr.sh's ensure_row
# writes on it, then each perturbation of that commit. The null control of the
# skip is the same commit with one more file.
Q="$W/rreal"; mkdir -p "$Q"
eval "$(sed -n '/^row_only_verdict() {/,/^}/p' "$SELF")"
. "$(dirname -- "$SELF")/../audit/seat/delivery_row.sh"
printf '## Head\n\n`live`\n\n## Figures\n\nf\n' > "$W/qlive.md"
qv() { # <live ref> -> the verdict's line for HEAD in $Q/wt; rc as the verdict's
  local live; live=$(git -C "$Q/wt" rev-parse "$1")
  cp "$W/qlive.md" "$W/qbody.md"; python3 "$(dirname -- "$SELF")/head_note.py" "$W/qbody.md" "\`$(git -C "$Q/wt" rev-parse HEAD)\` adds the row." >/dev/null
  row_only_verdict "$Q/wt" "$(python3 -c 'import json, sys
print(json.dumps([{"number": 7, "title": "t", "head": {"sha": sys.argv[1]}, "body": open(sys.argv[2]).read()}]))' "$live" "$W/qlive.md")" "$W/qbody.md"; }
throwaway_git_init "$Q/wt" -q -b main && (cd "$Q/wt" && mkdir tests && cp "$W/tool-wt/tests/"*.py "$W/tool-wt/tests/layout.json" tests/ \
  && printf 'x\n' > x && rgit add -A && rgit commit -qm base && rgit checkout -q -b fix && printf 'f\n' > f && rgit add f && rgit commit -qm fix && rgit tag live)
reset_q() { (cd "$Q/wt" && rgit reset -q --hard live && rgit clean -qfdx); }
reset_q; (cd "$Q/wt" && ensure_row . 7 "$(row_line 7 o/r t)" >/dev/null)
st "$(qv live >/dev/null; echo $?)" 0 "real git: ensure_row's own row commit on the live head skips prepr"
(cd "$Q/wt" && printf 'y\n' > y && rgit add y && rgit commit -q --amend --no-edit)
st "$(qv live)" "the head adds or changes more than this pull request's own row dev/programme/delivery/7.md (git diff --name-status: A dev/programme/delivery/7.md; A y)" "real git: the same commit with one more file runs prepr (null control)"
reset_q; (cd "$Q/wt" && ensure_row . 8 "$(row_line 8 o/r t)" >/dev/null)
st "$(qv live)" "the head adds or changes more than this pull request's own row dev/programme/delivery/7.md (git diff --name-status: A dev/programme/delivery/8.md)" "real git: another pull request's row runs prepr"
reset_q; (cd "$Q/wt" && ensure_row . 7 "$(row_line 7 o/r t)" >/dev/null && rgit tag -f live2 && row_line 7 o/r u > dev/programme/delivery/7.md && rgit commit -qam edit)
st "$(qv live2 >/dev/null; echo $?)" 0 "real git: commit_row's edit of a row the live head carries skips prepr (P123)"
(cd "$Q/wt" && printf 'y\n' > y && rgit add y && rgit commit -q --amend --no-edit)
st "$(qv live2)" "the head adds or changes more than this pull request's own row dev/programme/delivery/7.md (git diff --name-status: M dev/programme/delivery/7.md; A y)" "real git: the same edit with one more file runs prepr"
reset_q; (cd "$Q/wt" && rgit merge -q --no-edit main && ensure_row . 7 "$(row_line 7 o/r t)" >/dev/null)
st "$(qv live >/dev/null; echo $?)" 0 "real git: an up-to-date main merge (no commit) then the row skips prepr"
reset_q; (cd "$Q/wt" && rgit commit -q --allow-empty -m empty && ensure_row . 7 "$(row_line 7 o/r t)" >/dev/null)
st "$(qv live)" "parent 1 $(git -C "$Q/wt" rev-parse --short=8 HEAD~1) is not the live pull-request head $(git -C "$Q/wt" rev-parse --short=8 live)" "real git: the row on a commit past the live head runs prepr, though the tree diff is the row alone"
reset_q; (cd "$Q/wt" && ensure_row . 7 "$(row_line 7 o/r t | sed 's/[*][*]open[*][*]/**merged**/')" >/dev/null)
st "$(qv live)" "dev/programme/delivery/7.md is not one open row anchored on #7 (tests/delivery_status.py's anchored)" "real git: a row anchored on #7 that is not open runs prepr"
reset_q; (cd "$Q/wt" && ensure_row . 7 "$(row_line 7 o/r t)" >/dev/null && printf 'more\n' >> dev/programme/delivery/7.md && rgit commit -q -a --amend --no-edit)
st "$(qv live)" "dev/programme/delivery/7.md is not one open row anchored on #7 (tests/delivery_status.py's anchored)" "real git: a row file of two lines, the first the open row anchored on #7, runs prepr"
reset_q; (cd "$Q/wt" && ensure_row . 7 '- row' >/dev/null)
st "$(qv live)" "dev/programme/delivery/7.md is not one open row anchored on #7 (tests/delivery_status.py's anchored)" "real git: a row file that anchors nobody runs prepr"
reset_q; (cd "$Q/wt" && ensure_row . 7 "$(row_line 7 o/r t)" >/dev/null)
st "$(cp "$W/qlive.md" "$W/qbody.md"; row_only_verdict "$Q/wt" "$(python3 -c 'import json, sys
print(json.dumps([{"number": 7, "title": "t", "head": {"sha": sys.argv[1]}, "body": "## Head\n\nx\n"}]))' "$(git -C "$Q/wt" rev-parse live)")" "$W/qbody.md")" \
  "the body file is not the live pull-request body under one new \`## Head\` note" "real git: a body that is not the live one under one new note runs prepr"
# R10-FLY-ROWONLY-BASE: the production row_only_checks, extracted from this
# file, with the REAL contract (policy_lint.mjs --pr-body and its
# budget_raise_gate.py) on a throwaway repo whose branch moves a cap in
# tests/structure_budgets.json, as every ratchet pull request's does. Without
# `--base` the contract refuses any budget path as "was not read" (#2912,
# #2913), so a lowered cap must pass and a raised one stay refused as a raise.
eval "$(sed -n '/^row_only_checks() {/,/^}/p' "$SELF")"
Z="$W/rbase"
throwaway_git_init "$Z/wt" -q -b main && (cd "$Z/wt" && mkdir -p tests tools/audit && cp -R "$(dirname -- "$SELF")/../policy" tools/ \
  && cp "$W/tool-wt/tests/layout.py" "$W/tool-wt/tests/layout.json" "$(dirname -- "$SELF")/../../tests/structure_budgets.json" tests/ \
  && cp "$W/tool-wt/tools/audit/carry_audit.py" tools/audit/ && rgit add -A && rgit commit -qm base && rgit update-ref refs/remotes/origin/main HEAD)
zcap() { # max_cc delta -> rc and the contract's output of row_only_checks on a branch moving that cap
  (cd "$Z/wt" && rgit checkout -q -B fix origin/main && python3 -c 'import json, sys
p = "tests/structure_budgets.json"; d = json.load(open(p)); d["max_cc"] += int(sys.argv[1]); open(p, "w").write(json.dumps(d, indent=2) + "\n")' "$1" \
    && rgit commit -qam cap)
  sed -e "s/^\`0\{40\}\`$/\`$(git -C "$Z/wt" rev-parse HEAD)\`/" -e '/^## Forward-carry$/,/^## /s#^`.*`$#`tests/layout.py`#' \
    "$(dirname -- "$SELF")/../policy/fixtures/policy-rot/prepr/good.md" > "$Z/body.md"
  STUB=$Z GH_TOKEN=stub-no-network row_only_checks "$Z/wt" "$Z/body.md" "$(git -C "$Z/wt" rev-parse HEAD)" t > "$Z/out" 2>&1; echo "rc=$?"
}
st "$(zcap -1)$(grep -c 'was not read' "$Z/out")" rc=00 "real contract: a row-only push onto a pull request that lowers a budget cap passes (it was refused as \"was not read\": no --base)"
st "$(zcap 1)$(grep -c 'budget_raise_gate.py refuses this body' "$Z/out")$(grep -c 'was not read' "$Z/out")" rc=110 "null control: one that raises the cap is still refused, as a raise owing \`## Raise justification\`"

# R10-RECARRY-HEAD: each recarry's note names its head under the `## Head`
# HEADING, read by the reader pr-contract runs (policy_lint.mjs --pr-body).
# #2400's prose quoted `## Head` above the heading, and both its recarries
# (edc4484, fd0f5d9) noted there instead. Each recarry is a case in its own
# directory, so the stubs read its own head.sha; the second recarry's listing
# and body are the body the first PATCHed, as the train reads them.
hnamed() { # body sha -> named when pr-contract's `## Head` check names it
  node "$(dirname -- "$SELF")/../policy/policy_lint.mjs" --pr-body "$1" --head "$2" 2>&1 \
    | grep -c '`## Head` does not name' | sed 's/^0$/named/;s/^[1-9][0-9]*$/unnamed/'; }
H1=aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa H2=bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb
{ printf 'Round 2: update_pr.sh takes its output to word the `## Head` note.\n\n'; cat "$W/body.md"; } > "$W/quoted.md"
recarry_at() { # dir head body -> one --recarry of <body> at <head>, live head P1
  mkdir -p "$W/$1"; cp "$W/prjson.py" "$W/$1/../prjson.py"; printf '%s\n' "$2" > "$W/$1/../head.sha"
  mkcase "$1"; cp "$3" "$W/$1/body.md"
  python3 -c 'import json, sys
print(json.dumps([{"number": 7, "head": {"sha": sys.argv[1]}, "body": open(sys.argv[2]).read().rstrip("\n")}]))' \
    "$P1_STUB" "$3" > "$W/$1/listing.json"
  run "$1" --recarry o/r "$W/tool-wt" "$BR" "$W/$1/body.md"
}
recarry_at dq1/c "$H1" "$W/quoted.md"; st $? 0 "a recarry of a body whose prose quotes \`## Head\` pushes"
recarry_at dq2/c "$H2" "$W/dq1/c/live-body"; st $? 0 "and a second recarry of the body the first PATCHed pushes"
st "$(hnamed "$W/dq2/c/live-body" "$H2")$(hnamed "$W/dq2/c/live-body" "$H1")" namednamed "double recarry: \`## Head\` names the second recarry's head, and still the first's"
st "$(hnamed "$W/dq1/c/live-body" "$H1")" named "a single recarry of the same body: \`## Head\` names its head (the defect is every recarry's, not the second's)"
st "$(head -1 "$W/dq2/c/live-body")" 'Round 2: update_pr.sh takes its output to word the `## Head` note.' "and the prose above the heading is untouched"
recarry_at dp1/c "$H1" "$W/body.md"; st "$?$(hnamed "$W/dp1/c/live-body" "$H1")$(hnamed "$W/dp1/c/live-body" "$SHA")" 0namednamed \
  "(null control: a single recarry of a body with no prose \`## Head\` names its head, and the body's own)"
printf 'only prose quotes `## Head`\n' > "$W/nohead.md"
recarry_at dn1/c "$H1" "$W/nohead.md"; st "$?$(grep -c 'head_note: REFUSE: .*no `## Head` heading' "$W/dn1/c/err")$(grep -c '^git .*push' "$W/dn1/c/log")$(calls dn1/c curl)" 1100 \
  "REFUSE: a body with no \`## Head\` heading, only prose quoting it: nothing was minted or pushed"
st "$(python3 "$W/tool/head_note.py" --self-test | grep -c '^head_note self-test: [1-9][0-9]* checks, 0 failed$')" 1 "head_note.py's own arms: fence, \`### Head\`, CRLF, end of body, no heading"

# R9-RC-RECARRY-READBACK: the read-back is BOUNDED and has THREE outcomes, so a
# push GitHub has not yet indexed is told from a refused one. The perturbations
# are the real shape: a first read that answers the OLD head and a later one the
# pushed head; a head that never becomes visible; and a read that cannot run.
# The clean paths (rok above, and ok/prexist before it) are the null controls --
# they confirm on the FIRST read and print no settle.
# (a) the race settles: read 1 answers the OLD head, read 2 the pushed head.
mkcase rrace; : > "$W/rrace/read-race"
APP_PUSH_READBACK_TRIES=3 APP_PUSH_READBACK_SLEEP=1 run rrace o/r "$W/tool-wt" "$BR" "$W/body.md"
st $? 0 "read-back race: the push confirms once the head becomes visible, so it succeeds"
st "$(grep -c '^app_push: PUSHED ' "$W/rrace/out")" 1 "and prints the read-back success line"
st "$(cat "$W/rrace/get-n" 2>/dev/null)" 2 "at the SECOND read (the first answered the old head)"
st "$(settles rrace)" 1 "with the settle it spent printed, so the budget is visible"
st "$(grep -c 'sleeping 1s' "$W/rrace/out")" 1 "naming the injected delay"
st "$(calls rrace 'curl DELETE installation/token')$(leftover rrace)$(leaks rrace)" 100 "the token is revoked, the private directory gone, nothing leaked"
# (b) pushed and NOT visible within the budget: every read answers the old head.
mkcase rnotvis; : > "$W/rnotvis/read-stale"
APP_PUSH_READBACK_TRIES=3 APP_PUSH_READBACK_SLEEP=1 run rnotvis o/r "$W/tool-wt" "$BR" "$W/body.md"
st $? 1 "read-back never visible: it refuses"
st "$(grep -c 'pushed and not visible within the budget' "$W/rnotvis/err")" 1 "with its OWN wording, so a race is told from a wedge"
st "$(grep -c 'the read was refused' "$W/rnotvis/err")" 0 "and it is NOT reported as a refused read"
st "$(grep -c '^app_push: PUSHED ' "$W/rnotvis/out")" 0 "and no success line"
st "$(cat "$W/rnotvis/get-n" 2>/dev/null)$(settles rnotvis)" 32 "after the whole budget of reads and settles"
st "$(grep -c 'sleeping 1s' "$W/rnotvis/out")$(grep -c 'sleeping 3s' "$W/rnotvis/out")" 11 "and the settles GROW: 1s then 3s (the exponential 5s/15s/45s shape at the injected scale)"
st "$(grep -c 'over ~4s' "$W/rnotvis/err")" 1 "and the refusal names the real settle total, the geometric sum"
st "$(calls rnotvis 'curl DELETE installation/token')$(leftover rnotvis)$(leaks rnotvis)" 100 "the token is revoked, the private directory gone, nothing leaked"
# (c) refused: the read cannot be performed at all (the API refuses it).
mkcase rrefused; : > "$W/rrefused/refuse-get"
APP_PUSH_READBACK_TRIES=2 APP_PUSH_READBACK_SLEEP=1 run rrefused o/r "$W/tool-wt" "$BR" "$W/body.md"
st $? 1 "read-back refused: it exits non-zero"
st "$(grep -c 'the read was refused' "$W/rrefused/err")" 1 "with the refused wording, distinct from the not-visible one"
st "$(grep -c 'pushed and not visible' "$W/rrefused/err")" 0 "and it is NOT reported as a race"
st "$(grep -c '^app_push: PUSHED ' "$W/rrefused/out")" 0 "and no success line"
st "$(settles rrefused)$(calls rrefused 'curl DELETE installation/token')" 11 "the budget spent one settle and the token was revoked"

# R9-TRANSPORT-RETRY (2026-10-12): the read-back retries TRANSPORT failures
# with an exponential backoff and NEVER retries a MISMATCH. Measured class:
# a transient 502 on the read-back refused a landed push and stopped the train
# (two stops, ~90s recovery each, ~1h20m). The arms:
# (a) a 502 on the FIRST read, then the pushed pull request: the transport
#     retry fires and the push confirms -- no refusal, no relaunch.
mkcase rbackoff; : > "$W/rbackoff/fail-get-first"
APP_PUSH_READBACK_TRIES=3 APP_PUSH_READBACK_SLEEP=1 run rbackoff o/r "$W/tool-wt" "$BR" "$W/body.md"
st $? 0 "read-back transport failure (a 502 on the first read): retried with backoff and confirmed"
st "$(grep -c '^app_push: PUSHED ' "$W/rbackoff/out")" 1 "and prints the read-back success line"
st "$(cat "$W/rbackoff/get-n" 2>/dev/null)" 2 "at the SECOND read (the first answered 502)"
st "$(grep -c '^app_push: read-back 1/3: the read could not be performed (curl-exit-22); sleeping 1s' "$W/rbackoff/out")" 1 "naming the transport detail and the first backoff step"
st "$(grep -c 'sleeping 3s' "$W/rbackoff/out")" 0 "and no second settle: read 2 confirmed"
st "$(calls rbackoff 'curl DELETE installation/token')$(leftover rbackoff)$(leaks rbackoff)" 100 "the token is revoked, the private directory gone, nothing leaked"
# (b) transport retries EXHAUSTED keeps the existing refusal wording, so a
#     transient is still told from a wedge -- that is the rrefused arm above,
#     driven through the same transport branch (`error`), unchanged.
# (c) a MISMATCH never retries, whatever the attempt: the safety property.
st "$(cat "$W/mangle/get-n" 2>/dev/null)$(settles mangle)" 10 "a body mismatch refuses on the FIRST read: zero retries, zero settles"
mkcase rclosed; : > "$W/rclosed/closed-pr"
APP_PUSH_READBACK_TRIES=3 APP_PUSH_READBACK_SLEEP=1 run rclosed o/r "$W/tool-wt" "$BR" "$W/body.md"
st $? 1 "a completed read answering state=closed refuses at once (a mismatch, never retried)"
st "$(grep -c 'the read was refused (the read answered state=closed)' "$W/rclosed/err")" 1 "naming the state the read answered"
st "$(cat "$W/rclosed/get-n" 2>/dev/null)$(settles rclosed)" 10 "zero retries, zero settles: one read, no sleeping"
st "$(grep -c '^app_push: PUSHED ' "$W/rclosed/out")" 0 "and no success line"
# the budget itself: 4 reads = the first read plus 3 retries, settling 5s/15s/45s.
st "$(grep -c '^RB_TRIES=${APP_PUSH_READBACK_TRIES:-4}$' "$SELF")$(grep -c '^RB_SLEEP=${APP_PUSH_READBACK_SLEEP:-5}$' "$SELF")" 11 "the default budget is a first read plus 3 retries, settling 5s/15s/45s (~65s of settles)"

# --reuse (P386), through the stubs: the stub origin holds no handoff-body ref,
# so no receipt, and the full prepr runs (fixture arm (b), end to end); and the
# flag combines with no other verdict's.
mkcase unorcpt
run unorcpt --reuse o/r "$W/tool-wt" "$BR" "$W/body.md"; st $? 0 "--reuse with no receipt on origin pushes after the full prepr"
st "$(calls unorcpt 'prepr ')$(grep -c '^prepr PREPR_SKIP_CODE=' "$W/unorcpt/log")" 10 "and that prepr ran once, with no PREPR_SKIP_CODE: the fail-closed arm (b)"
st "$(grep -c '^app_push: REUSE: full prepr RUNS: origin holds no handoff-body/stub-x, so no receipt$' "$W/unorcpt/out")" 1 "one REUSE line names the full path and why"
mkcase ucombo
run ucombo --row-only --reuse o/r "$W/tool-wt" "$BR" "$W/body.md"; st $? 1 "REFUSE: --reuse with --row-only"
st "$(wc -l < "$W/ucombo/log" | tr -d ' ')" 0 "before any prepr, gh, git, openssl or curl call"

# --reuse, real git: the production reuse_verdict, extracted from this file, over
# a bare origin whose handoff-body/t carries prepr's receipt as body_push.sh
# writes it. The ruling's fixture arms (a), (b), (c) and (f) are the verdict's;
# (d) and (e) are prepr.sh's merged_steps, in its own self-test.
eval "$(sed -n '/^reuse_verdict() {/,/^}/p' "$SELF")"
. "$(dirname -- "$SELF")/../audit/seat/delivery_row.sh" || { echo "FAIL delivery_row.sh did not load"; exit 1; }
U="$W/reuse"; mkdir -p "$U"
throwaway_git_init "$U/origin.git" -q --bare -b main && throwaway_git_clone -q "$U/origin.git" "$U/wt" >/dev/null 2>&1 \
  && (cd "$U/wt" && printf 'a\n' > a && rgit add a && rgit commit -qm base && rgit tag B && rgit push -q origin HEAD:main \
      && rgit checkout -q -b fix/t && printf 'code\n' > c && printf 'a2\n' > a && rgit add c a && rgit commit -qm code && rgit tag C \
      && rgit checkout -q main && printf 'm\n' > m && rgit add m && rgit commit -qm main2 && rgit push -q origin main \
      && rgit checkout -q fix/t && rgit merge -q --no-edit origin/main)
uc=$(git -C "$U/wt" rev-parse C); ut=$(git -C "$U/wt" rev-parse 'C^{tree}')
ubody() { # [trailer line] -> handoff-body/t on origin, one commit carrying it
  local m; m=$(printf 'body: t\n\nCode: %s%s' "$uc" "${1:+$(printf '\n%s' "$1")}")
  rgit -C "$U/wt" push -q -f origin "$(git -C "$U/wt" commit-tree "$(git -C "$U/wt" mktree </dev/null)" -m "$m"):refs/heads/handoff-body/t"
}
ulist() { python3 -c 'import json, sys; print(json.dumps([{"number": 7, "title": "t", "head": {"sha": sys.argv[1]}, "body": "b"}]))' "$1"; }
ubody "Prepr: $uc $ut"
reuse_verdict "$U/wt" "[]" fix/t > "$U/why"; st "$?$RV_C" "0$uc" "real git (a): an open whose head is the receipted code merged cleanly with main reuses the receipt, RV_C the code ($(cat "$U/why"))"
(cd "$U/wt" && mkdir -p "$ROW_DIR" && printf '| #7 |\n' > "$ROW_DIR/7.md" && rgit add "$ROW_DIR/7.md" && rgit commit -qm row)
st "$(reuse_verdict "$U/wt" "$(ulist "$uc")" fix/t >/dev/null; echo $?)" 0 "real git (a): an update to that live head, merged with main, plus its own row, reuses it"
(cd "$U/wt" && printf 'x\n' > x && rgit add x && rgit commit -qm extra)
st "$(reuse_verdict "$U/wt" "$(ulist "$uc")" fix/t | grep -c 'is not the clean merge of code')" 1 "real git: one more file past the row runs the full prepr"
(cd "$U/wt" && rgit reset -q --hard HEAD~2)
# (e) alone: two commits past the clean merge that net to no tree change, so the
# tree check passes and only the commit count sees subjects nothing checked
# (fix review of #3221, plant F9); the head reset under them reuses again.
(cd "$U/wt" && printf 'x\n' > tx && rgit add tx && rgit commit -qm "neutral one" && rgit rm -q tx && rgit commit -qm "neutral two")
st "$(reuse_verdict "$U/wt" "[]" fix/t | grep -c "^HEAD carries 2 commit(s) beyond code ${uc:0:8}, the live head and main, not only this pull request's own row$")" 1 "real git (e): two tree-neutral commits past the clean merge run the full prepr"
(cd "$U/wt" && rgit reset -q --hard HEAD~2)
st "$(reuse_verdict "$U/wt" "[]" fix/t >/dev/null; echo $?)" 0 "real git: the clean merge without them reuses (the (e) arm's null control)"
ubody ""
st "$(reuse_verdict "$U/wt" "[]" fix/t | grep -c "carries no one .Prepr: <sha> <tree>. trailer, so no receipt$")" 1 "real git (b): a body with no receipt runs the full prepr (null control)"
ubody "Prepr: $(git -C "$U/wt" rev-parse B) $(git -C "$U/wt" rev-parse 'B^{tree}')"
st "$(reuse_verdict "$U/wt" "[]" fix/t | grep -c 'is not the clean merge of code')" 1 "real git (b): a receipt naming another sha, an ancestor whose own tree matches, runs the full prepr"
rgit -C "$U/wt" push -q origin :refs/heads/handoff-body/t
st "$(reuse_verdict "$U/wt" "[]" fix/t)" "origin holds no handoff-body/t, so no receipt" "real git (b): no handoff-body ref runs the full prepr"
ubody "Prepr: $uc $(git -C "$U/wt" rev-parse 'B^{tree}')"
st "$(reuse_verdict "$U/wt" "[]" fix/t)" "the receipt's tree $(git -C "$U/wt" rev-parse --short=8 'B^{tree}') is not code ${uc:0:8}'s tree, so the run it records was not over this code" "real git (f): a tree differing from the trailer's runs the full prepr"
ubody "Prepr: $uc $ut"
st "$(reuse_verdict "$U/wt" "[]" fix/t >/dev/null; echo $?)" 0 "real git: the same receipt restored reuses again (the (f) arm's null control)"
st "$(reuse_verdict "$U/wt" "[]" fix/t-pr >/dev/null; echo $?)" 0 "real git: open_pr.sh's fix/<topic>-pr branch finds handoff-body/<topic>"
ubody "$(printf 'Prepr: %s %s\nPrepr: %s %s' "$uc" "$ut" "$uc" "$ut")"
st "$(reuse_verdict "$U/wt" "[]" fix/t | grep -c "carries no one .Prepr: <sha> <tree>. trailer, so no receipt$")" 1 "real git (a): two Prepr: trailers, though each is the receipt, run the full prepr"
ubody "Prepr: $uc $ut"
(cd "$U/wt" && rgit checkout -q main && printf 'a3\n' > a && rgit add a && rgit commit -qm conflicting && rgit push -q origin main \
  && rgit checkout -q fix/t && rgit reset -q --hard C && rgit merge -q --no-edit origin/main; printf 'resolved\n' > a && rgit add a && rgit commit -qm resolved)
st "$(reuse_verdict "$U/wt" "[]" fix/t)" "code ${uc:0:8} does not merge cleanly with $(git -C "$U/wt" rev-parse --short=8 origin/main); a resolution goes through the full prepr" "real git (c): a conflict resolved in the merge runs the full prepr"
# (c)'s first-parent arm: HEAD holds a side commit main merged, not main's own
# first-parent history; the earlier reusing rows are its null control.
(cd "$U/wt" && rgit checkout -q -b side origin/main~1 && printf 'sd\n' > sd && rgit add sd && rgit commit -qm side \
  && rgit checkout -q main && rgit reset -q --hard origin/main && rgit merge -q --no-ff --no-edit side && rgit push -q origin main \
  && rgit checkout -q fix/t && rgit reset -q --hard C && rgit merge -q --no-edit side)
st "$(reuse_verdict "$U/wt" "[]" fix/t | grep -c "^the main HEAD holds, $(git -C "$U/wt" rev-parse --short=8 side), is not on the freshly fetched origin/main's first-parent chain$")" 1 "real git (c): HEAD holding a main commit off main's first-parent chain runs the full prepr"

# --reuse wiring past a reusing verdict: a copy whose reuse_verdict is replaced by
# one that reuses, so prepr runs under PREPR_SKIP_CODE and row_only_checks follow it.
sed '/^reuse_verdict() {/,/^}/c\
function reuse_verdict { RV_HEAD=$(git -C "$1" rev-parse HEAD); RV_C=$RV_HEAD; RV_TITLE=""; RV_WHY="stub reuse"; echo "$RV_WHY"; }' "$SELF" > "$W/tool/app_push_reuse.sh"
rucase() { mkcase "$1"; cp "$W/body.md" "$W/$1/body.md"; ( export STUB="$W/$1" PATH="$W/bin:$PATH" TMPDIR="$W/$1/tmp" HPO_IDENTITY_DIR="$W/id"
  bash "$W/tool/app_push_reuse.sh" --reuse o/r "$W/tool-wt" "$BR" "$W/$1/body.md" > "$W/$1/out" 2> "$W/$1/err" ); }
rucase ureused; st $? 0 "--reuse, the verdict reusing: pushed"
st "$(grep -c "^prepr PREPR_SKIP_CODE=$SHA " "$W/ureused/log")$(grep -c '^node tools/policy/policy_lint.mjs --pr-body ' "$W/ureused/log")$(grep -c '^carry_audit check --body ' "$W/ureused/log")" 111 "and prepr ran under PREPR_SKIP_CODE, then the body contract and the carry check"
mkcase ufail; : > "$W/ufail/node-fails"; cp "$W/body.md" "$W/ufail/body.md"
( export STUB="$W/ufail" PATH="$W/bin:$PATH" TMPDIR="$W/ufail/tmp" HPO_IDENTITY_DIR="$W/id"
  bash "$W/tool/app_push_reuse.sh" --reuse o/r "$W/tool-wt" "$BR" "$W/ufail/body.md" > "$W/ufail/out" 2> "$W/ufail/err" ); st $? 1 "--reuse, the verdict reusing: a body the contract refuses refuses after the reduced prepr"
st "$(grep -c '^git .*push' "$W/ufail/log")$(calls ufail curl)" 00 "and nothing was minted or pushed"

# app_mint.sh's MINT_ID (.github/workflows/selftest-absorb.yml mints the approver
# App with it): the id names the identity files read, and the default is the
# author App. Both Apps' files sit in one directory with different ids, so a
# mint that ignored MINT_ID reads the author's.
mkdir -p "$W/twoapps"; cp "$W/id/hpo-author.appid.txt" "$W/id/hpo-author.pem" "$W/twoapps/"
printf '515151\n' > "$W/twoapps/hpo-approver.appid.txt"; cp "$W/id/hpo-author.pem" "$W/twoapps/hpo-approver.pem"
mintid() { ( die() { echo "die $*"; exit 1; }; . "$W/tool/app_mint.sh"; HPO_IDENTITY_DIR="$W/twoapps" MINT_ID="$1" mint_identity
  echo "$MINT_APPID ${MINT_KEY#"$W/twoapps/"}" ); }
st "$(mintid hpo-approver)" "515151 hpo-approver.pem" "app_mint.sh: MINT_ID=hpo-approver reads hpo-approver.{appid.txt,pem}, not the author's"
st "$(mintid '')" "424242 hpo-author.pem" "(null control: no MINT_ID reads hpo-author.{appid.txt,pem})"

echo "app_push self-test: $N checks, $FAILS failed"
[ "$FAILS" -eq 0 ]
