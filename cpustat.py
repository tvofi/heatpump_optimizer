"""cpustat.py: paired CPU ratios from cpu.jsonl; pair i = the two adjacent runs of a block half."""
import json, statistics as st
import glob
F=[[json.loads(l) for l in open(f)] for f in sorted(glob.glob('cpu.[01].jsonl'))]
R=F[0]
P={'W':[],'N':[]}
for a,b in [(L[i],L[i+1]) for L in F for i in range(0,len(L)-1,2)]:
    if a['tag'][0]!='M': a,b=b,a
    P[b['tag']].append((a,b))
print(f"pairs: main/w1b {len(P['W'])}, main/main {len(P['N'])}\n")
print('| scenario | comparison | median ms, first arm | median ms, second arm | median paired ratio | paired ratios, min to max |\n|---|---|---|---|---|---|')
for l in [k for k in R[0] if k!='tag']:
    for t,n in (('W','main, w1b'),('N','main, main (null)')):
        q=sorted(b[l]/a[l] for a,b in P[t])
        if q: print(f"| {l} | {n} | {st.median(a[l] for a,b in P[t]):.0f} | {st.median(b[l] for a,b in P[t]):.0f} | {100*(st.median(q)-1):+.2f}% | {100*(q[0]-1):+.2f}% to {100*(q[-1]-1):+.2f}% |")
