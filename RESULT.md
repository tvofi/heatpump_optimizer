head=unknown
target=unknown
main=unknown
tree=unknown
fetch rc=0: bash -c git fetch -q --unshallow --tags origin 2>/dev/null; git fetch -q origin +refs/heads/main:refs/remotes/origin/main && git fetch -q origin refs/heads/handoff/r12-fix-4809-w2b
checkout rc=0: git checkout -q --detach 5a7fd4e2
VERDICT: RUNNING checkout
