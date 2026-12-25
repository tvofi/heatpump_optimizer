# cell2.sh <tool tree> <measured tree> <out> <hub|all> [secs]: one box-local measurement
cd $1; ulimit -v 4194304
timeout ${5:-900} env PYTHONPATH=tests/hastub:tools/audit PYTHONHASHSEED=${SEED:-0} python3 - $2 $4 > $3 2>&1 <<'P'
import sys,json,tempfile,time,resource
from pathlib import Path
t0=time.time()
from archscore import vector, counters as K
from archscore.metrics import hub_solve_writes as H
root=Path(sys.argv[1]).resolve()
if sys.argv[2]=="all": print(json.dumps(vector.measure(root),sort_keys=True,indent=0))
else:
    with tempfile.TemporaryDirectory() as t:
        K.flatten(root,Path(t),inline=True); r=H.measure(Path(t)); r.pop("runtime_s"); print(json.dumps(r,sort_keys=True,indent=1))
print(f"#wall={time.time()-t0:.1f} rssMB={resource.getrusage(resource.RUSAGE_SELF).ru_maxrss//1024}")
P
echo "#rc=$?" >> $3
