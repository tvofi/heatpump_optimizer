#!/bin/bash
# HPO_TREE = checkout of main (needs numpy, scipy). One output file per house; synthetic houses only.
set -u; cd "$(dirname "$0")"; export JOBS="${JOBS:-$(nproc)}" OMP_NUM_THREADS=1; mkdir -p out
for n in ${@:-3 5 8 9 1 2 4 6 7 10}; do python3 sens.py "$n" > "out/house-$n.jsonl" 2> "out/house-$n.err"; echo "house $n rc=$? rows=$(wc -l < out/house-$n.jsonl)"; done
echo done
