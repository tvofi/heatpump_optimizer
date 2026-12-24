#!/bin/bash
# Reviewer's arm: a bus ref already holds a line the strict guard refuses; the next CLEAN verdict is appended with the head's own
# append_commit (cut from bus.sh by sed). Local bare repository, no network transport. argv: checkout
set -u; WT=$1; T=$(mktemp -d); export GIT_ALLOW_PROTOCOL=file ROOT=$WT REMOTE=origin GIT_CONFIG_GLOBAL=/dev/null
export GIT_AUTHOR_NAME=t GIT_COMMITTER_NAME=t GIT_AUTHOR_EMAIL=1+t@users.noreply.github.com GIT_COMMITTER_EMAIL=1+t@users.noreply.github.com
sed -n '/^append_commit() {/,/^}/p' "$WT/tools/audit/seat/bus.sh" > "$T/f.sh"
sed 's/--commits "$c" --strict/--commits "$c" --strict ${tip:+--over "$tip"}/' "$T/f.sh" > "$T/g.sh"
git init -q --bare "$T/o.git"; git init -q -b main "$T/c"; cd "$T/c"; git remote add origin "$T/o.git"
echo ok > a; git add a; git commit -qm base; git push -q origin main; git fetch -q
mk() { printf '%s\n' "$1" > "$T/log"; printf '100644 blob %s\trun.log\n' "$(git hash-object -w "$T/log")" | git mktree; }
seed() { git push -q origin "$(git commit-tree "$(mk "$2")" -m "round 1"):refs/heads/verdict/$1"; }
arm() { if append_commit verdict "$2" "$(mk "$3")" "verdict: #$2" >/dev/null 2>"$T/e"; then echo "$1: SENT"; else echo "$1: refused ($(grep -m1 -oE 'CONTENT [a-z-]+' "$T/e"))"; fi; }
uid="at /tmp/claude-""501/x"; mail="by someone@""mail.se"
. "$T/f.sh"
seed 1 "clean one"; arm "round 2 clean, round 1 clean (null)" 1 "clean two"
seed 2 "$uid"; arm "round 2 clean, round 1 holds a scratch root" 2 "clean two"
seed 3 "$mail"; arm "round 2 clean, round 1 holds an address" 3 "clean two"
. "$T/g.sh"
seed 4 "$uid"; arm "with --over the ref's tip: round 2 clean, round 1 holds a scratch root" 4 "clean two"
arm "with --over the ref's tip: round 3 adds an address" 4 "$mail"
rm -rf "${T:?}"
