#!/bin/bash
# carry.sh REC OUT COMMIT:SCRIPT...: lanes of an edited script by main's recording, against that commit's own whole run
. $HOME/s.env; R=$1 O=$2; shift 2; mkdir -p $O; export PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONUNBUFFERED=1 GOLDEN_MODE=drift GOLDEN_REF=origin/main
for x in "$@"; do c=${x%%:*} s=${x#*:}; w=$S/cw-$c; [ -d $w ] || git -C $S/base worktree add -q --detach $w $c; mkdir -p $O/$c; cp $R/$s.json $O/$c/
 cd $w; PYTHONPATH=$w/tests:$w/tests/hastub python3 $S/h/lane.py whole tests/$s.py --rec $O/$c/own-$s.json > $O/$c/$s.txt 2>&1
 echo "== $c $(tail -1 $O/$c/$s.txt | cut -c1-40) $(python3 $S/h/lane.py plan tests/$s.py --rec $R/$s.json --n 2 | grep CARR)"; python3 $S/h/trial.py lanes $O/$c $O/$c/l 2 ${J:-1} $s; done
