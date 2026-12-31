#!/bin/bash
# tools_on_main.sh <repo>: main's own scripts commit in a throwaway repository, as they are and with the table's change, under each name a seat can have.
# Per row: author | committer of each commit, and what update_pr.sh:185 says of it.
set -u; HERE=$(cd "$(dirname "$0")" && pwd); W=$(mktemp -d); trap 'rm -rf "$W"' EXIT
M=70032254+tvofi@users.noreply.github.com; REPO=$1; S=tools/audit/seat
export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1
unset GIT_AUTHOR_NAME GIT_COMMITTER_NAME GIT_AUTHOR_EMAIL GIT_COMMITTER_EMAIL HPO_SEAT_ID CLAUDE_CODE_REMOTE_SESSION_ID CLAUDE_CODE_SESSION_ID
for t in now new; do mkdir -p "$W/$t/$S" "$W/$t/tools/ci" "$W/$t/.claude/hooks"; cp "$HERE/seats.py" "$W/$t/tools/ci/"
  for f in delivery_row.sh pr_args.sh handoff_push.sh update_pr.sh hpo_exec.sh remerge_main.sh cloud-setup.sh; do git -C "$REPO" show "origin/main:$S/$f" > "$W/$t/$S/$f"; done
  git -C "$REPO" show origin/main:.claude/hooks/session-start.sh > "$W/$t/.claude/hooks/session-start.sh"; done
# the change: every fixed `tvofi` name becomes $(name of the seat); update_pr.sh compares with the name its own merge used
N='"$(python3 -I "$SEATS_PY" name tvofi)"'
sed -i -E "s#(GIT_(AUTHOR|COMMITTER)_NAME)=\"?tvofi\"?#\1=$N#g; s#user\.name=tvofi#user.name=$N#g; s#--author='tvofi <([^>]*)>'#--author=\"\$(python3 -I \"\$SEATS_PY\" name tvofi) <\1>\"#; s#(--format=%an\)\") = tvofi \]#\1 = $N ]#" "$W/new/$S"/*.sh
export SEATS_PY=$W/new/tools/ci/seats.py
bad=0
row() { # <label> <tree> <env...>
  local l=$1 t=$2; shift 2; local d=$W/r$RANDOM; git init -q -b main "$d"
  ( cd "$d"; G() { GIT_AUTHOR_NAME=x GIT_COMMITTER_NAME=x GIT_AUTHOR_EMAIL=x@x GIT_COMMITTER_EMAIL=x@x git "$@"; }
    mkdir -p tests tools/merge; echo pass > tests/env_drift.py; echo pass > tools/merge/ledger_merge.py; echo a > a; git add .; G commit -qm base; git checkout -q -b fix; echo b > b; git add b; G commit -qm b; git checkout -q main; echo c > c; git add c; G commit -qm c; git checkout -q fix )
  out=$(cd "$d"; env "$@" T="$W/$t/$S" bash -c '
    show() { git log -1 --format="  $1: %an | %cn"; }
    grab() { sed -n "/^$2() {/,/^}/p" "$T/$1"; }
    eval "$(grab delivery_row.sh write_row)"; eval "$(grab delivery_row.sh commit_row)"; ROW_DIR=dev; eval "$(grab pr_args.sh merge_main_with_drivers)"
    commit_row . 7 row >/dev/null; show "delivery_row.sh commit_row    "
    pre=$(sed -nE "219s/.*then (GIT_AUTHOR_NAME.*) git commit.*/\1/p" "$T/handoff_push.sh"); echo d >> a; eval "$pre git commit -qam claims"; show "handoff_push.sh:219           "
    git checkout -q -b up; pre=$(sed -nE "201s/.*&& (GIT_AUTHOR_NAME.*) merge_main_with_drivers.*WT\" \"\\\$CODE.*/\1/p" "$T/handoff_push.sh"); [ -n "$pre" ] || echo "  NO LINE 201"
    eval "$pre merge_main_with_drivers . main --no-ff -q" >/dev/null; show "handoff_push.sh:201           "
    git reset -q --hard HEAD^; ( eval "$(sed -n 31p "$T/remerge_main.sh")"; merge_main_with_drivers . main --no-ff -q >/dev/null ); show "remerge_main.sh:31            "
    git reset -q --hard HEAD^; unset GIT_AUTHOR_NAME; merge_main_with_drivers . main --no-ff -q >/dev/null; show "update_pr.sh, open_pr.sh merge"
    chk=$(sed -n 185p "$T/update_pr.sh"); if ( eval "$chk" ) >/dev/null; then echo "  update_pr.sh:185 accepts its own merge"; else echo "  update_pr.sh:185 REFUSES its own merge"; fi
    git -c user.name=Other -c user.email=o@o commit -q --allow-empty --author="Other <o@o>" -m o; if ( eval "$chk" ) >/dev/null; then echo "  update_pr.sh:185 ACCEPTS another name"; else echo "  null: another name is refused"; fi' 2>&1)
  printf '%s, %s\n%s\n' "$t" "$l" "$out"
}
ID="CLAUDE_CODE_SESSION_ID=cse_local"; H=$(env $ID python3 -I "$SEATS_PY" me)
for t in now new; do
  row "no session, no name set" $t A=1
  for b in tvofi hpo-fixer; do row "hook gives '$b <hash>'" $t $ID GIT_AUTHOR_NAME="$b $H" GIT_COMMITTER_NAME="$b $H" GIT_AUTHOR_EMAIL=$M GIT_COMMITTER_EMAIL=$M; done
