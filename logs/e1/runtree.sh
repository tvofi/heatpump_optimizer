#!/bin/bash
# runtree.sh <id|null> script...: a scratch copy of the worktree (tests, package copied; rest linked), patched, tests run
i=$1; shift; O=A4/exp/e1; W=A4/wt
S=TMP$i
rm -rf $S; mkdir -p $S
for f in $W/* $W/.[a-z]*; do n=$(basename $f); case $n in .git) ;; tests|custom_components) cp -a $f $S/;; *) ln -s $f $S/$n;; esac; done
[[ $i = null* ]] || python3 $O/apply.py $i $S || exit 1
PYTHONDONTWRITEBYTECODE=1 bash A4/out/runtests.sh $S $O/logs/$i "$@" > /dev/null
touch $O/logs/$i/done
