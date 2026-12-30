#!/bin/bash
# lines "<name> <tree> <part> <env and command>", four at a time; output out/<name>_<tree>.<part>
export P=$HOME/w/out OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=tests/hastub:tests:custom_components PATH=/opt/hpo/venv-ci/bin:$PATH
one() { set -f; local f=$P/$1_$2.$3 t=$2 a=$(date +%s); shift 3; cd $HOME/w/$t && env "$@" > $f 2> $f.err; local rc=$?; [ -s $f.err ] || rm -f $f.err; echo "${f##*/} rc=$rc $(( $(date +%s)-a ))s"; }
export -f one; xargs -P${N:-4} -I{} bash -c 'one {}'
