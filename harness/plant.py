"""plant.py SCRIPT N SEED OUT: N pinned faults of the mutation ledger that SCRIPT kills, each in a module of its own, all planted in the tree at cwd"""
import json,glob,random,re,sys,ast
scr,n,seed,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; C=[]
for f in sorted(glob.glob("tests/mutation_ledger/killed_by/**/*.json",recursive=True)):
    d=json.load(open(f)); op=f.split("/")[-1].split(".")[-3]
    if d.get("killed_by")!=scr or op not in ("CMP_BOUND","CONST","CLAMP_DROP","BOOLOP"): continue
    m=re.search(op+r" \(`(.*?)`\) took .* to rc=1 failed=(\d+)\.",d["reason"],re.S)
    if m and 1<=int(m[2])<=6: C.append((d["anchor"].split(":")[0],op,d["old"],m[1],int(m[2])))
random.Random(seed).shuffle(C); used=set(); done=[]
for path,op,old,new,k in C:
    if path in used or len(done)==n: continue
    try: t=open(path).read()
    except OSError: continue
    if t.split("\n").count(old)!=1: continue
    ind=old[:len(old)-len(old.lstrip())]; u=("\n"+t).replace("\n"+old+"\n","\n"+ind+new.strip()+"\n",1)[1:]
    try: ast.parse(u)
    except SyntaxError: continue
    if u==t: continue
    open(path,"w").write(u); used.add(path); done.append(dict(file=path,op=op,old=old.strip(),new=new,failed=k))
json.dump(done,open(out,"w"),indent=1); print(len(C),"candidates;",len(done),"planted"); [print(" ",x["file"].split("/")[-1],x["op"],x["old"][:70],"->",x["new"][:70],x["failed"]) for x in done]
