#!/bin/bash
# handoff_push.sh <handoff-topic> <code-sha-full> "<title>" [merge-main]
# DRAFT=1 (default) turns the PR into a draft; merge_pr.sh marks it ready. Pushes a handoff branch's code head as the hpo-author App with the handoff body,
# retitles the PR and fixes ## Head. No delivery row is written (card C5, tvofi 2026-11-05).
# Round 9 opened and updated PRs with open_pr.sh and update_pr.sh, its successors; this stays while
# dev/programme/HANDOVER.md names it.
# --self-test runs this script's own offline one: the push calls are driven
# over a scratch origin with a stub app_push, so a push line replaced by `true`
# reddens it (#2444).
set -uo pipefail
SEAT=$(cd "$(dirname -- "$0")" && pwd); PRT=$(cd "$SEAT/../../pr" && pwd)  # head_note.py: each ## Head note goes under the heading, not a quote of it

# The two push calls' own fixtures (#2444's fourth forward-carry). A scratch
# origin carries handoff/g (open) and handoff/h (update, with fix/h on origin);
# the clone holds this script and head_note.py, and its
# tools/pr/app_push.sh is a stub that records every call. The open path must
# push once, as does the update path.
# This self-test copies THIS file into the clone, so the mutant proof is a
# push line replaced by `true` in the real file: the null control then finds
# a call missing and the step exits 1.
handoff_push_self_test() (
  local src t f=0 n=0 o m code base body seat g i=0
  src=$(cd "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
  t=$(mktemp -d) || { echo "handoff_push self-test: no temporary directory"; return 1; }
  . "$src/../../../tests/throwaway_git.sh" && throwaway_git_env
  # The clone holds a copy of these files, so seats.py is named; the session is a known one.
  unset CLAUDE_CODE_REMOTE_SESSION_ID; export HPO_SEATS_PY=$src/../../ci/seats.py CLAUDE_CODE_SESSION_ID=cse_0123
  seat="tvofi $(python3 -I -c 'import hashlib; print(hashlib.sha256(b"0123").hexdigest()[:12])')"
  ck() { n=$((n + 1)); if [ "$2" = 0 ]; then echo "  ok   $1"; else f=$((f + 1)); echo "  FAIL $1"; fi; }
  o=$t/o; m=$t/m
  # The merge drivers' installers are stubs logging their call to $DRV_LOG; the tree under test carries the real ones.
  DRV_LOG=$t/drv.log; export DRV_LOG; drvlog='import os, sys
open(os.environ.get("DRV_LOG", os.devnull), "a").write("%s %s\n" % (os.path.basename(sys.argv[0]), " ".join(sys.argv[1:])))
if "--drop-inherited" in sys.argv and os.environ.get("DRV_DIRTY"): open("a", "a").write("dropped\n")'
  { throwaway_git_init "$o" -q -b main && mkdir -p "$o/tests" "$o/tools/merge" \
    && printf '%s\n' "$drvlog" > "$o/tests/env_drift.py" && printf '%s\n' "$drvlog" > "$o/tools/merge/ledger_merge.py" \
    && printf 'a\n' > "$o/a" && git -C "$o" add a tests tools && git -C "$o" commit -q -m base \
    && base=$(git -C "$o" rev-parse HEAD) \
    && printf 'b\n' > "$o/b" && git -C "$o" add b && git -C "$o" commit -q -m code \
    && code=$(git -C "$o" rev-parse HEAD) \
    && git -C "$o" branch handoff/g "$code" && git -C "$o" branch handoff/h "$code" \
    && git -C "$o" branch fix/h "$base" \
    && git -C "$o" branch handoff/t "$(git -C "$o" commit-tree "$code^{tree}" -p "$code" \
         -m "$(printf 'fix: t\n\nCo-Authored-%s: Claude <noreply@example.test>' By)")" \
    && printf '## Head\n\nthe body\n' > "$t/body.md" \
    && body=$(git -C "$o" commit-tree "$(printf '100644 blob %s\tBODY.md\n' \
         "$(git -C "$o" hash-object -w "$t/body.md")" | git -C "$o" mktree)" -m "body") \
    && git -C "$o" update-ref refs/heads/handoff-body/g "$body" \
    && git -C "$o" update-ref refs/heads/handoff-body/h "$body" \
    && git -C "$o" update-ref refs/heads/handoff-body/t "$body" \
    && throwaway_git_clone -q "$o" "$m" \
    && mkdir -p "$m/tools/audit/seat" "$m/tools/pr" "$t/bin" \
    && cp "$src/handoff_push.sh" "$src/pr_args.sh" "$src/seat_name.sh" "$src/ref_privacy.py" "$src/content_guard.py" "$src/topic_grammar.py" "$m/tools/audit/seat/" \
    && cp "$src/../../pr/head_note.py" "$m/tools/pr/head_note.py" \
    && printf '#!/bin/bash\n[ "$(git -C "$2" rev-parse HEAD)" = "$(git -C "$2" rev-parse --verify "refs/heads/$3")" ] || { echo "app_push: REFUSE: HEAD is not the committed tip of $3"; exit 1; }\nprintf "%%s\\n" "$*" >> "$PUSH_LOG"\necho "PUSHED pull request #42"\n' > "$m/tools/pr/app_push.sh" \
    && chmod +x "$m/tools/pr/app_push.sh" \
    && printf '#!/bin/bash\ncase "$*" in\n  "pr view "*"--json number --jq .number") [ -e "$PR_EXISTS" ] && echo 42 || exit 1 ;;\n  "pr view "*"--json number") [ -e "$PR_EXISTS" ] && echo 42 || exit 1 ;;\n  "pr edit "*|"pr ready "*) exit 0 ;;\n  *) echo "fake gh: unexpected $*" >&2; exit 1 ;;\nesac\n' > "$t/bin/gh" \
    && chmod +x "$t/bin/gh"; } || { echo "  FAIL fixture"; rm -rf "$t"; return 1; }
  # run <open|update>: a fresh state and worktree root per case; the clone's
  # copy of this file is the program under test.
  run() {
    i=$((i + 1))
    local wr=$t/wt$i st=$t/st$i topic=g exists=$t/no-pr w
    [ "$1" = update ] && { topic=h; exists=$t/pr-exists; }
    [ "$1" = trailer ] && topic=t
    rm -rf "$wr" "$st"; mkdir -p "$wr" "$st" "$m/tools/audit/seat"
    for w in $(git -C "$m" worktree list --porcelain | awk '/^worktree /{print $2}' | grep -vxF "$m"); do
      git -C "$m" worktree remove --force "$w" 2>/dev/null
    done
    git -C "$m" branch -D "fix/$topic" >/dev/null 2>&1
    cp "$src/handoff_push.sh" "$src/pr_args.sh" "$src/seat_name.sh" "$src/ref_privacy.py" "$src/content_guard.py" "$src/topic_grammar.py" "$m/tools/audit/seat/"
    [ -z "${MUT:-}" ] || grep -v "# mut:$MUT\$" "$src/pr_args.sh" > "$m/tools/audit/seat/pr_args.sh"
    [ "$topic" = h ] && git -C "$m" worktree add -q -b fix/h "$wr/fix-h" origin/fix/h
    [ "$exists" = "$t/pr-exists" ] && : > "$exists"
    : > "$t/push"
    HPO_STATE_DIR=$st HPO_WT_ROOT=$wr PATH="$t/bin:$PATH" PUSH_LOG=$t/push \
      PR_EXISTS=$exists bash "$m/tools/audit/seat/handoff_push.sh" "$topic" "${2:-$code}" "a title" ${MERGE_MAIN:-} \
      > "$t/out" 2>&1
    echo $? > "$t/rc"
  }
  run open
  [ "$(cat "$t/rc")" = 0 ] && [ "$(wc -l < "$t/push" | tr -d ' ')" = 1 ] \
    && grep -q 'RESULT pr=42 head=' "$t/out"
  ck "null control: the open path pushes the pull request once" $?
  ! git -C "$t/wt$i/fix-g" symbolic-ref -q HEAD >/dev/null 2>&1 && [ -d "$t/wt$i/fix-g" ]
  ck "the open path leaves its worktree detached at the pushed head (P64)" $?
  run update
  [ "$(cat "$t/rc")" = 0 ] && [ "$(wc -l < "$t/push" | tr -d ' ')" = 1 ] \
    && grep -q 'RESULT pr=42' "$t/out"
  ck "null control: the update path pushes its head once" $?
  ! git -C "$t/wt$i/fix-h" symbolic-ref -q HEAD >/dev/null 2>&1
  ck "the update path leaves its worktree detached too" $?
  # Its merges of the code head and of main install the claim-file and ledger merge drivers first (pr_args.sh's helper).
  : > "$DRV_LOG"; run update
  [ "$(grep -c -E '^(env_drift|ledger_merge).py --install' "$DRV_LOG")" = 4 ]
  ck "the update path installs the merge drivers before each of its two merges" $?
  : > "$DRV_LOG"; MUT=mdinstall run update; ! grep -qE '^(env_drift|ledger_merge).py --install' "$DRV_LOG"
  ck "  mutant mut:mdinstall (its line deleted): the update path merges with no driver installed" $?
  # A second update reuses the detached worktree the first left: it re-attaches the branch (checkout -B),
  # so the stub's committed-tip check (app_push.sh's) passes; origin's fix/h moves first, so a reset
  # on the detached HEAD would leave the local branch behind it.
  git -C "$o" update-ref refs/heads/fix/h "$(git -C "$o" commit-tree "$base^{tree}" -p "$base" -m "fix/h moves")"
  : > "$t/push"
  HPO_STATE_DIR=$t/st$i HPO_WT_ROOT=$t/wt$i PATH="$t/bin:$PATH" PUSH_LOG=$t/push PR_EXISTS=$t/pr-exists \
    bash "$m/tools/audit/seat/handoff_push.sh" h "$code" "a title" > "$t/out" 2>&1
  [ "$?" = 0 ] && [ "$(wc -l < "$t/push" | tr -d ' ')" = 1 ] && grep -q 'RESULT pr=42' "$t/out"
  ck "an update on the detached worktree a previous run left still pushes once" $?
  [ "$(git -C "$t/wt$i/fix-h" log -1 --format='%an|%cn|%p' | tr ' ' '+' | cut -d'|' -f1,2)" = "${seat/ /+}|${seat/ /+}" ] \
    && [ "$(git -C "$t/wt$i/fix-h" rev-list --parents -n 1 HEAD | wc -w | tr -d ' ')" = 3 ]
  ck "the update's merge names this session's hash as author and committer" $?
  # The commit that drops inherited claims, on both paths; then the null, a shell without a session id.
  named() { [ "$(git -C "$t/wt$i/fix-$1" log -1 --format='%an|%cn|%s')" = "$2|$2|claims: drop the claims main already carries after the main merge" ]; }
  MERGE_MAIN=--merge-main DRV_DIRTY=1 run open; named g "$seat"
  ck "the open path's claims commit names this session's hash" $?
  DRV_DIRTY=1 run update; named h "$seat"
  ck "the update path's claims commit names this session's hash" $?
  CLAUDE_CODE_SESSION_ID='' DRV_DIRTY=1 run update; named h tvofi
  ck "null control: without a session id the name is tvofi alone" $?
  . "$src/seat_name.sh"
  for g in absent fails slow; do
    HPO_SEATS_PY=$(seat_name_fake $g "$t") DRV_DIRTY=1 run update; named h tvofi && [ "$(cat "$t/rc")" = 0 ] && [ "$(grep -c '^seat name: ' "$t/out")" = 1 ]
    ck "with a seats.py that is $g the update is pushed as tvofi, and one line says so" $?
  done
  # R10-FLY-NO-FOOTERS-PUSH-PATHS: a code head whose commit carries a co-author
  # trailer (built above) is refused before any push; the two runs above are its null.
  run trailer "$(git -C "$o" rev-parse handoff/t)"
  [ "$(cat "$t/rc")" = 1 ] && [ ! -s "$t/push" ] && grep -q 'co-author-trailer in the message of' "$t/out"
  ck "a code head carrying a co-author trailer is refused, and nothing is pushed" $?
  # R11-INSTR-ref-names: a PR head origin holds in another case is refused before any push; `run open` above is its null.
  git -C "$o" branch fix/G "$base"
  run open
  [ "$(cat "$t/rc")" = 1 ] && [ ! -s "$t/push" ] && grep -q 'fix/g collides ignoring case with refs/heads/fix/G' "$t/out"
  ck "a PR head origin holds in another case is refused, and nothing is pushed" $?
  git -C "$o" branch -D fix/G >/dev/null
  rm -rf "$t"
  echo "handoff_push self-test: $n checks, $f failed"
  [ "$f" = 0 ]
)

if [ "${1:-}" = --self-test ]; then
  [ -n "${PR_BOUND:-}" ] || { . "$(dirname -- "$0")/pr_args.sh"; pr_bounded handoff_push bash "$0" --self-test; }  # pr_args.sh's self-test bound
  handoff_push_self_test; exit $?
fi
# A stopped run ends the whole tree it started (R10-PUSHER-REAP): pr_args.sh's EXIT
# trap reaps it, and each push runs asynchronously (push_app) so an INT does not wait behind it.
. "$(dirname -- "$0")/pr_args.sh"; pr_exit_trap
TOPIC=$1; CODE=$2; TITLE=$3; MM=${4:-}
# The main checkout is the one this script's checkout shares its object store with; a PR's
# worktree is its sibling (HPO_WT_ROOT overrides); the body copy goes to the state directory.
R=tvofi/heatpump_optimizer; M=$(cd "$(git -C "$(dirname -- "$0")" rev-parse --path-format=absolute --git-common-dir)/.." && pwd) || exit 1
BR=${BRNAME:-fix/$TOPIC}; WT=${HPO_WT_ROOT:-$(dirname "$M")}/${BRNAME:-fix/$TOPIC}; WT=${WT/fix\//fix-}
B=${HPO_STATE_DIR:-$HOME/.local/state/hpo}/bodies/$TOPIC-body.md; mkdir -p "$(dirname "$B")"
cd $M
# The App push, resolved once (the three calls were two lines each before
# #2444's seam): the live pusher, behind the pre-move location a checkout may
# still carry (tests/layout.json maps that path to this one).
if test -f tools/audit/app_push.sh; then _push=tools/audit/app_push.sh; else _push=tools/pr/app_push.sh; fi
push_app() { # <tail count>: the push, asynchronously into its log; its REFUSE/PUSHED lines, printed and in PUSH_OUT
  PYTHONPATH=tests/hastub PREPR_SKIP_CLOSURES=${PREPR_SKIP_CLOSURES:-} bash "$_push" $R "$WT" "$BR" "$B" ${ISSUES:-} > "$B.push.log" 2>&1 &
  wait $! || :  # a stop signal interrupts the wait; the EXIT trap reaps the push (R10-PUSHER-REAP)
  PUSH_OUT=$(grep -E 'REFUSE|PUSHED' "$B.push.log" | tail -"$1" | cut -c1-200)
  [ -z "$PUSH_OUT" ] || printf '%s\n' "$PUSH_OUT"
}
git fetch -q origin "handoff/$TOPIC" || { echo "no handoff/$TOPIC"; exit 1; }
T="origin/handoff/$TOPIC"
git merge-base --is-ancestor "$CODE" "$T" || { echo "code head $CODE is not under $T"; exit 1; }
# The PR head takes one spelling (topic_grammar.py, R11-INSTR-ref-names): a name origin holds in another
# case is two refs a case-insensitive checkout cannot hold, so it is refused before anything is pushed.
tw=$(git ls-remote --heads origin | python3 -I "$SEAT/topic_grammar.py" case-twins "refs/heads/$BR"); rc=$?
case $rc in
  0) ;;
  1) echo "REFUSE: $BR collides ignoring case with $(echo $tw) on origin; archive the old spelling first (topic_grammar.py census); nothing pushed"; exit 1 ;;  # mut:hptwin
  *) echo "REFUSE: the case check of $BR could not run (rc $rc); nothing pushed"; exit 1 ;;
