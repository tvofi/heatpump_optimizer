#!/bin/bash
# runall.sh <outdir> <jobs> <script...>: run test scripts on a snapshot of the tree, each to its own log
O=$1; J=$2; shift 2; rm -rf $O; mkdir -p $O; W=$HOME/snap-$(basename $O)
rm -rf $W; mkdir $W; cd $REPO
git worktree prune; git worktree add -q --detach -f $W HEAD; git diff --binary HEAD | git -C $W apply --whitespace=nowarn 2>/dev/null
git ls-files -o --exclude-standard | while read -r f; do mkdir -p $W/$(dirname "$f"); cp "$f" "$W/$f"; done
cd $W; export PYTHONPATH=tests/hastub
printf '%s\n' "$@" | xargs -P $J -I{} bash -c 's=$(date +%s); timeout 1500 python3 tests/{}.py > '$O'/{}.log 2>&1; echo "{} rc=$? $(( $(date +%s)-s ))s" >> '$O'/summary'
touch $O/done
