import json,collections,sys
b,a=[json.load(open(f"{sys.argv[1]}/{x}.json")) for x in("before","after")]
C=collections.Counter
print("exceptions", sum(isinstance(v,str) for v in b["forms"].values()),sum(isinstance(v,str) for v in a["forms"].values()), "names equal",b["names"]==a["names"])
dif={x:C() for x in("missing","added","order","section","selector","markertype","kind","shown")}; ex={}
for k,fb in b["forms"].items():
    fa=a["forms"][k]; s=k.split("/")[1]
    if isinstance(fb,str): continue
    mb={x[1]:x for x in fb}; ma={x[1]:x for x in fa}
    for x in mb.keys()-ma.keys(): dif["missing"][s,x]+=1
    for x in ma.keys()-mb.keys(): dif["added"][s,x]+=1
    if [x[1] for x in fb]!=[x[1] for x in fa]: dif["order"][s]+=1
    # order apart from the moved fields
    mv={x for x in mb if x in ma and mb[x][0]!=ma[x][0]}
    if [x[1] for x in fb if x[1] not in mv]!=[x[1] for x in fa if x[1] not in mv]: dif["order"]["residual "+s]+=1
    for x in mb.keys()&ma.keys():
        for i,n in((0,"section"),(2,"markertype"),(3,"kind"),(4,"shown"),(5,"selector")):
            p,q=mb[x][i],ma[x][i]
            if n=="shown" and p in("",None) and q in("",None): continue
            if p!=q: dif[n][s,x,*((p,q) if n in("section","kind") else ())]+=1; ex.setdefault((n,s,x),(k,p,q))
for n,c in dif.items():
    print("==",n,len(c)); [print("  ",k,v, ex.get((n,*k[:2])) if n in("shown","selector") else "") for k,v in sorted(c.items(),key=str)]
print("null saves differing:",sum(b["null"][k]!=a["null"][k] for k in b["null"]),"of",len(b["null"]), "exc",sum(str(v).startswith("EXC") for v in a["null"].values()),"errors",sum("errors" in v for v in a["null"].values() if isinstance(v,dict)))
for k in b["null"]:
    if b["null"][k]!=a["null"][k]: print("  ",k,b["null"][k],a["null"][k]); break
g=collections.defaultdict(C); n0=0
def d(p,q):
    if not isinstance(p,dict) or not isinstance(q,dict): return (str(p)[:90],str(q)[:90])
    return tuple((x,p.get(x,"<absent>"),q.get(x,"<absent>")) for x in sorted(p.keys()|q.keys()) if p.get(x,"<absent>")!=q.get(x,"<absent>"))
for k in b["empty"].keys()|a["empty"].keys():
    p,q=b["empty"].get(k),a["empty"].get(k)
    if p==q: n0+=1; continue
    g[k.split("/",1)[1]][str(d(p,q))]+=1
print("== empty-one-field: same",n0,"changed kinds",len(g)); [print("  ",k,dict(v)) for k,v in sorted(g.items())]
print("== flips"); same=0
for k in b["flips"]:
    p,q=b["flips"][k],a["flips"][k]
    if p==q: same+=1
    else: print("  ",k,d(p,q))
print("same",same)

g=collections.defaultdict(list)
for k in b["index"]:
    if b["index"][k]!=a["index"].get(k): g[k.split("/",1)[1],b["index"][k],a["index"].get(k)].append(k.split("/")[0])
print("== settings index: values compared",len(b["index"]),"changed kinds",len(g)); [print("  ",k,len(v),"configs, first",v[0]) for k,v in g.items()]
print("== assistant"); [print("  ",k,str(b["asst"][k])[:420],"|| SAME" if a["asst"][k]==b["asst"][k] else "|| AFTER "+str(a["asst"][k])[:420]) for k in b["asst"]]
print("== walks"); [print("  ",k,"\n     B",str(b["walk"][k])[:420],"\n     A",str(a["walk"][k])[:420]) for k in b["walk"]]