esac
CODE=$(git rev-parse "$CODE")
# Every commit the code head adds over main, judged before any worktree or pull
# request exists: the cloud harness pushed handoff/<topic> with no guard of its
# own, so this is the first reader of those messages (R10-FLY-NO-FOOTERS-PUSH-PATHS).
# app_push.sh judges the same range again at the push, rows included.
git fetch -q origin main || { echo "could not fetch origin/main to judge $CODE over it"; exit 1; }
python3 -I "$SEAT/ref_privacy.py" guard --ref "$BR" --commits "$CODE" --over refs/remotes/origin/main \
  || { echo "REFUSE: a commit handoff/$TOPIC adds over main carries a tool's attribution or names this host; nothing pushed"; exit 1; }
git diff --no-renames --name-only "$CODE" "$T" | grep -vE '^handoff/' >/dev/null && echo "note: tip adds non-handoff files over $CODE (a later main merge?) -- pushing the code head only"
# The body: BODY.md at the tip of the orphan ref handoff-body/$TOPIC (body_push.sh), else the legacy
# transport commit above the code head, until no open handoff carries one.
# The body is read from the sha origin ANSWERED for the ref, never FETCH_HEAD.
# This runs in the MAIN checkout, where fetches are constant, so an intervening
# fetch -- another seat publishing its own body -- makes `git show
# FETCH_HEAD:BODY.md` publish ANOTHER TOPIC'S body as this pull request's
# (R9-RC-BUS-FETCHHEAD: the predicate bus.sh carried, with a wrong artifact
# instead of a refusal).
tip=$(git ls-remote origin "refs/heads/handoff-body/$TOPIC" 2>/dev/null | awk 'NF { print $1; exit }') || tip=""
if [ -n "$tip" ] && git fetch -q origin "refs/heads/handoff-body/$TOPIC" 2>/dev/null; then
  git show "$tip:BODY.md" > "$B" || { echo "no BODY.md at handoff-body/$TOPIC"; exit 1; }
