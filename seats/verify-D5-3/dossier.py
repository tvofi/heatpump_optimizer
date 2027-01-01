"""Lay each unit the finder calls false beside the code its reason cites, for the verifier's own reading. Not a metric.
Run from the tree's root: PYTHONPATH=tests/hastub python3 ~/verify-D5-3/dossier.py <outdir>"""
import sys,json,re,pathlib,collections,os
sys.path.insert(0,'tools/audit'); import text_ledger as TL
S=pathlib.Path('dev/audit/rounds/round13/D5/s3/checks'); P='custom_components/heatpump_optimizer/'
out=pathlib.Path(sys.argv[1]); out.mkdir(exist_ok=True)
src=lambda f:pathlib.Path(f).read_text()
def find(n):
    for c in (n,P+n,'tests/'+n):
        if pathlib.Path(c).is_file(): return c
res=collections.defaultdict(list); tot=0
for p in sorted(S.glob('*.jsonl')):
    dim='D6' if p.stem.startswith('m3') else 'D5'
    for l in p.read_text().splitlines():
        if not l.strip(): continue
        r=json.loads(l)
        if r.get('verdict')!='false': continue
        f=r['unit'].split('#')[0]; res[dim,f].append(r); tot+=1
for (dim,f),rs in res.items():
    U={u[0]:u for u in TL.units_of(f,src(f),dim)}; L=src(f).split('\n'); o=[]
    for r in rs:
        u=U.get(r['unit']); ln=int(u[1]) if u else r['line']; spans=collections.defaultdict(set)
        n=len(str(u[3]).split('\n')) if u else 1
        spans[f]|=set(range(max(1,ln-2),ln+max(4,min(n+8,16))))
        cur=f
        for m in re.finditer(r'([\w./]+\.(?:py|js|mjs|json|yaml))|(?<![\w.])(\d{2,5})(?:-(\d{1,5}))?(?![\w.%])',r['truth']):
            if m[1]: cur=find(m[1]) or cur; continue
            pre=r['truth'][max(0,m.start()-3):m.start()]
            if not re.search(r'[:,(] ?$|, $|/$',pre): continue
            a=int(m[2]); b=int(m[3] or a)
            if b<a or b-a>40: b=a
            spans[cur]|=set(range(max(1,a-2),min(b,a+14)+3))
        o.append(f"\n##### {r['unit'].split('#')[1]} L{ln} {u[2] if u else '?'} {'' if u else 'NOT LIVE'}\nTEXT: {' '.join(str(u[3]).split()) if u else '?'}\nWHY: {r['truth']}\nCHECK: {r['check']}")
        for g,s in spans.items():
            G=src(g).split('\n'); prev=None
            for i in sorted(s):
                if i>len(G): break
                if prev is None or i!=prev+1: o.append(f'-- {g.split("/")[-1]}')
                o.append(f'{i}:{G[i-1][:170]}'); prev=i
    (out/f"{dim}_{f.split('/')[-1]}.txt").write_text('\n'.join(o))
print(tot,{k.name:k.stat().st_size for k in sorted(out.glob('*.txt'))})
