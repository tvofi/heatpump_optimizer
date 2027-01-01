#!/bin/bash
# run_fm.sh <tree> <script>: runs one test script in a tree copy, pinned to one BLAS thread. Used for the production mutation of D5-s10-01.
cd "$HOME/work/trees/$1" || exit 2
export PYTHONPATH=tests/hastub OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 TMPDIR=$(mktemp -d) PATH=$HOME/venv-ci/bin:$PATH
s=$SECONDS; python3 "$2"; echo "EXIT $? after $((SECONDS-s)) s load $(cut -d' ' -f1 /proc/loadavg)"
