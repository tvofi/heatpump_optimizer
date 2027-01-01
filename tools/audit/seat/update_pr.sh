#!/bin/bash
# update_pr.sh <branch> <code-sha|-> <body-file> [issues...]: bring the PR branch to: its current
# head + code-sha (merge) + origin/main. origin/main is merged only when the PR is DIRTY or `git
# merge-tree --write-tree origin/main HEAD` conflicts (ruling R4). Then prefix ## Head with what
# happened and push as hpo-author. Prints HEAD. Uses a private worktree
# $HPO_STATE_DIR/pr/upd-<branch> (default ~/.local/state/hpo); PATH as open_pr.sh's.
# A head without the PR's own delivery row gains it (delivery_row.sh's ensure_row, open_pr.sh's
# commit): open_pr.sh writes it only after its first push, so a refused second push left a PR with
# none (#2390, #2391). The PR number is read from GitHub for the branch, or PR_N overrides it.
# Checks as open_pr.sh's (pr_args.sh), before anything runs: a code sha other than `-` must be
# 40-hex and inside origin/handoff/<topic>, the topic being HANDOFF_TOPIC, else the branch less
# `fix/` and then less `-pr` (the first that origin holds). The body is a file here, so a missing
# handoff-body/<topic> is no refusal; its tip is what names a body sha as one.
# One run per branch, open_pr.sh's included (pr_args.sh's pr_branch_lock): a second run while one holds
# the branch's lock ($WT.lock) exits 75, BUSY, having changed nothing (cloud_relay.sh retries it on
# its next pass). So does a branch checked out in a worktree that is not this run's, or a worktree of
# it holding unpushed commits (pr_busy:
# a live train's worktree is not a permanent refusal); no other stop exits 75. A stopped
# (TERM/INT/HUP, to the run or its whole group) run reaps its push's whole tree and ends
# (pr_args.sh's pr_exit_trap); the lock is freed only once that push has ended, a SIGKILLed run's too (pr_push_hold).
# The lock's holder leaves $WT detached once that push has ended, not holding the branch, a SIGKILLed
# run's too; a merge the run left stopped on a conflict is aborted first.
# A head that is exactly the live head plus one commit asks app_push.sh for --row-only
# (R10-ROW-ONLY-UPDATE). app_push.sh's own verdict replaces the full prepr with the body contract.
# It does so when the push is exactly this PR's row added onto its live head under the body plus
# this run's note, and runs prepr otherwise. Its `app_push: ROW-ONLY:` line, naming which and why,
# is printed here. A head that merges new code, or main, asks for --reuse instead. Both push calls
# default to scoped prepr (PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1) unless PREPR_FULL='<reason>'
# is set. Merges pass --no-ff so a fast-forward of a non-tvofi commit stays authored by tvofi.
# BODY-ONLY (R10-FLOW-BODY-ONLY): the merges and the row may leave the head exactly the live head
# (the code sha already in it, or `-`; main clean; the row present). Then nothing is pushed.
# body_patch.sh runs the body contract at that head from this run's worktree and PATCHes the body,
# and `update_pr: BODY-ONLY:` says so. With `-`, a handoff/<topic> tip the head lacks refuses
# (pass it as the code sha); HPO_UPDATE_BODY_ONLY=1 (the relay's) refuses any run that would move the
# head, pushing nothing. pr-contract re-runs on the `edited` event. HPO_BODY_PATCH replaces
# body_patch.sh (the self-test's stub).
# CONFLICT (R11-RELAY-UPDATE-CONFLICT): a merge of the code head or of origin/main stopped on conflicting paths is
# aborted and exits 76 (pr_args.sh's merge_or_conflict, PR_CONFLICT_RC). It prints `update_pr:
# CONFLICT main=<sha> merging <what>: <paths>`. That is a fixer's reconcile, which cloud_relay.sh
# does not rerun until the handoff, its body or main moves.
#
# --self-test runs delivery_row.sh's self-test, then pr_args.sh's, under pr_args.sh's self-test bound.
. "$(dirname -- "$0")/delivery_row.sh"; . "$(dirname -- "$0")/pr_args.sh"
[ "${1:-}" = --self-test ] && { [ -n "${PR_BOUND:-}" ] || pr_bounded update_pr bash "$0" --self-test  # pr_args.sh's bound
  bash "$(dirname -- "$0")/delivery_row.sh" --self-test; r=$?
  bash "$(dirname -- "$0")/pr_args.sh" --self-test || exit 1
  _st=$(mktemp -d); trap 'rm -rf "$_st"' EXIT; : > "$_st/body.md"
  ( PREPR_FULL="  " bash "$0" fix/x - "$_st/body.md" ) >/dev/null 2>"$_st/e1" && { echo "FAIL update_pr: blank PREPR_FULL passed" >&2; exit 1; }
  grep -qF 'PREPR_FULL requires a non-empty reason' "$_st/e1" || { echo "FAIL update_pr: blank PREPR_FULL wrong msg: $(cat "$_st/e1")" >&2; exit 1; }
  ( unset PREPR_FULL; PREPR_SKIP_CLOSURES="" bash "$0" fix/x - "$_st/body.md" ) >/dev/null 2>"$_st/e2" && { echo "FAIL update_pr: empty PREPR_SKIP_CLOSURES without PREPR_FULL passed" >&2; exit 1; }
  grep -qF "requires PREPR_FULL='<reason>'" "$_st/e2" || { echo "FAIL update_pr: empty PREPR_SKIP_CLOSURES wrong msg: $(cat "$_st/e2")" >&2; exit 1; }
  printf '#!/bin/bash\nprintf "CODE=%%s CL=%%s FULL=%%s\\n" "${PREPR_SKIP_CODE-unset}" "${PREPR_SKIP_CLOSURES-unset}" "${PREPR_FULL-unset}"\n' > "$_st/push.sh"; chmod +x "$_st/push.sh"
  _blk=$(sed -n '/^# upd_push_def$/,/^# upd_push_end$/p' "$0")
  _got=$( unset PREPR_FULL PREPR_SKIP_CODE PREPR_SKIP_CLOSURES; PR_NAME=update_pr; eval "$_blk"; upd_push bash "$_st/push.sh" )
  [ "$_got" = "CODE=1 CL=1 FULL=unset" ] || { echo "FAIL update_pr: scoped default got '$_got'" >&2; exit 1; }
  _got=$( PREPR_FULL="check reason"; PR_NAME=update_pr; eval "$_blk"; upd_push bash "$_st/push.sh" 2>/dev/null )
  [ "$_got" = "CODE=unset CL=unset FULL=check reason" ] || { echo "FAIL update_pr: PREPR_FULL opt-in got '$_got'" >&2; exit 1; }
  _got=$( export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 PREPR_FULL="release check"; PR_NAME=update_pr; eval "$_blk"; upd_push bash "$_st/push.sh" 2>/dev/null )
  [ "$_got" = "CODE=unset CL=unset FULL=release check" ] || { echo "FAIL update_pr: PREPR_FULL did not clear inherited skips got '$_got'" >&2; exit 1; }
  # Verify update_pr.sh's merge lines pass --no-ff so a fast-forward of a non-tvofi commit stays
  # authored by tvofi.
  _nff=$(grep -cE 'merge_or_conflict \. .* --no-ff ' "$0")
  [ "$_nff" = 2 ] || { echo "FAIL update_pr: expected 2 --no-ff merge_or_conflict calls, got $_nff" >&2; exit 1; }
  . "$(dirname -- "$0")/../../../tests/throwaway_git.sh"; throwaway_git_env
  throwaway_git_init "$_st/r" -q -b main
  ( unset GIT_AUTHOR_NAME GIT_AUTHOR_EMAIL GIT_COMMITTER_NAME GIT_COMMITTER_EMAIL
    cd "$_st/r" && echo a > a && git add a && git -c user.name=tvofi -c user.email=t@t commit -qm base \
    && git checkout -q -b handoff/t && echo b > b && git add b && git -c user.name=hpo-fixer -c user.email=f@f commit -qm ff \
    && git checkout -q main && git -c user.name=tvofi -c user.email=t@t merge --no-ff --no-edit -q handoff/t ) || { echo "FAIL update_pr: --no-ff merge failed" >&2; exit 1; }
  [ "$(git -C "$_st/r" log -1 --format=%an)" = tvofi ] || { echo "FAIL update_pr: --no-ff merge author not tvofi" >&2; exit 1; }
  [ "$(git -C "$_st/r" rev-list --parents -n 1 HEAD | wc -w | tr -d ' ')" = 3 ] || { echo "FAIL update_pr: --no-ff did not create 2-parent merge" >&2; exit 1; }
  rm -rf "$_st"; echo "update_pr: scoped-default and --no-ff self-test ok (8 checks)"; exit $r; }
