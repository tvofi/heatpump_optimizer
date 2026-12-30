#!/bin/bash
# suites.sh <tree> <out dir>: the four scripts side by side, one BLAS thread each; rc and last line of each
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONPATH=tests/hastub; cd "$1"
for s in features_actuation features_dhw guard_pins features_model; do ( python3 tests/$s.py > "$2/suite-$s.txt" 2>&1; echo "rc $?" >> "$2/suite-$s.txt" ) & done; wait
