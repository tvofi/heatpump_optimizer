#!/bin/bash
# cov.sh OUT SCRIPT...: a second whole recorded run each, traced per block
. $HOME/s.env; O=$1; shift; mkdir -p $O; cd $S/base
eval "$(bash .claude/hooks/session-start.sh --env-lines 2>/dev/null)"
export S O COVERAGE_CORE=ctrace PYTHONPATH=$PWD/tests:$PWD/tests/hastub:$S/pylib OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 GOLDEN_MODE=drift GOLDEN_REF=origin/main
printf '%s\n' "$@" | xargs -P ${P:-1} -I{} sh -c 'python3 $S/h/lane.py whole tests/{}.py --rec $O/{}.json --cov $O/{}.cov.json > $O/{}.txt 2>&1; echo "{} rc=$? $(tail -1 $O/{}.txt)" >> $O/summary.log'
