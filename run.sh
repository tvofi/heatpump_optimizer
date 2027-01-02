#!/bin/bash
# run.sh <tree> <script> [args]: one probe in one tree, quiet and limited.
here=$(cd "$(dirname "$0")" && pwd)
tree=$here/$1; s=$2; shift 2
cd "$tree" || exit 1
export PYTHONPATH="$tree/tests:$tree/tests/hastub:$tree/custom_components" OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
exec nice -n 10 timeout 1500 "${PYTHON:-python3}" -u "$here/$s" "$@"
