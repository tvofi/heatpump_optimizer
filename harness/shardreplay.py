"""Replay of the reviewer's 30 runs with shard times from each run's own per-script seconds. OVER = start of the shard job, JOIN = closing job incl. queue."""
import json,os,heapq,statistics as S
H=os.path.expanduser('~/rv/'); src=open(os.path.expanduser('~/r/review/harness/dag.py')).read().split("\np=lambda x:")[0]
exec(src); T=json.load(open(H+'scripts.json')); JOIN=2.5*60
CUT={'tests/entities.py':(.681,.164,.139,.138),'tests/features_plan.py':(.256,)*4}
def mk(d,n,l,cut):
    it=[]
    for s,v in d.items(): it+= [v*f for f in CUT[s]] if s in cut else [v]
    h=[0]*(n*l); heapq.heapify(h)
    for v in sorted(it,reverse=True): heapq.heappush(h,heapq.heappop(h)+v)
    return max(h),sum(it)
def arm(m,J,n,cc,cv,cut):
    sc={}; 
    for k,l,on in(('closures',3,cc),('coverage',4,cv)):
        d=T.get(m[0],{}).get(k) or {}; j=J.get('tests / '+k)
        if not on or not j or not d: continue
        old=j[1]-j[0]; over=max(60,old-mk(d,1,l,())[0]) if False else 150
        new=min((over+mk(d,x,l,cut)[0]+(JOIN if x>1 or cut else 0)) for x in range(1,n+1)); sc[k]=1-min(new,old)/old
    return sc
rows=R[:30]
def med(f): 
    o=[]
    for m,J in rows:
        b,_=run(J,{},0); o.append((run(J,f(m,J),0)[0]+J['gate'][1]-b-P(m[2]))/60)
    return o
B=med(lambda m,J:{}); E,Pn='tests/entities.py','tests/features_plan.py'
print(f'today {S.median(B):.1f}')
for name,cc,cv in(('closures only',1,0),('closures+coverage',1,1)):
    for n in(2,3,4,5):
        for cn,cut in(('whole',()),('entities+plan cut',(E,Pn))):
            r=med(lambda m,J:arm(m,J,n,cc,cv,cut)); rnd=random.Random(1); bs=sorted(100*(1-S.median([r[i] for i in ix])/S.median([B[i] for i in ix])) for ix in([rnd.randrange(30) for _ in r] for _ in range(1000)))
            print(f'{name:18} N<={n} {cn:18} median {S.median(r):5.1f}  -{100*(1-S.median(r)/S.median(B)):4.1f} % [{bs[25]:.0f}..{bs[974]:.0f}]')
print('--- finer cuts')
FT='tests/features.py'
for lab,c in (('entities in .68',{E:(.681,.164,.139,.138),Pn:(.256,)*4}),('entities in 4 even(+10%)',{E:(.275,)*4,Pn:(.256,)*4}),('entities 6 even(+15%)',{E:(.19,)*6,Pn:(.256,)*4}),('+features 4 even',{E:(.275,)*4,Pn:(.256,)*4,FT:(.275,)*4})):
    CUT.clear(); CUT.update(c)
    for cv in(0,1):
        for n in(2,3,4):
            f=lambda m,J:arm(m,J,n,1,cv,tuple(c)); r=med(f); last={}
            for m,J in rows:
                k=run(J,f(m,J),0)[1]; last[k]=last.get(k,0)+1
            print(f'{lab:26} {"both" if cv else "closures"} N<={n} median {S.median(r):5.1f} -{100*(1-S.median(r)/S.median(B)):4.1f} % last {dict(sorted(last.items(),key=lambda x:-x[1])[:5])}')
