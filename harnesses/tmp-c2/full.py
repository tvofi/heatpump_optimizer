import sys, json, importlib.util
WT=sys.argv[1]; units=sys.argv[2]
spec=importlib.util.spec_from_file_location("tl", WT+"/tools/audit/text_ledger.py"); tl=importlib.util.module_from_spec(spec); spec.loader.exec_module(tl)
want=[l.split("\t")[0] for l in open(units)]
files=sorted({w.split("#")[0] for w in want})
full={}
for f in files:
    for uid,line,kind,t in tl.units_of(f, open(WT+"/"+f).read(), "D5"):
        full[uid]=(line,kind,t)
out=[]
for w in want:
    if w not in full: print("MISSING",w,file=sys.stderr); continue
    line,kind,t=full[w]; out.append({"id":w,"line":line,"kind":kind,"text":t})
json.dump(out,open(sys.argv[3],"w"),indent=0)
print(len(out))
