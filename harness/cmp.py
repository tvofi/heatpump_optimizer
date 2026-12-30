import json,sys
a,b=(json.load(open(p)) for p in sys.argv[1:3]); from collections import Counter,defaultdict
g=defaultdict(list)
for k in sorted(set(a)|set(b)):
    x,y=a.get(k,"<none>"),b.get(k,"<none>")
    if x!=y:
        n,s,w=k.split("|",2)
        if w=="shown" and isinstance(x,dict) and isinstance(y,dict):
            d={f:(x.get(f,"<absent>"),y.get(f,"<absent>")) for f in set(x)|set(y) if x.get(f,"<absent>")!=y.get(f,"<absent>")}
            for f,v in d.items(): g[(s,"shown "+f,str(v[0])[:80],str(v[1])[:80])].append(n)
        else: g[(s,w,json.dumps(x)[:230],json.dumps(y)[:230])].append(n)
print(len(a),len(b),"differing groups",len(g))
for (s,w,x,y),n in g.items(): print(f"[{s}] {w} x{len(n)} e.g. {n[0]}\n   - {x}\n   + {y}")
