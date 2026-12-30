#!/bin/bash
# scripts.sh <tree> <tag> <test files...>: a tree's own test scripts side by side, as tests/run.sh sets them up
t=$1; tag=$2; shift 2; cd "$HOME/w/$t"; export PYTHONPATH="$PWD/tests:$PWD/tests/hastub" OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
for s in "$@"; do ( python3 "tests/$s.py" > "$HOME/res/$tag-$s.log" 2>&1; echo "EXIT $?" >> "$HOME/res/$tag-$s.log" ) & done; wait; touch "$HOME/done-$tag"