done > "$W/out"; cat "$W/out"
bad=$(sed '1,/^new, hook/{/^new, hook/!d}' "$W/out" | grep ' | ' | grep -cvE "(tvofi|hpo-fixer) $H \| (tvofi|hpo-fixer) $H\$")
echo "with the change, commits lacking the hash in a seat's session: $bad"
echo "hpo_exec.sh --env-only, now / new:"; for t in now new; do env HPO_SEAT_ID=9759c17b-1111 HPO_STATE_DIR="$W" HPO_REPO="$W" bash "$W/$t/$S/hpo_exec.sh" --env-only 2>&1 | grep GIT_AUTHOR || echo "NOT PRINTED"; done
echo "== bare_names.py, now / with the change:"; for t in now new; do python3 -I "$HERE/bare_names.py" "$REPO" origin/main "$W/$t" | tail -1; done
echo "== the hook's lines"
. "$HERE/hook_lines.sh"; mkdir -p "$W/box/venv-ci"; git init -q "$W/c"; cd "$W/c"
h() { local l=$1; shift; printf '%s: ' "$l"; ( export "$@"; eval "$(seat_name_lines "$SEATS_PY")"; echo "${GIT_AUTHOR_NAME:-(nothing written)} <${GIT_AUTHOR_EMAIL:-}>" ); }
L=HPO_PREFIX=$W/none; C=HPO_PREFIX=$W/box
h "cloud seat, name already set by the box's setup" $C GIT_AUTHOR_NAME=hpo-fixer CLAUDE_CODE_REMOTE_SESSION_ID=cse_later
h "cloud seat, an earlier session's hash already set" $C GIT_AUTHOR_NAME="hpo-fixer 000000000000" CLAUDE_CODE_REMOTE_SESSION_ID=cse_later
h "cloud seat, a runner's default name" $C GIT_AUTHOR_NAME=Claude CLAUDE_CODE_REMOTE_SESSION_ID=cse_later
h "null: a contributor's clone" $L $ID
git config user.email $M
for b in tvofi hpo-fixer; do git config user.name $b; h "local seat, configured as $b" $L $ID; done
h "null: no session id" $L A=1
echo "--- '--env-lines' on main after the hook has named the seat (a seat types it in each call):"
( export GIT_AUTHOR_NAME="hpo-fixer $H" HPO_PREFIX=$W/box $ID; cd "$W/now"; eval "$(sed -n '/^env_lines() {/,/^}/p' .claude/hooks/session-start.sh)"
  git -C "$REPO" show origin/main:tests/throwaway_git.sh > "$W/tg" 2>/dev/null; mkdir -p tests; cp "$W/tg" tests/throwaway_git.sh
  eval "$(env_lines)"; echo "now: $GIT_AUTHOR_NAME"; cd "$W/c"; eval "$(seat_name_lines "$SEATS_PY")"; echo "with the new lines last: $GIT_AUTHOR_NAME" )
