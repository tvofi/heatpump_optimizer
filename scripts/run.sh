#!/bin/bash
# run.sh <tree> <kernel|default> <out> <spec> [NPY_DISABLE]: one arm
cd "$HOME/t/$1" || exit 1
export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=tests/hastub:tests OPENBLAS_CORETYPE=$2; [ "$2" != default ] || unset OPENBLAS_CORETYPE
[ -z "${5:-}" ] || export NPY_DISABLE_CPU_FEATURES="$5"
python3 $HOME/res/scripts/m.py "$1/$2${5:+/npy-}" "$4" > $HOME/res/$3 2> $HOME/res/$3.err; echo "rc=$? $1 $2 $3"; [ -s $HOME/res/$3.err ] || rm -f $HOME/res/$3.err
