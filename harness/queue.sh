#!/bin/bash
# queue.sh: every part of the comparison, four at a time; output out/parts/<name>_<tree>.<part>
H=$(cd "$(dirname "$0")" && pwd); O=$H/../out; P=$O/parts; mkdir -p $P; export OPENBLAS_NUM_THREADS=1 PYTHONPATH=tests/hastub:tests:custom_components H P
one() { # name tree part env args...
  local f=$P/$1_$2.$3 t=$2; shift 3; cd $HOME/w/$t && env "$@" > $f 2> $f.err; [ -s $f.err ] || rm -f $f.err; }
export -f one
{ for i in 0 1 2 3; do for t in prev pprev; do echo "cells $t $i A=$((i*2)) B=$((i*2+2)) python3 $H/cells_part.py"; done; done
  for t in prev pprev; do echo "cert $t 0 X=1 python3 $H/cert_cells.py"; done
  for i in 0 1 2 3; do for t in prev pprev; do for c in Haswell SkylakeX; do echo "gap$c $t $i OPENBLAS_CORETYPE=$c python3 $H/cert_gap.py $i 4"; done; done; done
  for i in $(seq 0 19); do for t in prev pprev; do echo "hot $t $(printf %02d $i) MODE=hot python3 $H/solves.py $((i*10)) $((i*10+10))"; done; done
  for i in $(seq 0 7); do for t in base speed; do echo "bits $t $(printf %02d $i) MODE=bits python3 $H/solves.py $((10+i*4)) $((14+i*4))"; done; done
  for i in $(seq 0 7); do for t in base speed; do echo "walks $t $(printf %02d $i) X=1 python3 $H/walks.py $((80+i*30)) $((110+i*30))"; done; done
} | xargs -P4 -I{} bash -c 'one {}'
echo queue finished
