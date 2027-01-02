#!/bin/bash
# Resumable shard driver: a shard is skipped when its .done marker exists.
cd "$(dirname "$0")"
ROOT="$(git rev-parse --show-toplevel)"
export PYTHONPATH="$ROOT/tests/hastub"
PY="$HOME/venv-ci/bin/python3"
run() { mode=$1; hz=$2; i=$3; k=$4
  tag="${mode}_${hz}h_${i}of${k}"
  [ -f results/$tag.done ] && return
  "$PY" m4_m5_grid.py --mode $mode --horizons $hz --shard $i/$k --out results/$tag.jsonl > results/$tag.log 2>&1
  echo $? > results/$tag.done
}
export -f run; export PY
{ for i in $(seq 0 15); do echo grid 48 $i 16; done
  for i in 0 1 2 3; do echo flat 24 $i 4; echo flat 48 $i 4; done; } | xargs -P4 -L1 bash -c 'run $0 $1 $2 $3'
