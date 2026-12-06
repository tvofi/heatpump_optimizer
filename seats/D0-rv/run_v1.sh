#!/bin/bash
# V1 runner: race.py at a tree, private out dir. usage: run_v1.sh <tree> <tag> <cell>...
tree=$1; tag=$2; shift 2
export D0S1_OUT=$HOME/rv-D0/seat/out-$tag; mkdir -p $D0S1_OUT
cd $tree
for c in "$@"; do
  PYTHONPATH=tests/hastub /opt/hpo/venv-ci/bin/python3 dev/audit/rounds/round11/D0/s1/race.py --cell $c > $D0S1_OUT/$(echo $c | tr / _).log 2>&1
  echo "DONE $tag $c rc=$?"
done
