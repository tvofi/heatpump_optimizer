#!/bin/bash
# publish.sh MSG : orphan commit of scratchpad/pub/* onto refs/heads/r12pre/find/D3-k3
set -e
P=/tmp/claude-0/-home-user-heatpump-optimizer/7b7341bd-1348-5ed1-9bd0-694b8d49db42/scratchpad/pub
cd /home/user/heatpump_optimizer
export GIT_INDEX_FILE=$(mktemp -u)
for f in $(cd $P && find . -type f | sed 's|^\./||'); do
  h=$(git hash-object -w "$P/$f"); git update-index --add --cacheinfo 100644,$h,"$f"
done
T=$(git write-tree); rm -f $GIT_INDEX_FILE
C=$(git commit-tree $T -m "$1")
REF=refs/heads/r12pre/find/D3-k3
OLD=$(git ls-remote origin $REF | cut -f1)
for i in 1 2 3 4; do
  if git push --force-with-lease=$REF:$OLD origin $C:$REF; then echo pushed $C; exit 0; fi; sleep $((2**i))
done
exit 1
