#!/bin/bash
# covrun.sh <core> <n> <script>: one coverage run of a test script in its own clone
core=$1; n=$2; s=$3; D=$HOME/cov/$s-$core-$n; rm -rf $D; mkdir -p $D/site $D/data
git clone -q --shared $HOME/wt/p1 $D/t 2>/dev/null; cd $D/t && git checkout -q --detach 430714481c99de2eef2e303b38a328775a0bb54e
printf 'try:\n    import coverage\nexcept ImportError:\n    pass\nelse:\n    coverage.process_startup()\n' > $D/site/sitecustomize.py
printf '[run]\nparallel = True\nrelative_files = True\ndata_file = %s\nsource = %s\n' $D/data/.coverage $D/t/custom_components/heatpump_optimizer > $D/rc
export COVERAGE_PROCESS_START=$D/rc COVERAGE_CORE=$core PYTHONPATH=$D/site:$D/t/tests:$D/t/tests/hastub OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 HPO_PLANDATA=$D/pd.json
unset GITHUB_TOKEN GH_TOKEN
a=$(date +%s); $HOME/cov/v/bin/python tests/$s.py > $D/log 2>&1; rc=$?; b=$(date +%s)
env -u COVERAGE_PROCESS_START $HOME/cov/v/bin/python -m coverage combine --rcfile=$D/rc > $D/comb 2>&1
env -u COVERAGE_PROCESS_START $HOME/cov/v/bin/python -m coverage json --rcfile=$D/rc -o $D/c.json >> $D/comb 2>&1
echo "$s $core $n rc=$rc wall=$((b-a))" >> $HOME/cov/runs.txt
