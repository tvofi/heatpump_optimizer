#!/bin/bash
# run.sh <main sha> <branch sha> [python]: four tariff scenarios of tests/stress.py, solved by each commit's own code, and
# each commit's plans priced with both commits' final objective. Run from a checkout that holds both commits.
set -eu
here=$(cd "$(dirname "$0")" && pwd); P=${3:-python3}; W=$(mktemp -d)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
fill() { mkdir "$W/$1"; git archive "$2" custom_components $(git ls-tree --name-only "$2" tests/ | grep -E '\.py$|\.json$|hastub$|golden$') | tar x -C "$W/$1"; }
fill M "$1"; fill B "$2"
echo "main's code"; "$P" "$here/yard.py" "$W/M" "$W/M1.json" | tail -4
echo "the branch's code; 'theirs' is main's plan at the branch's price"; "$P" "$here/yard.py" "$W/B" "$W/B1.json" "$W/M1.json" | tail -4
echo "main's code; 'theirs' is the branch's plan at main's price"; "$P" "$here/yard.py" "$W/M" "$W/M2.json" "$W/B1.json" | tail -4
