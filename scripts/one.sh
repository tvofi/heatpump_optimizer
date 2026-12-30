#!/bin/bash
# one.sh <tree> <kernel> <out> <command...>: run in the tree on that kernel
t=$1 k=$2 o=$3; shift 3; cd $HOME/t/$t || exit 1
export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=tests/hastub:tests OPENBLAS_CORETYPE=$k; "$@" > $HOME/res/$o 2> $HOME/res/$o.err; echo "rc=$? $t $k $o"
[ -s $HOME/res/$o.err ] || rm -f $HOME/res/$o.err
