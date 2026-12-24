#!/bin/bash
# sweep.sh <tag> <root> <arms> <seeds> <labels>: per kernel x label, 4 at once; summary
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1; cd $HOME/pr; rm -f s-$1-*.json
for L in $5; do for k in ${KERN:-Haswell SkylakeX}; do echo "$k $L $(echo $L | tr / _)"; done; done |
 xargs -P ${P:-4} -L1 sh -c 'OPENBLAS_CORETYPE=$0 python3 arms.py '$2' $HOME/pr/s-'$1'-$0-$2.json $1 '$3' '$4' '$PLANS' >/dev/null 2>s-'$1'-$0-$2.err || tail -3 s-'$1'-$0-$2.err'
python3 sum.py s-$1-*.json
