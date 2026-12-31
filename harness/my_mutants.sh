#!/bin/bash
# my_mutants.sh <repo> <head sha> <harness dir> <out>: each mutant in a throw-away worktree, tests/features_inputs.py run against it
R=$1; S=$2; H=$3; O=$4; W=$(mktemp -d); mkdir -p $O
one() { git -C $R worktree add -q --detach $W/$1 $S && python3 $H/mutants_b.py $W/$1 $1 2>/dev/null || [ $1 = none ] || { echo "$1 NOT-APPLIED"; return; }
  (cd $W/$1 && PYTHONPATH=tests/hastub:tests:custom_components python3 tests/features_inputs.py > $O/m-$1.log 2>&1; echo "$1 rc=$? $(grep -cE '^ *FAIL|✗|\[FAIL' $O/m-$1.log) failed; $(tail -1 $O/m-$1.log | cut -c1-120)"); git -C $R worktree remove --force $W/$1; }
export -f one; export R S H O W
printf '%s\n' none never-ended judged-at-midnight always-fades storm-past-the-end calm-past-the-end live-one-repeats-too one-day-too-many no-short-guard | xargs -P 2 -I{} bash -c 'one {}'
