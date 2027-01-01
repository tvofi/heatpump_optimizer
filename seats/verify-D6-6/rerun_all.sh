#!/bin/bash
# V1: the finder's run_checks.py once per document finding, base and --perturb, two documents at a time.
# run: bash rerun_all.sh <outdir>   (from the tree root)
export PYTHONPATH=tests/hastub; O=$1; mkdir -p $O; H=dev/audit/rounds/round13/D6/s5/run_checks.py
python3 - <<'P' > $O/list
import json,os
for x in json.load(open(os.environ['HOME']+'/FINDINGS.json')):
    if 'run_checks.py' in x['evidence']['command']: print(x['id'], x['evidence']['command'].split('--file ')[1].split()[0])
P
one(){ python3 $H --file "$2" --mismatch > $O/$1.base 2>&1; echo "rc=$?" >> $O/$1.base
       python3 $H --file "$2" --perturb > $O/$1.pert 2>&1; echo "rc=$?" >> $O/$1.pert; }
export -f one; export O H
xargs -a $O/list -P 2 -L 1 bash -c 'one "$0" "$1"'
echo ALLDONE
