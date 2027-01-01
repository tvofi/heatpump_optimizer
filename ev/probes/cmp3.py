import json,glob,os,collections,math
h=os.path.expanduser("~")+"/out/"
d={t:{r[0]:r for f in glob.glob(h+f"core3_{t}_*.jsonl") for r in map(json.loads,open(f))} for t in "HB"}
c=collections.Counter(); ex=[]; E=lambda x:isinstance(x[1],str)
for n in d["H"]:
    if n not in d["B"]: c["pending"]+=1; continue
    a,b=d["H"][n],d["B"][n]; tk=n.split("|")[3]
    dif=[] if E(a) or E(b) else [q for q in a[1] if a[1][q]!=b[1][q]]
    k="both_err" if E(a) and E(b) else "new_plan" if E(b) else "LOST" if E(a) else "MOVED" if dif else "same"
    c[tk,k]+=1
    if k in("both_err","LOST","MOVED"): ex.append((n,k,a[1] if E(a) else dif))
print({t:len(x) for t,x in d.items()}); [print(k,v) for k,v in sorted(c.items())]; print(ex[:6]); print(collections.Counter(d["B"][n][1][:110] for n in d["B"] if E(d["B"][n])))
print("flags",{tk:{q:sum(bool(x[2].get(q)) for n,x in d["H"].items() if f"|{tk}|" in n) for q in("two","direct","one")} for tk in("two_tank","direct","combi_all","buf_e1")})
t=collections.defaultdict(lambda:[99,-99])
for x in d["H"].values():
    for a,(lo,hi) in x[2].get("temps",{}).items(): t[a]=[min(t[a][0],lo),max(t[a][1],hi)]
print(dict(t))
import re
k=collections.Counter(); ts=lambda s: re.sub(r"\d{4}-\d\d-\d\dT[\d:.]+","T",str(s))
for n in d["H"]:
    a,b=d["H"][n],d["B"][n]
    if E(a) or E(b): continue
    for q in a[1]:
        if a[1][q]!=b[1][q]: k[q,"only timestamp" if ts(a[1][q])==ts(b[1][q]) else "REAL"]+=1
print("NORMALISED",k)