else
bf=${BODYPATH:-$(git diff --no-renames --name-only "$CODE" "$T" | grep -iE "^(tools/audit/handoff|handoff)/.*body[^/]*\.md$")}; [ "$(echo "$bf" | grep -c .)" = 1 ] || { echo "no single body .md in: $(git diff --no-renames --name-only "$CODE" "$T")"; exit 1; }  # layout:old=tools/audit/handoff (a transport root prepr.sh still reads)
git show "${T}:${bf}" > "$B"
fi
python3 - "$B" <<'E'
import re,sys
p=sys.argv[1]; s=open(p).read()
s=re.sub(r'(?m)^_Requested by .*$','_Requested by **tvofi**_',s)
s=re.sub(r' ?\[[^\]]*\]\(https://claude\.ai/[^)]*\)','',s)
s=re.sub(r' ?https://claude\.ai/\S+','',s)
f=s.find('\n## Friction')
if f>=0:
    t=s.find('\n---\n',f)
    if t>=0:
        tail=s[t+5:].strip('\n'); s=s[:t].rstrip('\n')+'\n'
        h=s.find('\n## ')
        if tail: s=s[:h]+'\n\n'+tail+'\n'+s[h:]
s=re.sub(r'(?<![/\w])www/heatpump-optimizer-card\.js','custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js',s)
if not s.startswith('<!-- ccr-projects-attribution'): s='<!-- ccr-projects-attribution: {"github_login":"tvofi"} -->\n'+s
open(p,'w').write(s)
E
# intended closes: the body's own "Fixes/Closes/Resolves #N" lines (the reviewer verifies them), unless ISSUES is given
[ -z "${ISSUES:-}" ] && ISSUES=$(grep -oiE '\b(fixes|closes|resolves) #[0-9]+' "$B" | grep -oE '[0-9]+' | sort -u | tr '\n' ' ')
echo "intended closes: ${ISSUES:-none}"
# Every commit below carries this name, whatever the shell's: tvofi and this session's hash, or tvofi alone (seat_name.sh).
pr_seat_name
export GIT_AUTHOR_NAME="$SEAT_WHO" GIT_AUTHOR_EMAIL=70032254+tvofi@users.noreply.github.com GIT_COMMITTER_NAME="$SEAT_WHO" GIT_COMMITTER_EMAIL=70032254+tvofi@users.noreply.github.com
if [ -d "$WT" ] && gh pr view "$BR" --json number >/dev/null 2>&1; then  # update an open PR to a new code head
  N=$(gh pr view "$BR" --json number --jq .number)
  ( cd "$WT" && git fetch -q origin "$BR" && git checkout -q --force -B "$BR" "origin/$BR" && merge_main_with_drivers "$WT" "$CODE" -q && git fetch -q origin main && merge_main_with_drivers "$WT" origin/main -q && { python3 tests/env_drift.py --drop-inherited "$(git rev-parse origin/main)" >/dev/null 2>&1; git diff --quiet || git commit -qam "claims: drop the claims main already carries after the main merge"; } ) || { echo "MERGE of $CODE (or main) into $BR failed"; exit 1; }
  H=$(git -C "$WT" rev-parse HEAD)
  PYTHONPATH="$PRT" python3 - "$B" "$H" "$CODE" <<'E3'
