#!/bin/bash
# jobs.sh: reads "<name> <tree> <part> <env and command>" lines, four at a time; output out/parts/<name>_<tree>.<part>
H=$(cd "$(dirname "$0")" && pwd); P=$H/../out/parts; mkdir -p $P; export H P OPENBLAS_NUM_THREADS=1 PYTHONPATH=tests/hastub:tests:custom_components
one() { set -f; local f=$P/$1_$2.$3 t=$2 a=$(date +%s); shift 3; cd $HOME/w/$t && env "$@" > $f 2> $f.err; local rc=$?; [ -s $f.err ] || rm -f $f.err; echo "$(date -u +%T) ${f##*/} rc=$rc $(( $(date +%s)-a ))s"; }
export -f one; xargs -P4 -I{} bash -c 'one {}'
