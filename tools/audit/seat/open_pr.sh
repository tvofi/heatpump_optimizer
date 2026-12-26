#!/bin/bash
# open_pr.sh [--over-cap <reason>] <topic> <code-sha> <title> <group> [intended-issue...]: open a draft PR from handoff/<topic> as hpo-author,
# add its own delivery row, re-push, print N and the final head. Body from handoff-body/<topic>:BODY.md.
# The PR worktree and body live under $HPO_STATE_DIR/pr/<topic> (default ~/.local/state/hpo), and the
# seat venv seat_venv.sh builds there comes first on PATH.
# Successor of handoff_push.sh's open path: always merges origin/main, names the roster group in the row.
# The body push (p1) asks app_push.sh for --reuse and defaults to scoped prepr
# (PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1) unless PREPR_FULL='<reason>' is set (P806, P386).
# The row push (p2) asks app_push.sh for --row-only with the same scoped default, so an open runs at
# most one scoped prepr (P53), and lands seconds after the PR rather than a prepr later, before CI on p1 can report a red the body
# was never asked to answer (#2625, #2629). Once the PR exists, any exit before its row is pushed (a
# refused row push, a step errexit stops, a stop signal) returns the worktree to the pushed head and
# closes the PR with a comment saying why, so no PR stays open without its row (CLOSED; a close that
# fails says ROWLESS, and update_pr.sh's ensure_row adds the row; #2719). Every exit's last act,
# under the branch lock, is pr_release_wt (pr_args.sh): the worktree is detached at the pushed head,
# removed with its branch when origin never had it, or kept and named (P-D, P64, P72).
# Once the PR exists and its row is pushed (PR_ATTEMPT opened), the opener's checkout is collected
# (pr_collect_wt, carry 6): update_pr.sh keeps the one per-PR checkout from then on, so a PR holds one
# ~140 MB checkout, not two; a dirty or unpushed one is kept and named by pr_release_wt.
# The tools are refused when origin/toolchain/stable is ahead of their checkout under the seat paths (pr_tools_fresh).
# The row is written and committed by delivery_row.sh's commit_row, the one
# function update_pr.sh's ensure_row also calls (its header says why).
# The arguments are checked before anything runs and every other stop reports
# itself (pr_args.sh: a body sha passed as the code sha once stopped this script
# silently). --self-test runs delivery_row.sh's self-test, then pr_args.sh's.
. "$(dirname -- "$0")/delivery_row.sh"; . "$(dirname -- "$0")/pr_args.sh"
[ "${1:-}" = --self-test ] && { bash "$(dirname -- "$0")/delivery_row.sh" --self-test; r=$?
  bash "$(dirname -- "$0")/pr_args.sh" --self-test || exit 1
  _st=$(mktemp -d); trap 'rm -rf "$_st"' EXIT
  _zero=0000000000000000000000000000000000000000
  ( PREPR_FULL="" bash "$0" t "$_zero" T G ) >/dev/null 2>"$_st/e1" && { echo "FAIL open_pr: empty PREPR_FULL passed" >&2; exit 1; }
  grep -qF 'PREPR_FULL requires a non-empty reason' "$_st/e1" || { echo "FAIL open_pr: empty PREPR_FULL wrong msg: $(cat "$_st/e1")" >&2; exit 1; }
  ( unset PREPR_FULL; PREPR_SKIP_CODE="" bash "$0" t "$_zero" T G ) >/dev/null 2>"$_st/e2" && { echo "FAIL open_pr: empty PREPR_SKIP_CODE without PREPR_FULL passed" >&2; exit 1; }
  grep -qF "requires PREPR_FULL='<reason>'" "$_st/e2" || { echo "FAIL open_pr: empty PREPR_SKIP_CODE wrong msg: $(cat "$_st/e2")" >&2; exit 1; }
  printf '#!/bin/bash\nprintf "CODE=%%s CL=%%s FULL=%%s\\n" "${PREPR_SKIP_CODE-unset}" "${PREPR_SKIP_CLOSURES-unset}" "${PREPR_FULL-unset}"\n' > "$_st/push.sh"; chmod +x "$_st/push.sh"
  _blk=$(sed -n '/^# op_push_def$/,/^# op_push_end$/p' "$0")
  _got=$( unset PREPR_FULL PREPR_SKIP_CODE PREPR_SKIP_CLOSURES; PR_NAME=open_pr; eval "$_blk"; op_push bash "$_st/push.sh" )
  [ "$_got" = "CODE=1 CL=1 FULL=unset" ] || { echo "FAIL open_pr: scoped default got '$_got'" >&2; exit 1; }
  _got=$( PREPR_FULL="check reason"; PR_NAME=open_pr; eval "$_blk"; op_push bash "$_st/push.sh" 2>/dev/null )
  [ "$_got" = "CODE=unset CL=unset FULL=check reason" ] || { echo "FAIL open_pr: PREPR_FULL opt-in got '$_got'" >&2; exit 1; }
  _got=$( export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 PREPR_FULL="release check"; PR_NAME=open_pr; eval "$_blk"; op_push bash "$_st/push.sh" 2>/dev/null )
  [ "$_got" = "CODE=unset CL=unset FULL=release check" ] || { echo "FAIL open_pr: PREPR_FULL did not clear inherited skips got '$_got'" >&2; exit 1; }
  rm -rf "$_st"; echo "open_pr: scoped-default self-test ok (5 checks)"; exit $r; }
