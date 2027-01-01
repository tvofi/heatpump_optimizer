#!/bin/bash
# v01_drift.sh: does env_drift.py --all see the D5-s10-01 mutant (valve_store.py:243 sure*3.0)? Runs in the clone g01 against the baseline commit.
cd "$HOME/work/trees/g01" || exit 2; export PYTHONPATH=tests/hastub OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PATH=$HOME/venv-ci/bin:$PATH
python3 tests/env_drift.py --all 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; echo "EXIT $?"
