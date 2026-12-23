"""Reviewer's own: decode case_closures indices to paths at base and head; compare."""
import json,subprocess,sys
B,H=sys.argv[1:]
g=lambda r,p:json.loads(subprocess.check_output(["git","show",f"{r}:{p}"]))
GONE={".claude/workflows/audit-fix.js",".claude/workflows/audit-wave.js"}
b,h=(g(r,"tests/case_closures.json") for r in (B,H))
print("files",len(b["files"]),len(h["files"]),"removed",set(b["files"])-set(h["files"]),"added",set(h["files"])-set(b["files"]))
def dec(d):
    F=d["files"];o={}
    for s,v in d["scripts"].items():
        o[s,"header"]={F[i] for i in v["header"]}
        for n,x in v["spans"].items():
            o[s,n]={F[i] for i in x["files"]}
            o[s,n,"meta"]={k:y for k,y in x.items() if k!="files"}
        o[s,"meta"]={k:y for k,y in v.items() if k not in("header","spans")}
    return o
x,y=dec(b),dec(h)
print("keys equal",x.keys()==y.keys(),len(x))
bad=0
for k in x:
    if x[k]!=y[k]:
        ok=isinstance(x[k],set) and x[k]-y[k]<=GONE and not y[k]-x[k]
        bad+=not ok; print("diff",k,x[k]-y[k] if isinstance(x[k],set) else (x[k],y[k]),"expected" if ok else "UNEXPECTED")
print("other top-level equal",{k:v for k,v in b.items() if k not in("files","scripts")}=={k:v for k,v in h.items() if k not in("files","scripts")})
print("RESULT unexpected",bad)
