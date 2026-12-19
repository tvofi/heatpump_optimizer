import sys, json
WT=sys.argv[1]; units=sys.argv[2]
sys.path.insert(0, WT+"/tools/audit")
import text_ledger as tl
want=[l.split("\t")[0] for l in open(units) if l.strip()]
files=sorted({w.split("#")[0] for w in want})
full={}
for f in files:
    for uid,line,kind,t in tl.units_of(f, open(WT+"/"+f,encoding="utf-8").read(), "D5"):
        full[uid]=(line,kind,t)
out=[]
miss=0
for w in want:
    if w not in full: miss+=1; continue
    l,k,t=full[w]; out.append({"id":w,"line":l,"kind":k,"text":t})
json.dump(out,open(sys.argv[3],"w"))
print(len(want),len(out),miss)
