#!/bin/bash
# times.sh <rounds> <out> <fixture...> -- trees in $TREES, one at a time, interleaved, so that a change of the box's speed meets all of them
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_CORETYPE=Haswell
n=$1; out=$2; shift 2; : > $out
for i in $(seq $n); do for h in "$@"; do for t in ${TREES:-ref main head cut}; do (cd $HOME/t/$t && python3 $HOME/w/loop.py time $h $HOME/w/memo-$t 2>/dev/null | tail -1 >> $out); done; done; done
touch $out.done
