#!/bin/bash
# Resume of the 4 grid-48h shards killed by an environment restart (rc 143).
cd "$(dirname "$0")"
export PYTHONPATH="$(git rev-parse --show-toplevel)/tests/hastub"
PY="$HOME/venv-ci/bin/python3"
for i in 10 11 14 15; do echo $i; done | xargs -P3 -I{} bash -c "$PY m4_m5_grid.py --mode grid --horizons 48 --shard {}/16 --skip-from results/grid_48h_{}of16.jsonl --out results/grid_48h_{}of16_resume.jsonl > results/grid_48h_{}of16_resume.log 2>&1; echo \$? > results/grid_48h_{}of16_resume.done"
