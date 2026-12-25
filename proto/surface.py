import json,statistics as st,collections
from cut import *; from cyc import scc
M=mods();body={r['i']:r for r in g}
def surf(M):
    adj=collections.defaultdict(set);pub=set()
    for r in g:
        for n in r['uses']:
            if M[own[n]]!=M[r['i']]: pub.add(n);adj[M[r['i']]].add(n)
    ownc=collections.Counter(M[i] for n,i in own.items())
    fn=[r for r in g if r['type'] in('FunctionDeclaration','ClassDeclaration') or (r['to']-r['start']>=0 and r['names'])]
    reach=[ownc[M[r['i']]]+len(adj[M[r['i']]]) for r in fn]
    a={m:{M[own[n]] for n in adj[m]} for m in set(M.values())}
    cyc=[c for c in scc(sorted(a),a) if len(c)>1]
    return len(pub),len(pub)/len(own),st.median(reach),max(reach),cyc,adj
s=surf(M);print('landing cut: public',s[0],round(s[1],3),'reach median',s[2],'max',s[3],'cycles',s[4])
users=collections.defaultdict(set)
for r in g:
    for n in r['uses']: users[own[n]].add(r['i'])
moved={};HEAP={'frame','identity','drawing-shapes','numbers','windows','process-table','advisor-table','tiles'};M0=dict(M)
for i,u in users.items():
    ms={M0[x] for x in u}
    if M0[i] in HEAP and len(ms)==1 and M0[i] not in ms:
        N=dict(M);N[i]=ms.pop()
        if not surf(N)[4]: moved[i]=(M0[i],N[i]);M=N
s=surf(M);print('after moves:',len(moved),'statements; public',s[0],round(s[1],3),'reach median',s[2],'max',s[3],'cycles',s[4])
c=collections.Counter(a for a,b in moved.values());print(c)
json.dump({str(i):b for i,(a,b) in moved.items()},open('moves.json','w'))
u=collections.Counter();adj=s[5]
for m in adj:
    for n in adj[m]:u[n]+=1
print('public used by one module only',sum(1 for v in u.values() if v==1),u.most_common(12))

import textwrap
by=collections.defaultdict(list)
for i,(a,b) in moved.items(): by[(a,b)].append(g[i]['names'][0])
for k,v in by.items(): print(k,v)
print('pub per module',collections.Counter(M[own[n]] for m in adj for n in {n for n in adj[m]}).most_common(8))