PR_NAME=update_pr; pr_trap; unset GIT_AUTHOR_NAME; export PATH=${HPO_STATE_DIR:-$HOME/.local/state/hpo}/venv-ci/bin:$PATH
SEAT=$(cd "$(dirname -- "$0")" && pwd); PRT=$(cd "$(dirname -- "$0")/../../pr" && pwd)  # head_note.py: each ## Head note goes under the heading, not a quote of it
pr_need_args 3 $# "update_pr.sh <fix/ branch (a handoff/ branch is not accepted)> <code-sha|-> <body-file> [issues...]"  # mut:updusage
pr_update_branch_ok "$1"
[ "$2" = - ] || pr_code_sha_shape "$2"
[ -f "$3" ] || pr_refuse "no body file at $3"
# Scoped prepr is the default; a full run requires PREPR_FULL='<reason>'.
if [ -n "${PREPR_FULL+x}" ]; then
  [ -n "${PREPR_FULL//[[:space:]]/}" ] || pr_refuse "PREPR_FULL requires a non-empty reason"
elif { [ -n "${PREPR_SKIP_CODE+x}" ] && [ -z "$PREPR_SKIP_CODE" ]; } \
  || { [ -n "${PREPR_SKIP_CLOSURES+x}" ] && [ -z "$PREPR_SKIP_CLOSURES" ]; }; then
  pr_refuse "a full prepr run requires PREPR_FULL='<reason>'"
