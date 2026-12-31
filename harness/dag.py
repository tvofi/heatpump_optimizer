"""Replay of recorded first-attempt CI runs over the workflow's own `needs`. A job's queue delay is kept."""
import os,statistics as S,datetime as D,random
P=lambda s:D.datetime.fromisoformat(s.replace('Z','+00:00')).timestamp()
H=os.environ['HOME']+'/rv/'
NEED={'coverage':['closure-scope'],'coverage-ratchet':['coverage'],'graders-head-copy':['coverage'],'closures':['closure-scope'],
'mutation-pins':['mutation'],'mutation-autofix':['mutation','mutation-pins'],'closures-autofix':['closures'],'claims-autofix':['fast'],
'ci-ratchet':['fast','coverage','closures'],'lane-proofs':['closure-scope','fast','arch-instrument','coverage','browser'],
'fast':['closure-scope'],'arch-instrument':['closure-scope'],'browser':['closure-scope'],'typing':['closure-scope'],'replay':['closure-scope']}
key=lambda n:n.split(' / ',1)[-1].split(' (')[0]
R=[];seen=set()
for l in open(H+'ciruns.tsv'):
    m=l.rstrip('\n').split('\t'); f=H+f'runs/{m[0]}.tsv'
    if m[0] in seen or m[5]!='1' or m[7]=='record/autofix' or not os.path.exists(f): continue
    seen.add(m[0]); J={}
    for q in open(f):
        a=q.rstrip('\n').split('\t')
        if a[2] in('skipped','') : continue
        J[a[0]]=(P(a[4]),max(P(a[5]),P(a[4])),a[2])
    if 'tests / mutation' in J and 'pr-contract / pr-contract' in J and 'gate' in J: R.append((m,J))
R.sort(key=lambda r:r[0][2],reverse=True)
def run(J,scale,c1):
    W={n:v for n,v in J.items() if key(n) not in('pr-contract','gate','sweep-self','cancel-superseded')}
    by={}
    for n in W: by.setdefault(key(n),[]).append(n)
    memo={}
    def end(n):
        if n in memo: return memo[n]
        k=key(n); s,e,_=W[n]; ds=[x for d in NEED.get(k,[]) for x in by.get(d,[])]
        old=max([W[x][1] for x in ds],default=None); st=s
        if old is not None and s>=old-90: st=s-old+max(end(x) for x in ds)
        if c1 and k=='graders-head-copy': st=min(st,min(v[0] for x,v in W.items() if x.startswith('tests / ')))
        memo[n]=st+(e-s)*(1-scale.get(k,0)); return memo[n]
    k=max(W,key=end); return end(k),key(k)
p=lambda x:{'mutation':x,'mutation-pins':x}
A=[('today',{},0),('part 5 at 4 %',p(.04),0),('part 5 at 29 %',p(.29),0),('part 1c',{},1),('5 (4 %) + 1c',p(.04),1),('5 (29 %) + 1c',p(.29),1),
('closures halved',{'closures':.5},0),('coverage halved',{'coverage':.5},0),('closures+coverage halved',{'closures':.5,'coverage':.5},0),
('instrument self-tests halved',{'instrument-self-tests':.5},0),('fast+arch halved',{'fast':.5,'arch-instrument':.5},0),
('closures+coverage halved + 1c',{'closures':.5,'coverage':.5},1),('all of these + 5 (29 %) + 1c',{**p(.29),'closures':.5,'coverage':.5,'instrument-self-tests':.5},1)]
def show(t,rows):
    print(f'\n## {t}: {len(rows)} runs, {rows[-1][0][2][:10]} to {rows[0][0][2][:10]}'); last={}; out={a[0]:[] for a in A}
    for m,J in rows:
        b,k=run(J,{},0); last[k]=last.get(k,0)+1; tail=J['gate'][1]-b
        for n,s,c in A: out[n].append((run(J,s,c)[0]+tail-P(m[2]))/60)
    print('last job before pr-contract:',dict(sorted(last.items(),key=lambda x:-x[1])))
    B=out['today']; rnd=random.Random(1)
    for n,_,_ in A:
        r=out[n]; md=100*(1-S.median(r)/S.median(B)); bs=[]
        for _ in range(2000):
            ix=[rnd.randrange(len(r)) for _ in r]; bs.append(100*(1-S.median([r[i] for i in ix])/S.median([B[i] for i in ix])))
        bs.sort(); print(f'{n:32} median {S.median(r):6.1f} min  -{md:4.1f} % [{bs[50]:.1f}..{bs[1949]:.1f}]  mean -{100*(1-S.mean(r)/S.mean(B)):4.1f} %  runs >1 min faster {sum(b-x>1 for b,x in zip(B,r))}')
show('last 30 first attempts',R[:30])
G=[r for r in R if r[1]['gate'][2]=='success']; show('last 30 with a green gate',G[:30]); show('all',R)
q=[(m,J) for m,J in R[:30]]
print('\nmutation+pins minutes, last 30:',sorted(round(sum(max([v[1]-v[0] for n,v in J.items() if key(n)==k],default=0) for k in('mutation','mutation-pins'))/60) for m,J in q))
