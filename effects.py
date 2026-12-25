"""effects.py <logs dir>: per arm, what taking the item out does, over the rows it serves and the price draws. `base` and `null` are the same code."""
import csv,sys,glob,collections,os
def load(d):
    D={}
    for f in sorted(glob.glob(d+"/bench-*.tsv")):
        if f.endswith("bench-j0.tsv"): only={"no_continuation","no_coil_debit","serve_clear_only","no_descent_memo"}
        else: only=None
        r=list(csv.reader(open(f),delimiter="\t"))
        T={}
        for x in r[1:]:
            if len(x)==len(r[0]): T[(x[0],x[2],x[1])]=dict(zip(r[0],x))
        for (n,j,a),v in T.items():
            if a not in("base","null") and (only is None or a in only) and (n,j,"base") in T: D[(a,n,j)]=(v,T[(n,j,"base")])
            if a=="null" and (n,j,"base") in T: D.setdefault((a,n,j),(v,T[(n,j,"base")]))
    return D
def eff(D):
    o=collections.OrderedDict()
    for (a,n,j),(v,b) in D.items():
        f=lambda k:(float(v[k]),float(b[k]))
        t=lambda x:float(x["objective"])+float(x["dhw_breach"])
        o.setdefault(a,[]).append(dict(row=n,draw=j,dobj=(t(v)-t(b))/max(abs(t(b)),1e-9)*100,dcost=(float(v["cost"])+float(v["deferred"])-float(b["cost"])-float(b["deferred"]))/max(abs(float(b["cost"])),.5)*100,
          tank=0. if v["dhw_min"]=="nan" else float(v["dhw_min"])-float(b["dhw_min"]),cold=float(v["cold_Kh"])-float(b["cold_Kh"]),moved=v["plan"]!=b["plan"],cpu=float(v["cpu_s"])/max(float(b["cpu_s"]),1e-9)))
    return o
def text(v):
    n=len(v); g=[x["dobj"] for x in v]; med=sorted(g)[n//2]; rows=collections.defaultdict(list)
    for x in v: rows[x["row"]].append(x["dobj"])
    m={k:sum(q)/len(q) for k,q in rows.items()}; tot=sum(m.values()); loo=(tot-max(m.values(),key=abs))/max(len(m)-1,1)
    big=max(m,key=lambda k:abs(m[k])); cs=[x["dcost"] for x in v]
    return (f"taken out over {len(m)} rows, {n} solves: {sum(x['moved'] for x in v)} plans move; objective {min(g):+.2f} to {max(g):+.2f} %, median {med:+.2f} %, mean of rows {tot/len(m):+.2f} %, "
            f"{loo:+.2f} % without the row that moves most ({big}); cost {min(cs):+.2f} to {max(cs):+.2f} %; lowest tank temperature {min(x['tank'] for x in v):+.2f} to {max(x['tank'] for x in v):+.2f} K; CPU ratio median {sorted(x['cpu'] for x in v)[n//2]:.2f}")
if __name__=="__main__":
    E=eff(load(sys.argv[1]))
    for a,v in E.items(): print(a+":",text(v))
    if len(sys.argv)>2:
        for a in sys.argv[2].split(","):
            q=collections.defaultdict(list)
            for x in E.get(a,[]): q[x["row"]].append("%+.2f%%/%+.2f%%/%+.2fK"%(x["dobj"],x["dcost"],x["tank"]))
            for r,z in q.items():
                if any(not s.startswith(("+0.00%/+0.00%/+0.00K","+0.00%/-0.00%","-0.00%")) for s in z): print("  ",a,r,*z)
