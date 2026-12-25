#!/bin/bash
# HPO_TREE = checkout of main (needs numpy, scipy). One output file per house; synthetic houses only.
set -u; cd "$(dirname "$0")"; export JOBS="${JOBS:-$(nproc)}" OMP_NUM_THREADS=1; mkdir -p out
python3 refit_vs_past.py > out/refit-vs-past.txt 2> out/refit-vs-past.err; echo "refit rc=$?"
for n in ${@:-3 5 8 9 1 2 4 6 7 10}; do python3 sens.py "$n" > "out/house-$n.jsonl" 2> "out/house-$n.err"; echo "house $n rc=$? rows=$(wc -l < out/house-$n.jsonl)"; done
for n in ${@:-1 2 5 6 7 8 10 4 9 3}; do python3 trysteer.py "$n" > "out/try-$n.jsonl" 2> "out/try-$n.err"; echo "try $n rc=$? rows=$(wc -l < out/try-$n.jsonl)"; done
python3 judge_try.py out/try-*.jsonl > out/try-verdict.txt 2>&1
echo done
