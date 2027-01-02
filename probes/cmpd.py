import json,sys
from statistics import mean
R={t:{r['case']:r for r in map(json.loads,open(f"{sys.argv[1]}/duties_{t}.jsonl"))} for t in ('main','prev','head')}
N=sorted(set.intersection(*(set(v) for v in R.values()))); print(len(N))
for k in sorted({R['head'][n]['kind'] for n in N}):
    ns=[n for n in N if R['head'][n]['kind']==k]
    print(f"{k:13s} {len(ns):3d}", *(f"{t} err {mean(R[t][n]['err'] for n in ns):.3f} thrown {sum(R[t][n]['thrown'] for n in ns)} in {sum(R[t][n]['thrown']>0 for n in ns)};" for t in R), "head worse than main >.02:",[(n,R['main'][n]['err'],R['head'][n]['err']) for n in ns if R['head'][n]['err']>R['main'][n]['err']+.02], "better:",sum(R['head'][n]['err']<R['main'][n]['err']-.02 for n in ns))
