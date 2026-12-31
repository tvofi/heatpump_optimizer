"""Cloud and stand-in CI: order -> claim -> result, from ref dates; run time and verdicts from RESULT.md."""
import subprocess,re,collections,math,sys,json
D='refs.git'
g=lambda *a,i=None: subprocess.run(['git','-C',D,*a],capture_output=True,text=True,input=i,errors='replace').stdout
q=lambda v,p:(sorted(v)[max(0,math.ceil(p*len(v))-1)] if v else float('nan'))
refs=[l.split() for l in open(D+'.refs')]
claim={r[0][len('refs/claim/'):]:int(r[1]) for r in refs if r[0].startswith('refs/claim/')}
res={r[0][len('refs/res/'):]:int(r[2]) for r in refs if r[0].startswith('refs/res/')}
order={}; brief={}
for d in ('haiku','opus','sonnet'):
    t=None
    for l in g('log','--reverse','--diff-filter=A','--format=@%ct','--name-only','refs/disp/'+d).split('\n'):
        if l.startswith('@'): t=int(l[1:])
        elif l.endswith('.md'): order.setdefault(re.sub(r'^\d{3}-','',l[:-3]),(t,d))
print('claims',len(claim),'results',len(res),'orders',len(order))
# claim name -> result ref: the names differ by a fixed prefix
def match(n):
    b=re.sub(r'^\d{3}-','',n)
    for c in (b,'ciproxy/'+b,'probe/'+b,'ciproxy/'+re.sub('^ciproxy-','',b),'probe/pre-t-'+b,'probe/'+re.sub('^probe-','',b)):
        if c in res: return c
fam=lambda n: next((k for k,p in (('pins','pin'),('stress','stress'),('gate','gate'),('suite','suite|main-|features|entities'),('nightly','nightly')) if re.search(p,n)),'other')
W=collections.defaultdict(list);R=collections.defaultdict(list);pairs={}
for n,t in claim.items():
    b=re.sub(r'^\d{3}-','',n); o=order.get(b); m=match(n)
    if o and 0<=t-o[0]<86400*3: W[fam(n)].append((t-o[0])/60); W['ALL'].append((t-o[0])/60)
    if m and 0<=res[m]-t<86400:
        pairs[n]=m
        R[fam(n)].append((res[m]-t)/60); R['ALL'].append((res[m]-t)/60)
for k in sorted(R,key=lambda k:-len(R[k])): print(f"{k:<9} order->claim n={len(W[k]):<4} p50={q(W[k],.5):6.1f} p80={q(W[k],.8):6.1f}   claim->last push n={len(R[k]):<4} p50={q(R[k],.5):6.1f} p80={q(R[k],.8):6.1f} min")
R_=[r for r in res if r.startswith('ciproxy/')]
ls=g('cat-file','--batch-check=%(objectname) %(objecttype)',i='\n'.join(f'refs/res/{r}:RESULT.md' for r in R_)+'\n').split('\n')
blob={r:l.split()[0] for r,l in zip(R_,ls) if l.endswith(' blob')}
import os
if not os.path.exists('results.json'): subprocess.run(['git','-C',D,'fetch','-q','--no-tags','--no-write-fetch-head','--filter=blob:none','origin','--stdin'],input='\n'.join(sorted(set(blob.values())))+'\n',text=True,capture_output=True)
txt={}
raw=subprocess.run(['git','-C',D,'cat-file','--batch'],capture_output=True,input='\n'.join(blob.values()).encode()+b'\n').stdout
i=0
for r in blob:
    e=raw.index(b'\n',i); h=raw[i:e].split(); n=int(h[2]) if len(h)==3 else 0
    txt[r]=raw[e+1:e+1+n].decode(errors='replace'); i=e+1+(n+1 if len(h)==3 else 0)
json.dump(txt,open('results.json','w'))
v=collections.Counter()
fv=collections.defaultdict(collections.Counter)
for r,t in txt.items():
    m=re.findall(r'^VERDICT: *([A-Z-]+)',t,re.M); k=m[-1] if m else 'none'; v[k]+=1; fv[fam(r)][k]+=1
print('ciproxy results',len(txt),v.most_common()); 
for k in fv: print('  ',k,dict(fv[k]))
s=[(r,int(a)) for r,t in txt.items() for a in re.findall(r'rc=\d+ \((\d+) s,',t)]
per=collections.defaultdict(int)
for r,a in s: per[r]+=a
print('boxes with step seconds',len(per))
w=[(r,int(a),int(b)) for r,t in txt.items() for a,b in re.findall(r'(\d+) min on (\d+) workers',t)]
print('pinfast boxes',len(w),'min p50',q([x[1] for x in w],.5),'p80',q([x[1] for x in w],.8))
idle=[]
for r,t in txt.items():
    if r in per:
        n=next((n for n,m in pairs.items() if m==r),None)
        if n: idle.append((r,per[r]/60,(res[r]-claim[n])/60))
print('step minutes / claim->end:',[(r,round(a),round(b)) for r,a,b in idle][:15])
# the same head and part run more than once
c=collections.Counter()
for r in txt:
    m=re.search(r'([0-9a-f]{8})',r)
    if m: c[(m[1],re.sub(r'.*?[0-9a-f]{8}-?','',r))]+=1
print('same head + same part twice or more:',sum(n-1 for n in c.values() if n>1),'of',sum(c.values()))
print(open('cloud_fetch.log').read()[:300])
