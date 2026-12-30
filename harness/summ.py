"""summ.py <a.json> <b.json>: cmp.py's differing rows, grouped by page, row kind and what changed."""
import json,sys,re,collections
a,b=(json.load(open(p)) for p in sys.argv[1:3]); g=collections.Counter()
for k in sorted(set(a)|set(b)):
    x,y=a.get(k,"<none>"),b.get(k,"<none>")
    if x==y: continue
    _,s,w=k.split("|",2)
    if w=="shown": g[(s,"shown","")]+=1; continue
    if x=="<none>" or y=="<none>": g[(s,w,"row only on one side")]+=1; continue
    if w.startswith("refuse"):
        kind="refuse "+w.split()[1].rstrip(",")
        what=",".join(f for f in sorted(set(x)|set(y)) if x.get(f)!=y.get(f))
        g[(s,kind,f"{what}; errors {'kept' if x.get('errors') else 'none'}->{'kept' if y.get('errors') else 'none'}")]+=1
    else:
        d={f:(x.get("delta",{}).get(f,"-"),y.get("delta",{}).get(f,"-")) for f in set(x.get("delta",{}))|set(y.get("delta",{}))}
        d={f:v for f,v in d.items() if v[0]!=v[1]}
        g[(s,w,json.dumps(d,sort_keys=True)+("" if x.get("errors")==y.get("errors") else f" errors {x.get('errors')}->{y.get('errors')}"))]+=1
for k,n in sorted(g.items()): print(*k,f"x{n}",sep=" | ")
