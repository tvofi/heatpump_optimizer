"""table.py: out/parts -> out/random_houses.txt (part 2) and equal bits (part 1)."""
import json,glob,os,re,collections
O=os.path.join(os.path.dirname(os.path.abspath(__file__)),"../out"); P=O+"/parts/"
def rows(n,t):
    d={}
    for f in sorted(glob.glob(f"{P}{n}_{t}.??")):
        for l in open(f):
            if l[0]=="{": x=json.loads(l); d[x["i"],x.get("tag")]=x
    return d
out=[]
a,b=rows("bits","base"),rows("bits","speed"); k=a.keys()&b.keys()
out.append(f"bits: solves {len(k)}, plan or value differs {sum(a[i].get('dig')!=b[i].get('dig') for i in k)}, simulated steps differ {sum(a[i].get('steps')!=b[i].get('steps') for i in k)}, errors {sum('err' in a[i] for i in k)}, statuses {dict(collections.Counter(a[i].get('status') for i in k))}")
def lines(t): return {l.split("|")[0]:l for f in sorted(glob.glob(f"{P}walks_{t}.??")) for l in open(f) if l[0]!="#"}
A,B=lines("base"),lines("speed"); K=A.keys()&B.keys(); D=[i for i in K if A[i]!=B[i]]
pre=lambda l: l.split("|")[1].split()[:14] if "|" in l else l
out.append(f"walks: houses {len(K)}, differ {len(D)}, of them already before the in-place edits (first 14 walks) {sum(pre(A[i])!=pre(B[i]) for i in K)}, errors {sum(' ERR ' in A[i] for i in K)}")
out+= [os.path.basename(f)+" "+l.strip() for t in("base","speed") for f in sorted(glob.glob(f"{P}walks_{t}.??")) for l in open(f) if l[0]=="#" and t=="speed"]
a,b=rows("hot","prev"),rows("hot","pprev"); k=sorted(a.keys()&b.keys(),key=lambda x:x[0]); k=[i for i in k if "err" not in a[i] and "err" not in b[i]]
z=[i for i in k if a[i]["miss"]==0 and a[i]["breach"]==0]; q=[i for i in k if i not in z]
out.append(f"hot: houses {len(k)}; missed nothing before {len(z)}, plan moved {sum(a[i]['dig']!=b[i]['dig'] for i in z)}; missed before {len(q)}, less after {sum(b[i]['miss']<a[i]['miss']-1e-3 for i in q)}, more after {sum(b[i]['miss']>a[i]['miss']+1e-3 for i in q)}, nothing after {sum(b[i]['breach']==0 for i in q)}")
s=lambda n,d,ks: sum(d[i][n] for i in ks)
for n in("miss","breach","obj","cost","cold","kwh","steps","cpu","runs"): out.append(f"  {n:7s} missed before: {s(n,a,q):14.2f} -> {s(n,b,q):14.2f}")
out.append("moved plans: i house | miss K, breach, objective, cost, cold K.h, end tank C, kWh, steps(1000), starts, least kW")
for i in k:
    x,y=a[i],b[i]
    if x["dig"]!=y["dig"]:
        w=lambda n,f=1,p=2: f"{x[n]*f:.{p}f}>{y[n]*f:.{p}f}"
        flag="".join(c for c,t in(("M",y["miss"]>x["miss"]+1e-3),("B",y["breach"]>x["breach"]+1e-6),("T",y["obj"]+y["breach"]>x["obj"]+x["breach"]+1e-6),("C",y["cold"]>x["cold"]+.05),("S",y["steps"]>1.5*x["steps"]),("P",y["obj"]>x["obj"]*1.02)) if t)
        out.append(f"{i[0]:3d} {flag or '-':4s} {x['house']} | {w('miss')} {w('breach',1,0)} {w('obj')} {w('cost')} {w('cold')} {w('dhw_end',1,1)} {w('kwh',1,1)} {w('steps',.001,0)} {w('runs',1,0)} {w('least')}")
open(O+"/random_houses.txt","w").write("\n".join(out)+"\n"); print("\n".join(out))
