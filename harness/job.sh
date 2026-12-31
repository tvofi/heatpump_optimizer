#!/bin/bash
# job.sh REPO HEAD BASE PATCH: the mutation job's drive command on one head, without and with part 5.
set -u
cd $1
for arm in before after; do
  t=$HOME/proof/job-$arm; git worktree add -q --detach $t $2
  cd $t
  [ $arm = after ] && { git apply --3way $4 && git -c user.name=t -c user.email=t@invalid commit -qam part5; }
  s=$(date +%s)
  PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --scripts tests/features_actuation.py --base $3 --jobs 3 --budget-minutes 120 > $HOME/proof/job-$arm.log 2>&1
  echo "arm=$arm rc=$? seconds=$(($(date +%s)-s))"
  cd $1
done
