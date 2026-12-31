#!/bin/bash
# watch.sh OLDREC OUT SCRIPT...: second recording, side by side
. $HOME/s.env; R=$1 O=$2; shift 2; mkdir -p $O; cd $S/base
eval "$(bash .claude/hooks/session-start.sh --env-lines 2>/dev/null)"
export S O R PYTHONPATH=$PWD/tests:$PWD/tests/hastub OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=0 GOLDEN_MODE=drift GOLDEN_REF=origin/main
printf '%s\n' "$@" | xargs -P 4 -I{} sh -c 'python3 $S/h/lane.py whole tests/{}.py --rec $O/{}.json --watch $R/{}.json > $O/{}.txt 2>&1; echo "{} rc=$? $(tail -1 $O/{}.txt)" >> $O/summary.log'
