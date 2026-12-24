#!/bin/bash
# Reviewer's arm: the head's own append_commit (cut from bus.sh by sed) pushes an evidence file naming a made-up home
# to a local bare repository, without and with the pre-push hook. No network transport.
set -u; WT=$1; T=$(mktemp -d); export GIT_ALLOW_PROTOCOL=file ROOT=$WT REMOTE=origin GIT_CONFIG_GLOBAL=/dev/null
export GIT_AUTHOR_NAME=t GIT_COMMITTER_NAME=t GIT_AUTHOR_EMAIL=1+t@users.noreply.github.com GIT_COMMITTER_EMAIL=1+t@users.noreply.github.com
sed -n '/^append_commit() {/,/^}/p' "$WT/tools/audit/seat/bus.sh" > "$T/f.sh"; . "$T/f.sh"
git init -q --bare "$T/o.git"; git init -q -b main "$T/c"; cd "$T/c"; git remote add origin "$T/o.git"
echo ok > a; git add a; git commit -qm base; git push -q origin main; git fetch -q
tree() { printf 'at /%s/%s/x %s\n' home alice "$1" > "$T/log"; printf '100644 blob %s\trun.log\n' "$(git hash-object -w "$T/log")" | git mktree; }
arm() { if append_commit review "$2" "$(tree "$2")" "verdict: #$2" >/dev/null 2>"$T/e"; then echo "$1: SENT"; else echo "$1: refused ($(grep -m1 -oE 'CONTENT [a-z-]+' "$T/e"))"; fi; }
arm "bus append_commit, no hook in the clone" 1
mkdir -p tools/audit/seat; cp "$WT"/tools/audit/seat/{content_guard,ref_privacy}.py tools/audit/seat/; python3 -I tools/audit/seat/content_guard.py --install
arm "bus append_commit, hook installed" 2
git worktree add -q --detach "$T/old" main; cd "$T/old"
arm "bus append_commit, hook installed, checkout without the guard" 3
c=$(cd "$T/c"; git commit-tree "$(tree 4)" -p main -m m); python3 -I "$WT/tools/audit/seat/ref_privacy.py" guard --ref review/4 --commits "$c" --strict -C "$T/c" >/dev/null 2>&1; echo "control: the guard with --commits on such a tree: rc=$?"
rm -rf "${T:?}"
