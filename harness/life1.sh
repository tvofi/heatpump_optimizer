#!/bin/bash
# life1.sh TREE HOUSE DAY SEED [HOURS]: one life, output out/lives/
H=$(cd "$(dirname "$0")" && pwd); O=$H/../out/lives; mkdir -p $O $HOME/run/lock; k=probe; case "$1:$2" in head:field*) k=plan;; esac
o=$O/$1_$2_$3_$4; a=$(date +%s); cd $H
WARM=${WARM:-12} HOURS=${5:-96} EVERY=60 OPENBLAS_NUM_THREADS=1 SEED=$k python3 life5.py $HOME/w/$1 $2 $3 typical $4 > $o.json 2> $o.err; rc=$?
[ -s $o.err ] || rm -f $o.err; echo "$1 $2 $3 $4 rc=$rc $(( $(date +%s)-a ))s" >> $H/../out/lives.log
