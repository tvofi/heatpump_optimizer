#!/bin/bash
# Reviewer's arm for the two halves the orchestrator asked about. argv: checkout. Local clones only, no network transport.
set -u; WT=$1; T=$(mktemp -d); export GIT_ALLOW_PROTOCOL=file GIT_CONFIG_GLOBAL=/dev/null
export GIT_AUTHOR_NAME=t GIT_COMMITTER_NAME=t GIT_AUTHOR_EMAIL=1+t@users.noreply.github.com GIT_COMMITTER_EMAIL=1+t@users.noreply.github.com
h=$(git -C "$WT" rev-parse HEAD); git init -q --bare "$T/o.git"; git clone -q --no-checkout --shared "$WT" "$T/c" 2>/dev/null; cd "$T/c"; git checkout -q --detach "$h"; git remote set-url origin "$T/o.git"
st() { [ -x .git/hooks/pre-push ] && echo installed || echo absent; }
echo "A pre-push before the self-test: $(st)"; before=$(git config --local --list | sort | md5sum)
timeout 90 bash .claude/hooks/session-start.sh --self-test >"$T/log" 2>&1; echo "A self-test rc=$?; pre-push after it: $(st); clone config changed: $([ "$before" = "$(git config --local --list | sort | md5sum)" ] && echo no || echo yes)"
rm -f .git/hooks/pre-push; timeout 60 bash .claude/hooks/session-start.sh >/dev/null 2>&1; echo "A null: an ordinary session start leaves it: $(st)"
git checkout -q --orphan z; git rm -rqf . ; printf 'at /%s/alice/x\n' home > l; git add l; git commit -qm x
if git push -q origin HEAD:refs/heads/z 2>"$T/e"; then echo "B checkout without the guard: SENT, and says: $(tail -1 "$T/e" | cut -c1-160)"; else echo "B checkout without the guard: refused"; fi
c=$(git rev-parse HEAD); git push -q --no-verify origin :refs/heads/z  # else the leak is published and rightly sent
git checkout -qf --detach "$h"
if git push -q origin "$c:refs/heads/z2" 2>"$T/e"; then echo "B null, checkout with it: SENT"; else echo "B null, checkout with it: refused ($(grep -m1 -oE 'CONTENT [a-z-]+' "$T/e"))"; fi
rm -rf "${T:?}"