fi
M=$(cd "$(git -C "$(dirname -- "$0")" rev-parse --path-format=absolute --git-common-dir)/.." && pwd); pr_state_root; P=$PR_STATE/pr  # physical: matched against git worktree list below
BR=$1; C=$2; B=$3; shift 3; ISS="$*"; R=tvofi/heatpump_optimizer
WT=$P/upd-${BR//\//-}
# The EXIT trap goes first, so the lock (pr_branch_lock) is freed by it after the reap; bash runs it
# when TERM/INT/HUP end the shell too. So a stopped run ends its push rather than leaving it to burn
# on after the shell (R10-PUSHER-REAP), and only then frees the branch.
pr_exit_trap
# Held now, so the worktree is this run's: the lock's holder leaves it detached, never holding the
# branch, which the merge train's recarry would read as checked out elsewhere (#2513, #2544, #2547).
pr_branch_lock "$WT.lock" "$BR" "$WT" detach  # one run per branch, with open_pr.sh (pr_args.sh)
cd "$M"
if [ "$C" != - ]; then
  T=${HANDOFF_TOPIC:-${BR#fix/}}
  [ -n "${HANDOFF_TOPIC:-}" ] || [ -n "$(git ls-remote origin "refs/heads/handoff/$T")" ] || [ "$T" = "${T%-pr}" ] || T=${T%-pr}  # mut:prtopic
  pr_handoff_tips "$T" 0
  git fetch -q origin "refs/heads/handoff/$T"
  pr_code_in_handoff "$C" "$T"
fi
git fetch -q origin "$BR" main
pr_tools_fresh  # the checkout holding these tools, against the main just fetched (pr_args.sh)
# Another clean worktree on the branch anywhere under the state dir is detached, never one holding work origin lacks:
# an instrument's under $P, and a retired seat's or the merge train's elsewhere under $PR_STATE
# (R11-CARRY-RELAY-P12: <state>/<session>/seat/<role>/<seat>/wt<pr> and <state>/train/wt/<pr>).
# Those held the relay BUSY a pass at a time. Outside $P a third guard: no live process holds it (worktree_gc.sh --held: cwd, argv, open file, live
# pidfile); held or unreadable keeps it, so the branch stays BUSY below as before.
OWN=$(git worktree list | grep -F "[$BR]" | awk '{print $1}' | grep "^$PR_STATE/" || true); for o in $OWN; do  # mut:holderscope
  [ "$o" = "$WT" ] && continue; [ -z "$(git -C $o status --porcelain)" ] || continue
  git merge-base --is-ancestor "$(git -C $o rev-parse HEAD)" "origin/$BR" || pr_busy "worktree $o holds commits of $BR that origin/$BR lacks (unpushed work, e.g. a PR's row): not detaching it"  # mut:unpushed
  case $o in "$P"/*) ;; *) WORKTREE_GC_HELD=$o bash "$SEAT/../worktree_gc.sh" --held >/dev/null 2>&1 || continue ;; esac  # mut:holderlive
  git -C $o checkout -q --detach
done
git worktree list | grep -F "[$BR]" | grep -vqF "$WT " && pr_busy "branch $BR checked out elsewhere: $(git worktree list | grep -F "[$BR]")"  # mut:elsewhere
# One checkout per pull request: the worktree an earlier run left is reset onto the branch and
# reused, not removed and cut again; anything that cannot be reset falls back to the removal.
if [ -e "$WT/.git" ]; then git -C "$WT" merge --abort 2>/dev/null || :; fi
RE=; if [ -e "$WT/.git" ] && git -C "$WT" checkout -q -f -B "$BR" "origin/$BR" 2>/dev/null && git -C "$WT" clean -fdq 2>/dev/null; then RE=1; fi  # mut:updreusewt
if [ -z "$RE" ]; then [ ! -d $WT ] || git worktree remove --force $WT; git worktree add -q -B "$BR" $WT origin/$BR; fi
cd $WT
pr_seat_name  # asked here, so the merge, the row and the check below hold one answer
LIVE=$(git rev-parse HEAD)  # the pull request's head as origin holds it
N=${PR_N:-$(gh pr list -R $R --head "$BR" --state open --json number -q '.[0].number')}
[ -n "$N" ] || { echo "no open pull request at $BR, so no row to check"; exit 1; }
pr_not_merged "$N" $R
NOTE=""
if [ "$C" != "-" ]; then merge_or_conflict . $C "the authored code head $C" --no-ff -q; NOTE="merges the authored code head \`$C\`"; fi  # mut:updcodeconflict
OLD=$(git rev-parse HEAD)
# Ruling R4 (Lean flow): origin/main is merged only when the pull request is DIRTY or the merge
# would conflict; a clean head is not moved to absorb main (fixer.md step 6, orchestrator.md section 6). An
# unread merge state is not DIRTY: the merge-tree reading below is the local proof either way.
ST=$(gh pr view "$N" -R $R --json mergeStateStatus -q .mergeStateStatus 2>/dev/null) || ST=unread
MAIN=""
git merge-tree --write-tree origin/main HEAD >/dev/null 2>&1 || MAIN=1
[ "$ST" != DIRTY ] || MAIN=1
[ -z "$MAIN" ] || merge_or_conflict . origin/main origin/main --no-ff -q  # mut:updconflict
# Keys taken at the code sha, or at the previous head when none was given, re-keyed where the merges
# only shifted their lines (ci_predict.py --rekey-body; open_pr.sh's why).
python3 "$PRT/ci_predict.py" --rekey-body "$B" --from "$([ "$C" = - ] && echo "$OLD" || echo "$C")" || echo "update_pr: the unpinned-site re-key did not run; prepr reads the body as written" >&2
# ensure_row's own guard decides; its output names the row only when it added one.
# The title first, in an assignment: a failing `gh` inside an argument stops nothing.
TTL=$(gh pr view "$N" -R $R --json title -q .title)
_added=$(ensure_row . "$N" "$(row_line "$N" $R "$TTL")")
ROW=""; [ -z "$_added" ] || ROW="adds one commit containing only this PR's own row, \`$_added\`"
M=$(git rev-parse --short origin/main); H=$(git rev-parse HEAD)
# A body stores no figure block (pr-contract renders the registered instruments into its job summary), and
# pr-contract refuses one: cut any a body written before that rule still carries, before the push or the
# patch. A body with no block is untouched; a failed strip refuses, pushing and patching nothing.
upd_figures() { # <where>
  grep -q '^<!-- /\{0,1\}figure-block' "$B" || return 0
  python3 -I "$PRT/figure_block.py" strip "$B" > $WT.fig.log 2>&1 && return 0
  pr_refuse "the figure-block strip $1 failed; nothing is pushed or patched:
$(tail -n 20 $WT.fig.log)"
}
# HPO_UPDATE_BODY_ONLY (cloud_relay.sh's handoff_arm, on a body-only move it does not review-freeze):
# the head must stay the live head. So a DIRTY merge of main or an added row refuses, pushing
# nothing (#3089 review round 2). Only the orchestrator, past the freeze, moves a head under review.
[ -z "${HPO_UPDATE_BODY_ONLY:-}" ] || [ "$H" = "$LIVE" ] || pr_refuse "body-only update would move the head $LIVE to $H (main merged or row added): run update_pr.sh without HPO_UPDATE_BODY_ONLY, past the review freeze"  # mut:bodyonly
# BODY-ONLY (R10-FLOW-BODY-ONLY part (b)): nothing to commit -- the code sha, if any, is already in the
# head, main needs no merge and the row exists. So the head stays where it is and the body goes to
# body_patch.sh, which runs the body contract at that head and PATCHes the body with no push. Run from
# this worktree, the head's own checkout, so the contract resolves the paths the head adds.
if [ "$H" = "$LIVE" ]; then
  if [ "$C" = - ]; then
    T=${HANDOFF_TOPIC:-${BR#fix/}}; [ -n "$(git ls-remote origin "refs/heads/handoff/$T")" ] || T=${T%-pr}
    HT=$(git ls-remote origin "refs/heads/handoff/$T" | cut -f1)
    if [ -n "$HT" ]; then git fetch -q origin "refs/heads/handoff/$T"
      git merge-base --is-ancestor "$HT" "$H" || pr_refuse "handoff/$T ($HT) is not in the head $H: pass it as the code sha, not -"; fi
  fi
  PYTHONPATH="$PRT" python3 - "$B" "$H" <<'E'
import sys; from head_note import prefix
p,H=sys.argv[1:3]; s=open(p).read()
s=prefix(s,"`%s` is this PR's head, unchanged: its code was already in it and main merged cleanly, so the orchestrator's script set this body without a push.\n\n"%H); open(p,'w').write(s)
E
  upd_figures "at the unmoved head"  # mut:updfig2
  rc=0; ( cd "$WT" && bash "${HPO_BODY_PATCH:-$SEAT/body_patch.sh}" --repo $R "$N" "$H" "$B" ) > $WT.log 2>&1 || rc=$?
  cat $WT.log
  [ "$rc" = 0 ] || pr_refuse "body-only: body_patch.sh refused #$N at $H (exit $rc); its log is $WT.log"
  echo "update_pr: BODY-ONLY: #$N at $H, the head unmoved"
  echo "HEAD=$H"; exit 0
fi
pr_seat_name; [ "$(git log -1 --format=%an)" = "$SEAT_WHO" ] || { echo "author wrong"; exit 1; }  # mut:updauthor
PYTHONPATH="$PRT" python3 - $B $H "$NOTE" $M "$ROW" "$MAIN" <<'E'
import sys; from head_note import prefix
p,H,N,M,R,MM=sys.argv[1:7]; s=open(p).read()
if MM: pre="`%s` "%H + ((N+" and then ") if N else "") + "merges origin/main `%s` (an automatic merge by the orchestrator\'s script; any resolution inside the code head is described below) into this PR's previous head"%M + ((", and then "+R) if R else "") + ".\n\n"
else: pre="`%s` "%H + " and then ".join(x for x in (N, R) if x) + ".\n\n"  # main merged cleanly: not merged (R4)
s=prefix(s,pre); open(p,'w').write(s)
E
upd_figures "at the head to push"  # mut:updfig1
if test -f tools/audit/app_push.sh; then _push=tools/audit/app_push.sh; else _push=tools/pr/app_push.sh; fi
RO=""; [ "$(git rev-parse "$H^@")" != "$LIVE" ] || RO=--row-only  # mut:rowonly
[ -n "$RO" ] || RO=--reuse  # mut:updreuse
# upd_push_def
if [ -n "${PREPR_FULL+x}" ]; then
  echo "$PR_NAME: full prepr opt-in: $PREPR_FULL" >&2
  upd_push() { env -u PREPR_SKIP_CODE -u PREPR_SKIP_CLOSURES PREPR_FULL="$PREPR_FULL" PYTHONPATH=tests/hastub "$@"; }
else
  upd_push() { env PREPR_SKIP_CODE="${PREPR_SKIP_CODE:-1}" PREPR_SKIP_CLOSURES="${PREPR_SKIP_CLOSURES:-1}" PYTHONPATH=tests/hastub "$@"; }
fi
# upd_push_end
# Asynchronous, so a stop signal interrupts the `wait` and the EXIT trap reaps
# the tree (pr_args.sh's why).
{ pr_push_hold; upd_push bash "$_push" $RO $R $WT $BR $B $ISS > $WT.log 2>&1 & } 9>>"$PR_PUSH_LOCK"
pr_wait $! $WT.log
grep -h '^app_push: \(ROW-ONLY\|REUSE\):' $WT.log || :
echo "HEAD=$H"
