#!/bin/bash
# lane.sh <worktree> <mutant>...
wt=$1; shift
for m in "$@"; do
  WT=$wt python3 $HOME/mut/drive.py tests/features.py $m > $HOME/mut/feat_$m.txt 2>&1
done
echo done > $HOME/mut/lane_$(basename $wt).done
