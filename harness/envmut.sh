#!/bin/bash
# envmut.sh FILE LINE KIND [NTH] : commit the mutant on the baseline in a scratch worktree, run env_drift --all baseline
set -u
S=/tmp/claude-0/-home-user-heatpump-optimizer/7b7341bd-1348-5ed1-9bd0-694b8d49db42/scratchpad
BASE=20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674
V=$S/envwt
cd $S/wt
[ -d $V ] || git worktree add --detach --quiet $V $BASE
cd $V && git checkout --quiet --detach $BASE && git reset --quiet --hard $BASE
python3 - "$@" <<'P'
import sys; sys.path.insert(0,'tests')
import mutation_table as mt
from pathlib import Path
f,ln,kind=sys.argv[1],int(sys.argv[2]),sys.argv[3]; nth=int(sys.argv[4]) if len(sys.argv)>4 else 0
p=Path('custom_components/heatpump_optimizer/'+f)
m=[m for m in mt.candidates(p.resolve(), mt.RATCHETED) if m['line']==ln and m['kind']==kind][nth]
L=p.read_text().splitlines(True); assert L[ln-1].rstrip('\n')==m['old']; L[ln-1]=m['new']+'\n'; p.write_text(''.join(L))
print('MUTANT', f, ln, kind, repr(m['new'].strip()))
P
git -c user.name=probe -c user.email=probe@invalid commit --quiet -am "mutant $*" 
start=$(date +%s)
PYTHONPATH=tests/hastub python3 tests/env_drift.py --all $BASE > $S/out/env_$1_$2_$3.log 2>&1; rc=$?
echo "ENVDRIFT $* rc=$rc $(( $(date +%s)-start ))s :: $(grep -E 'DRIFT|drift|identical|FAILED|PASSED' $S/out/env_$1_$2_$3.log | tail -3 | tr '\n' ' ')"
git reset --quiet --hard $BASE
