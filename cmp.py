import json,sys,glob
def load(t): return {r[0]:r for f in sorted(glob.glob(f"{sys.argv[1]}/out_{t}.*")) for r in map(json.loads,open(f))}
b,h=load(sys.argv[2]),load(sys.argv[3]); print(len(b),len(h)); m=0
def d(a,c,path=""):
    if type(a)!=type(c): yield path; return
    if isinstance(a,dict):
        for k in a.keys()|c.keys(): yield from d(a.get(k),c.get(k),path+"/"+k)
    elif isinstance(a,list):
        if len(a)!=len(c): yield path+"#len"
        for i,(x,y) in enumerate(zip(a,c)): yield from d(x,y,path+"[]")
    elif a!=c: yield path
for n in b:
    if b[n][1].get("error") or h[n][1].get("error"): print("ERR",n,b[n][1].get("error"),"|",h[n][1].get("error"))
    k=sorted(set(d(b[n][1],h[n][1])))
    if k: m+=1; print("MOVED",n,b[n][3],h[n][3],k[:6],len(k))
print("moved",m,"fields",len(next(iter(b.values()))[1]), "cut:",[(n,r[3][2]) for n,r in h.items() if r[3] and r[3][2] not in(None,"{}")][:6])
print("zero-heat plans",[n for n,r in h.items() if r[3] and r[3][0]<.05]); print("cpu",sum(r[2] for r in b.values()),sum(r[2] for r in h.values()))
