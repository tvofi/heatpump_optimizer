"""Time to the end of `gate` of finished pull-request runs, replayed through the job graph with the branch's savings."""
import json,glob,datetime as d,statistics as S,re,random
T=lambda s:d.datetime.fromisoformat(s.replace('Z','+00:00')).timestamp()/60
import yaml
W='TREE/.github/workflows/'
need={}
ci=yaml.safe_load(open(W+'ci.yml'))['jobs']; L=lambda x:[x] if isinstance(x,str) else list(x or [])
for u,b in ci.items():
    if 'uses' in b:
        for j,c in yaml.safe_load(open(W+b['uses'].split('/')[-1]))['jobs'].items(): need[f'{u} / {j}']=[f'{u} / {k}' for k in L(c.get('needs'))] or [f'@{k}' for k in L(b.get('needs'))]
    else: need[u]=[f'@{k}' for k in L(b.get('needs'))]
key=lambda n:re.sub(r' \(.*\)$','',n)
FILT={'prelude','gate','tests / closure-scope','tests / closures','pr-contract / pr-contract'}
IST='governance / instrument-self-tests'
runs=[]
for f in sorted(glob.glob('jobs/*.jsonl')):
    js=[json.loads(l) for l in open(f)]; js=[j for j in js if j['s'] and j['e'] and j['c']!='skipped' and key(j['n']) in need]
    if any(j['n']=='gate' for j in js) and max(T(j['e']) for j in js)-min(T(j['s']) for j in js)>15: runs.append(js)
def sim(js,p):
    J={j['n']:j for j in js}; end={}
    def deps(n):
        out=[]
        for k in need[key(n)]:
            out+=[m for m in J if (m==k[1:] or m.startswith(k[1:]+' / ')) ] if k[0]=='@' else [m for m in J if key(m)==k]
        return out
    t0=min(T(j['s']) for j in js)
    def fin(n):
        if n in end: return end[n]
        j=J[n]; dp=deps(n); obs=max([T(J[m]['e']) for m in dp],default=t0); st=max([fin(m) for m in dp],default=0)
        q=max(0,T(j['s'])-obs); dur=T(j['e'])-T(j['s'])
        steps={s['n']:(T(s['e'])-T(s['s'])) for s in j['st'] if s['s'] and s['e']}
        if key(n) in FILT:
            c=next((v for k,v in steps.items() if 'checkout' in k and not k.startswith('Post')),0); dur-=max(0,c-p['co'])
        if n=='tests / coverage': dur-=max(steps.values(),default=0)*(1-p['cov'])
        if n==IST: dur=min(dur,max(5,(dur-3)*p['ist']+3)) if dur>13 else dur
        if key(n)=='tests / closures-shard': dur-=max(steps.values(),default=0)*(1-p['sh'])
        end[n]=st+q+dur; return end[n]
    return fin('gate'),end
none=dict(co=99,cov=1,ist=1,sh=1); full=dict(co=.35,cov=.65,ist=.6,sh=.97)
med=lambda p,R=runs:S.median(sim(r,p)[0] for r in R)
b=med(none); print(len(runs),'runs; replayed base %.1f, seen %.1f'%(b,S.median(max(T(j['e']) for j in r if j['n']=='gate')-min(T(j['s']) for j in r) for r in runs)))
print('all parts %.1f'%med(full)); 
for k in full: print('without',k,'%.1f'%med({**full,k:none[k]}),' alone','%.1f'%med({**none,k:full[k]}))
for why,c in (('coverage .75',{'cov':.75}),('coverage .85',{'cov':.85}),('self-tests .7',{'ist':.7}),('self-tests .8',{'ist':.8}),('checkout saves half',{'co':.95}),('all three weaker',{'cov':.75,'ist':.7,'co':.95})): print(why,'%.1f'%med({**full,**c}))
rnd=random.Random(1); D=sorted(1-med(full,x)/med(none,x) for x in ([rnd.choice(runs) for _ in runs] for _ in range(400))); print('saving, resampled 95%%: %.0f to %.0f %%'%(100*D[10],100*D[-10]))
def crit(p):
    from collections import Counter; c=Counter()
    for r in runs: e=sim(r,p)[1]; c[max((v,n) for n,v in e.items() if n not in('gate','pr-contract / pr-contract'))[1]]+=1
    return c.most_common(6)
print('last job before pr-contract, base',crit(none)); print('after',crit(full))
