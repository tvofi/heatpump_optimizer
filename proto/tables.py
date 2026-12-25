"""tables.py TREE SOLVE ROWS ARM FILES...: cycles.py's plays, by the reason refusal.py gives each row now. ROWS: the json lists that were played, comma separated.
Worse: over the larger of 0.02 and 0.1 % of the pump-alone bill, or more hot water missed (K h under 45 C in the draw hours, and K-steps under the product's own requirement)."""
import collections, json, os, sys
TREE, SOLVE, ROWS, ARM = sys.argv[1:5]; FILES = [os.path.abspath(f) for f in sys.argv[5:]]; HERE = os.path.dirname(os.path.abspath(__file__)); ROWS = [os.path.abspath(f) for f in ROWS.split(",")]; SOLVE = os.path.abspath(SOLVE)
os.chdir(TREE); sys.argv = ["x", "none", os.getcwd()]
exec(open(SOLVE).read().split("#: The walks made since")[0]); exec(open(HERE + "/refusal.py").read())
D = {}
for f in FILES:
    for l in open(f): d = json.loads(l); D.setdefault((d["set"], d["row"], d["climate"], d["price"]), {})[d["arm"]] = d
D = {k: (v["alone"], v[ARM]) for k, v in D.items() if {"alone", ARM} <= set(v) and "number" in v["alone"] and "number" in v[ARM]}
def tab(title,D,rows,show=True):
    G=collections.defaultdict(list)
    for k,n,w in rows:
        v=D.get((k,n,w['climate'],w['price']))
        if v: G[why_not(k,n,w) or 'admitted'].append((n,w,*v))
    print('##',title)
    for r,L in sorted(G.items(),key=lambda x:-len(x[1])):
        c=collections.Counter(); T=collections.Counter(); ds=[]
        for n,w,a,b in L:
            tol=max(.02,.001*abs(a['bill'])); d=b['number']-a['number']; wet=b['water']>a['water']+.05 or b.get('short',0)>a.get('short',0)+.05
            x='worse' if d>tol or wet else 'better' if d<-tol else 'same'; c[x]+=1; ds.append(d)
            for q in('under','over','starts','bill','water',*(['short'] if 'short' in L[0][2] else [])): T[q,0]+=a[q]; T[q,1]+=b[q]
            if r=='admitted' and x=='worse': print('   WORSE',n[:80],w['climate'],w['price'],round(d,3),a['water'],b['water'])
        ds.sort(); print(f"{r}: {len(L)} {dict(c)} median {ds[len(ds)//2]:+.2f} most {ds[-1]:+.2f} | "+', '.join(f"{q} {T[q,0]:.0f}->{T[q,1]:.0f}" for q in('under','over','starts','bill','water',*(['short'] if 'short' in L[0][2] else []))))

def config(r): c = r[2]["config"]; return [r[0], r[1], {**r[2], "config": c.get("config", c)}]
tab(f"{ARM} against the pump alone, {len(D)} rows", D, [config(r) for f in ROWS for r in json.load(open(f))])
