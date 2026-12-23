import sys; from table import load
(A,sa),(B,sb)=load(sys.argv[1]),load(sys.argv[2])
print(f'{sys.argv[1]} against {sys.argv[2]}: {len(A)}/{len(B)} scenarios, rows identical: {A==B}')
r=sorted((sum(B[l].values())/sum(A[l].values())-1,l,sum(A[l].values()),sum(B[l].values())) for l in A)
for x in r[:3]+r[-5:]: print(f'{100*x[0]:+.3f}% {x[1]} {x[2]} -> {x[3]}')
f={}
for S,i in((A,0),(B,1)):
    for v in S.values():
        for k,n in v.items(): f.setdefault(k,[0,0])[i]+=n
t=[sum(v[i] for v in f.values()) for i in(0,1)]
print(f'TOTAL {t[0]} -> {t[1]} ({100*(t[1]/t[0]-1):+.4f}%)')
for k,v in sorted(f.items(),key=lambda q:-abs(q[1][1]-q[1][0])):
    if v[0]!=v[1]: print('  ',k,v[0],'->',v[1],f'{v[1]-v[0]:+d}')