PR_NAME=open_pr; OP_START=$(date +%s); pr_trap; unset GIT_AUTHOR_NAME; SEAT=$(cd "$(dirname -- "$0")" && pwd)
pr_exit_trap  # every exit, a stop signal's included, ends the tree this run started
PRT=$(cd "$(dirname -- "$0")/../../pr" && pwd)  # head_note.py: each ## Head note goes under the heading, not a quote of it
# The soft cap gates DISPATCH, not opening (pr_cap.py; tvofi, 2026-10-20):
# opening is how work leaves work-in-progress. --over-cap "<reason>" is still
# accepted so existing callers do not break; it says it is advisory and is
# otherwise ignored. The open count below is information.
OVER=; OVER_SET=; if [ "${1:-}" = --over-cap ]; then [ $# -ge 2 ] || pr_refuse "--over-cap needs a reason"; OVER=$2; OVER_SET=1; shift 2; fi
[ -z "$OVER_SET" ] || printf '%s: --over-cap is advisory: %s (the cap gates dispatch, not opening)\n' "$PR_NAME" "$OVER" >&2  # mut:overadvisory
pr_need_args 4 $# "open_pr.sh [--over-cap <reason>] <topic> <code-sha> <title> <group> [intended-issue...]"
pr_code_sha_shape "$2"
# P806: scoped prepr is the default; a full run requires PREPR_FULL='<reason>'.
if [ -n "${PREPR_FULL+x}" ]; then
  [ -n "${PREPR_FULL//[[:space:]]/}" ] || pr_refuse "PREPR_FULL requires a non-empty reason"
elif { [ -n "${PREPR_SKIP_CODE+x}" ] && [ -z "$PREPR_SKIP_CODE" ]; } \
  || { [ -n "${PREPR_SKIP_CLOSURES+x}" ] && [ -z "$PREPR_SKIP_CLOSURES" ]; }; then
  pr_refuse "a full prepr run requires PREPR_FULL='<reason>'"
fi
export PATH=${HPO_STATE_DIR:-$HOME/.local/state/hpo}/venv-ci/bin:$PATH
M=$(cd "$(git -C "$(dirname -- "$0")" rev-parse --path-format=absolute --git-common-dir)/.." && pwd)
T=$1; C=$2; TITLE=$3; G=$4; shift 4; ISS="$*"
pr_state_root; D=$PR_STATE/pr/$T; WT=$D/wt; BR=${BR:-fix/$T}; R=tvofi/heatpump_optimizer
# A topic's opener worktree $WT is shared by every opener of the topic (a seat's hand run, open_driver.py's), so the
# branch it holds names the lock of the run holding it. A second opener adopts that branch and meets the first's lock
# (BUSY) before it writes the shared body.md, not a -pr lock of its own. A detached worktree holds no branch: a
# finished run's leftover, which takes the -pr name below as a lone run does.
OP_REG=$(awk -v w="worktree $WT" '$0==w{f=1;next} f&&/^branch /{sub("refs/heads/","",$2);print $2;exit} f&&$0==""{exit}' <<<"$(git -C "$M" worktree list --porcelain)")  # mut:opreg
if [ -n "${OP_REG:-}" ] && [ -z "${BR_FIXED:-}" ]; then BR=$OP_REG
elif git -C "$M" show-ref -q --verify refs/heads/$BR && [ -z "${BR_FIXED:-}" ]; then BR=$BR-pr; fi  # a seat often holds a local branch of the default name
mkdir -p "$D"; cd "$M"
# The branch's lock, update_pr.sh's own, held to the end: cloud_relay's update_pr.sh detached this worktree
# between the two pushes below and left the PR without its row (#2547, #2548); it now answers BUSY.
pr_branch_lock "$(dirname -- "$D")/upd-${BR//\//-}.lock" "$BR" "$WT"  # mut:oplock
PR_TIDY='pr_release_wt "$WT" "$BR" "${PR_PUSHED:-}"'  # set once the lock is this run's: a BUSY exit touches nothing
PR_TIDY="$PR_TIDY"'; case "${PR_ATTEMPT:-}" in opened,PR=*) pr_collect_wt "$WT" "${PR_PUSHED:-}";; esac'  # mut:opcollect
pr_handoff_tips "$T" 1
# The attempt is the ledger's (R10-ORCH-LEDGER): `started` now, and on every exit, a stop
# signal's included, `opened,PR=<n>` or `unopened` (bash's $? in an EXIT trap after a TERM is the
# last command's, so it names no signal), so a killed opener shows on its handoff-no-pr line.
python3 -I "$SEAT/ledger.py" attempt "refs/heads/handoff/$T" "$PR_HT" started || true
pr_exit_trap 'python3 -I "$SEAT/ledger.py" attempt "refs/heads/handoff/$T" "$PR_HT" "${PR_ATTEMPT:-unopened}" || :'
# Once #N exists, the EXIT trap runs this first (#2719): any exit before PR_ATTEMPT says the PR is
# opened with its row -- a refused row push, any step errexit stops between the two pushes, a stop
# signal -- reaps the row push, returns the worktree to the pushed head and closes #N. The comment,
# read back by gh_comment.py, is posted only once the close succeeds; a close that fails says ROWLESS.
# A row push can fail after its git push landed (app_push.sh's refused body PATCH or read-back, a stop
# past the push), so origin's tip is read first: #N closes only when origin lacks the row commit $H;
# when origin holds it, #N stays open with its row and the failure is named (ROW LANDED; #2989's review).
op_close_unrowed() {
  local rc=$? why closed=0 tip
  [ -z "${PR_ATTEMPT:-}" ] || return 0
  pr_reap
  # Unread (ls-remote failed) is not absent: #N is left open, and the message says origin was not read.
  if [ -n "${H:-}" ]; then
    tip=$(git -C "$WT" ls-remote origin "refs/heads/$BR") && tip=${tip%%[[:space:]]*} || tip=unread
    [ "$tip" != "$H" ] && [ "$tip" != unread ] || { op_row_landed "$rc" "$tip"; return 0; }  # mut:roworigin
  fi
  git -C "$WT" reset -q --hard "$PR_PUSHED" || :  # mut:rowreset
  why=${OP_WHY:-${PR_STOPPED_AT:-no step reported a stop: a stop signal, or exit status $rc}}
  if op_host_refusal; then
    PR_ATTEMPT=opened,PR=$N
    printf '%s: ROWLESS: #%s is left open at %s and its row is owed: the refusal is the host'"'"'s (prepr'"'"'s self-test, the one step refused, fails the same way on this host on a pristine origin/main tree); update_pr.sh %s - <body> adds the row (delivery_row.sh ensure_row)\n' "$PR_NAME" "$N" "$PR_PUSHED" "$BR" >&2
    return 0
  fi
  pr_opened_by_run "$N" $R "$BR" "$OP_START" || { PR_ATTEMPT=opened,PR=$N; return 0; }  # mut:opown
  gh pr close "$N" -R $R >/dev/null && closed=1 || :  # mut:rowclose
  if [ "$closed" != 1 ]; then
    printf '%s: ROWLESS: #%s is open at %s without its row, and closing it failed; update_pr.sh %s - <body> adds it (delivery_row.sh ensure_row)\n' "$PR_NAME" "$N" "$PR_PUSHED" "$BR" >&2
    return 0
  fi
  PR_ATTEMPT=closed,PR=$N
  printf 'Closed by open_pr.sh: it created this pull request and stopped before pushing its own delivery row (`dev/programme/delivery/%s.md`), so it would have stayed open without its row. Why:\n\n```\n%s\n```\n\nRe-run `open_pr.sh %s` once the handoff body answers it.\n' \
    "$N" "$why" "$T" > $D/close.md || :
  python3 "$PRT/gh_comment.py" post --repo $R --issue "$N" --body-file $D/close.md >&2 \
    || echo "$PR_NAME: #$N is closed, but its comment saying why was not read back" >&2
  printf '%s: CLOSED: #%s at %s, before its row was pushed; re-run open_pr.sh once the body answers it\n' "$PR_NAME" "$N" "$PR_PUSHED" >&2
}
# A refused row push is the host's, not the head's, only by measurement (pr_host_refusal, pr_args.sh):
# closing the PR for it closed #3508, whose self-test failed on the orchestrator host at origin/main
# as well. The refusal is this run's own: a p2 log an earlier run of the topic left is not read.
op_host_refusal() {
  [ -n "${OP_REFUSED:-}" ] || return 1  # mut:hoststale
  pr_host_refusal "$WT" $D/p2.log "${H:-}" "$(git -C "$WT" rev-parse -q --verify 'origin/main^{commit}' 2>/dev/null || :)" "$(dirname -- "$D")/selftest-main"
}
op_row_landed() { # <rc> <origin tip|unread>: the row push failed, and origin holds the row commit $H or was not read
  PR_ATTEMPT=opened,PR=$N
  if [ "$2" = unread ]; then
    printf '%s: ROWLESS: #%s is left open: the row push failed (exit status %s) and origin'"'"'s %s could not be read, so its row is unknown; update_pr.sh %s - <body> adds a missing one (delivery_row.sh ensure_row): %s\n' \
      "$PR_NAME" "$N" "$1" "$BR" "$BR" "${OP_WHY:-${PR_STOPPED_AT:-a stop signal}}" >&2
    return 0
  fi
  PR_PUSHED=$H
  printf '%s: ROW LANDED: #%s has its row on origin at %s, but the row push then failed (exit status %s); #%s is left open: %s\n' \
    "$PR_NAME" "$N" "$H" "$1" "$N" "${OP_WHY:-${PR_STOPPED_AT:-a stop signal after the push}}" >&2
}
op_figures() { # a body stores no figure block (pr-contract renders the registered instruments); cut one a body written before that rule carries
  grep -q '^<!-- /\{0,1\}figure-block' $D/body.md || return 0
  python3 -I "$PRT/figure_block.py" strip $D/body.md > $D/fig.log 2>&1 && return 0
  OP_WHY="the figure-block strip failed:
$(tail -n 20 $D/fig.log)"; echo "$PR_NAME: $OP_WHY" >&2; return 1
}
op_clear_leftover() { # a closed-after-p2 open leaves its branch and detached checkout; both go when origin holds all of them
  git -C "$M" worktree prune
  git -C "$M" fetch -q origin "refs/heads/$BR:refs/remotes/origin/$BR" 2>/dev/null || :
  # A here-string, not a pipe: under pr_trap's pipefail a grep -q leaving at an early match SIGPIPEs a long list (141)
  if grep -qxF "worktree $WT" <<<"$(git -C "$M" worktree list --porcelain)"; then  # a stray unregistered directory still stops at worktree add
    [ -z "$(git -C "$WT" status --porcelain 2>/dev/null)" ] && git -C "$WT" merge-base --is-ancestor HEAD "origin/$BR" 2>/dev/null \
      || pr_refuse "a left-over checkout $WT holds work origin/$BR lacks; keep or remove it, then re-run"
    git -C "$M" worktree remove --force "$WT"
  fi
  if git -C "$M" show-ref -q --verify refs/heads/$BR; then
    git -C "$M" merge-base --is-ancestor "refs/heads/$BR" "origin/$BR" 2>/dev/null \
      || pr_refuse "a left-over local branch $BR holds commits origin/$BR lacks; keep or remove it, then re-run"
    git -C "$M" branch -qD $BR
  fi
}
git fetch -q origin handoff/$T handoff-body/$T main
pr_tools_fresh
pr_code_in_handoff "$C" "$T"
git cat-file -e "$PR_BT:BODY.md" 2>/dev/null || pr_refuse "handoff-body/$T ($PR_BT) holds no BODY.md"
git show "$PR_BT:BODY.md" > $D/body.md
python3 -I "$SEAT/pr_cap.py" info --repo $R  # mut:openinfo
op_clear_leftover  # mut:opclear
git worktree add -q -b $BR $WT $C
cd $WT
git fetch -q origin main
# A conflicted merge is this run's own, not authored work: abort it, so pr_release_wt reads a clean
# tree and removes the worktree origin never had, rather than keeping it as dirty (carry 8).
MERGE_OK=; merge_main_with_drivers . origin/main -q && MERGE_OK=1
[ -n "$MERGE_OK" ] || git merge --abort  # mut:mergeabort
[ -n "$MERGE_OK" ] || pr_refuse "merging origin/main into $C conflicts; merge it into handoff/$T, then re-run"
pr_reopen_ok "$BR" "$(git rev-parse HEAD)" "$C"  # a diverged re-open is refused before any token is minted
PYTHONPATH="$PRT" python3 - $D/body.md $(git rev-parse HEAD) $C $(git rev-parse --short origin/main) <<'E0'
import sys; from head_note import prefix
p,H,C,M=sys.argv[1:5]; s=open(p).read()
if H!=C: s=prefix(s,"`%s` merges origin/main `%s` into the authored code head `%s` (an automatic merge by the orchestrator\'s script; any resolution inside the code head is described below).\n\n"%(H,M,C))  # mut:headnote
open(p,'w').write(s)
E0
# A disposed `## Unpinned sites` key the merge only shifted is re-keyed in place (P70, P125): prepr's
# step 7d, inside the push below, then reads the moved line; anything else it still refuses.
python3 "$PRT/ci_predict.py" --rekey-body $D/body.md --from $C || echo "open_pr: the unpinned-site re-key did not run; prepr reads the body as written" >&2
if test -f tools/audit/app_push.sh; then _push=tools/audit/app_push.sh; else _push=tools/pr/app_push.sh; fi
# Asynchronous, so a stop signal interrupts the `wait` and the EXIT trap reaps
# the tree (pr_args.sh's why).
# op_push_def
if [ -n "${PREPR_FULL+x}" ]; then
  echo "$PR_NAME: full prepr opt-in: $PREPR_FULL" >&2
  op_push() { env -u PREPR_SKIP_CODE -u PREPR_SKIP_CLOSURES PREPR_FULL="$PREPR_FULL" PYTHONPATH=tests/hastub "$@"; }
else
  op_push() { env PREPR_SKIP_CODE="${PREPR_SKIP_CODE:-1}" PREPR_SKIP_CLOSURES="${PREPR_SKIP_CLOSURES:-1}" PYTHONPATH=tests/hastub "$@"; }
fi
# op_push_end
op_figures || pr_refuse "the figure-block strip failed; nothing is pushed"  # mut:opfig1
RU=--reuse  # mut:opreuse
{ pr_push_hold; op_push bash "$_push" ${RU-} $R $WT $BR $D/body.md $ISS > $D/p1.log 2>&1 & } 9>>"${PR_PUSH_LOCK:-/dev/null}"
pr_wait $! $D/p1.log
grep -h '^app_push: REUSE:' $D/p1.log || :
PR_PUSHED=$(git rev-parse HEAD)
N=$(grep -oE 'pull request #[0-9]+' $D/p1.log | head -1 | grep -oE '[0-9]+')
pr_exit_trap "op_close_unrowed; $PR_EXIT_FIRST"  # mut:trapclose
gh pr edit $N --title "$TITLE" >/dev/null; gh pr ready $N --undo >/dev/null 2>&1 || true
commit_row . $N "$(row_line $N $R "$TITLE" "$G")" >/dev/null
H=$(git rev-parse HEAD)
PYTHONPATH="$PRT" python3 - $D/body.md $H $N $C <<'E'
import sys; from head_note import prefix
p,H,N,C=sys.argv[1:5]; s=open(p).read()
s=prefix(s,"`%s` adds one commit to the previous head, containing only this PR's own row, `dev/programme/delivery/%s.md`. The authored code head is `%s`.\n\n"%(H,N,C))
open(p,'w').write(s)
E
RO=--row-only  # mut:oprowonly
{ pr_push_hold; op_push bash "$_push" $RO $R $WT $BR $D/body.md $ISS > $D/p2.log 2>&1 & } 9>>"${PR_PUSH_LOCK:-/dev/null}"
rc=0; wait $! || rc=$?
if [ "$rc" != 0 ]; then
  # The exit below closes #N unless origin took the row (op_close_unrowed); this names the refusal.
  OP_REFUSED=1
  OP_WHY="the row push was refused:
$({ grep -E 'REFUSE' $D/p2.log || tail -n 20 $D/p2.log; } 2>/dev/null || :)"
  pr_push_failed $D/p2.log
fi
PR_PUSHED=$H
PR_ATTEMPT=opened,PR=$N
# DISPATCH AT THE HANDOFF (Carry 0): a reviewer already fired at handoff/$T holds a `topic:$T` record in
# the worker registry; it becomes this pull request's, so its verdict can bind to #$N. rc 3 is "no
# handoff dispatch", the ordinary case, and says nothing; a failure is named, never fatal (the PR is open).
bash "$SEAT/bus.sh" rekey "$T" "$N" >&2 || [ $? = 3 ] || echo "$PR_NAME: bus.sh rekey $T $N failed; a reviewer dispatched at the handoff cannot post until it is re-keyed" >&2  # mut:rekey
echo "PR=$N HEAD=$H AUTHOR=$(git log -1 --format='%an')"
