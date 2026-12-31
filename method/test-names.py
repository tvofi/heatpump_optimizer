import subprocess,re,os,ast,collections,warnings
from concurrent.futures import ProcessPoolExecutor
warnings.simplefilter('ignore')
W=os.path.expanduser('~/w')
g=lambda *a:subprocess.run(['git',*a],capture_output=True,text=True,errors='replace').stdout
def lit(a):
    if isinstance(a,ast.Constant) and isinstance(a.value,str): return a.value
    if isinstance(a,ast.JoinedStr): return ''.join(v.value if isinstance(v,ast.Constant) else '{}' for v in a.values)
    if isinstance(a,ast.BinOp): return (lit(a.left) or '')+(lit(a.right) or '')
def blob(k):
    f,h=k;out=[];t=g('cat-file','blob',h)
    if f.endswith('.mjs'): return k,[m[1] for m in re.findall(r'\bcheck\(\s*(["`\'])((?:(?!\1).){12,})\1',t)]
    try: T=ast.parse(t)
    except SyntaxError: return k,[]
    for n in ast.walk(T):
        if isinstance(n,ast.Call):
            fn=n.func.attr if isinstance(n.func,ast.Attribute) else getattr(n.func,'id','')
            if 'check' in fn or fn in('ok','pin'):
                for a in n.args[:2]:
                    s=lit(a)
                    if s and len(s)>14: out.append(s);break
        elif isinstance(n,ast.Dict):
            for q in n.keys:
                s=lit(q) if q else None
                if s and len(s)>30: out.append(s)
    return k,out
def blobs(ref):
    r=[]
    for l in g('ls-tree','-r',ref,'--','tests').splitlines():
        m,f=l.split('\t');h=m.split()[2]
        if re.fullmatch(r'tests/[^/]+\.(py|mjs)',f): r.append((f,h))
    return r
wd=lambda s:frozenset(w for w in re.findall(r'[a-z0-9]{4,}',s.lower()))
if __name__=='__main__':
    B=[b for b in open(W+'/list').read().split() if '/r13-' not in b]
    refs={'refs/u/'+b:g('merge-base','origin/main','refs/u/'+b).strip() for b in B}
    todo=['origin/main',*refs,*set(refs.values())]
    L={r:blobs(r) for r in set(todo)}
    ks=sorted({k for v in L.values() for k in v}); print('blobs',len(ks))
    with ProcessPoolExecutor(3) as e: C=dict(e.map(blob,ks,chunksize=4))
    N={r:{s:f for f,h in v for s in C[(f,h)]} for r,v in L.items()}
    M=N['origin/main'];MW=[wd(m) for m in M]
    IX=collections.defaultdict(set)
    for b in MW:
        for w in b: IX[w].add(b)
    IX={w:v for w,v in IX.items() if len(v)<1500}
    D=collections.defaultdict(set)
    for r,mb in refs.items():
        for s,f in N[r].items():
            if s in M or s in N[mb]: continue
            D[(f[6:],s)].add(r.split('/')[-1].replace('r12-','').replace('owner-',''))
    G=collections.defaultdict(list);fz=0
    for (f,s),t in D.items():
        a=wd(s)
        best=max((len(a&b)/max(1,len(a|b)) for b in {i for w in a for i in IX.get(w,())}),default=0)
        if best>=.6: fz+=1;continue
        G[tuple(sorted(t))].append((f,round(best,2),s))
    print('main names',len(M),'candidates',len(D),'reworded on main',fz)
    for t,l in sorted(G.items(),key=lambda x:-len(x[1])):
        print('###',len(l),len(t),' '.join(t)[:230])
        for f,b,s in sorted(l): print('  ',f,b,s[:210])
