import sys, json
sys.path.insert(0, sys.argv[1]+"/tools/audit")
import text_ledger as tl
from pathlib import Path
root=sys.argv[1]; units=[l.rstrip("\n").split("\t") for l in open(sys.argv[2])]
files=sorted({u[0].split("#")[0] for u in units})
full={}
for f in files:
    for uid,line,kind,t in tl.units_of(f, tl.read(root,f), "D5"):
        full[uid]=(line,kind,t)
out=[]
miss=0
for u in units:
    if u[0] not in full: miss+=1; continue
    line,kind,t=full[u[0]]
    out.append({"id":u[0],"file":u[0].split("#")[0],"line":line,"kind":kind,"text":t})
json.dump(out,open(sys.argv[3],"w"))
print(len(out),"missing",miss)
