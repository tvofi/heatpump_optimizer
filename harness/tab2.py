import json,sys
A,B=[json.load(open(f)) for f in sys.argv[1:3]]
END=480
def series(r,e):
    h=r["switch"] if e=="switch.hp" else r["every"].get(e)
    if h is None: return None
    out=[];cur=None;i=0
    for m in range(1,END):
        while i<len(h) and h[i][0]<=m: cur=h[i][1]; i+=1
        out.append(cur)
    return out
def val(x):
    try: return float(x)
    except: return x
def diff(r,c,e):
    a,b=series(r,e),series(c,e)
    return None if a is None or b is None else sum(val(p)!=val(q) for p,q in zip(a,b))
ents=["switch.hp","select.pump_mode","number.dhw_set","number.water_set","number.freq","number.valve","switch.vvc","number.offset"]
print("case | own min off base/head | collateral base/head | calls to it base/head")
for n in A:
    a,b=A[n],B[n]
    if "ERR" in a or "ERR" in b: print("ERR",n,a.get("ERR"),b.get("ERR")); continue
    z=n.split(" | ")[0]+" | none"
    e=a["target"]
    row=[]
    for r,C in ((a,A),(b,B)):
        own=diff(r,C[z],e); col={x:diff(r,C[z],x) for x in ents if x!=e}; col={k:v for k,v in col.items() if v}
        row.append((own,col,sum(l[2]==e for l in r["log"])))
    (o1,c1,k1),(o2,c2,k2)=row
    mark="WORSE" if (o2 or 0)>(o1 or 0) or sum(c2.values())>sum(c1.values()) else ""
    print(f"{n:45s} {o1}/{o2}  {c1 if c1 else '-'} / {c2 if c2!=c1 else '='}  {k1}/{k2} {mark}")
