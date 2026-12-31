#!/bin/bash
# pins.sh DRAW.json REC LOGS JOBS FROM TO: pins FROM..TO-1, each worker in a checkout of its own
. $HOME/s.env; export M D=$1 REC=$2 L=$3 S; mkdir -p $L; cd $S/base
eval "$(bash .claude/hooks/session-start.sh --env-lines 2>/dev/null)"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=0 GOLDEN_MODE=drift GOLDEN_REF=origin/main
one() { w=$S/pw$2; [ -d $w ] || git worktree add -q --detach $w dfbf802919; PYTHONPATH=$w/tests:$w/tests/hastub python3 $S/h/pins.py ${M:-run} $D $1 $REC $w $L; }
export -f one; seq $5 $(($6-1)) | xargs -P $4 --process-slot-var=SLOT -I{} bash -c 'one {} $SLOT'