import sys; from head_note import prefix
p,H,C=sys.argv[1:4]; s=open(p).read()
s=prefix(s,"`%s` merges the authored code head `%s` into this PR's previous head.\n\n"%(H,C))
open(p,'w').write(s)
E3
  push_app 2  # mut:push-update
  case $PUSH_OUT in *PUSHED*) pr_release_wt "$WT" "$BR" "$H" ;; esac  # the last push: release the branch (pr_args.sh, P64)
  gh pr edit $N --title "$TITLE" >/dev/null
  echo "RESULT pr=$N head=$H (update)"; exit 0
fi
if [ -d "$WT" ]; then git worktree remove --force "$WT"; git branch -D "$BR" >/dev/null 2>&1; fi  # a refused earlier attempt, no PR
git worktree add -q -b "$BR" "$WT" "$CODE" || exit 1
if [ -n "$MM" ]; then
  git fetch -q origin main
  merge_main_with_drivers "$WT" origin/main -q || { echo "MERGE CONFLICT merging origin/main"; exit 1; }
  ( cd "$WT" && python3 tests/env_drift.py --drop-inherited "$(git -C "$WT" rev-parse origin/main)" >/dev/null 2>&1; if ! git diff --quiet; then git commit -qam "claims: drop the claims main already carries after the main merge"; fi )
  MH=$(git -C "$WT" rev-parse HEAD)
  PYTHONPATH="$PRT" python3 - "$B" "$MH" "$CODE" "$(git rev-parse origin/main)" <<'E2'
import sys; from head_note import prefix
p,H,C,M=sys.argv[1:5]; s=open(p).read()
s=prefix(s,"`%s` merges origin/main `%s` into the authored head `%s`, with no hand resolution.\n\n"%(H,M[:8],C))
open(p,'w').write(s)
E2
fi
# Never `$(push_app ...)`: the shell would wait on that subshell in the foreground, and an INT behind it.
push_app 2 > /dev/null; out=$PUSH_OUT  # mut:push-open
echo "$out" | cut -c1-200
N=$(echo "$out" | grep -oE 'pull request #[0-9]+' | head -1 | grep -oE '[0-9]+'); [ -n "$N" ] || exit 1
gh pr edit $N --title "$TITLE" >/dev/null
[ -n "${DRAFT:-1}" ] && gh pr ready $N --undo >/dev/null 2>&1
H=$(git -C "$WT" rev-parse HEAD)
case $PUSH_OUT in *PUSHED*) pr_release_wt "$WT" "$BR" "$H" ;; esac  # mut:hprelease
echo "RESULT pr=$N head=$H"
