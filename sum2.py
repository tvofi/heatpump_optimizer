import json,sys,glob
r={};[r.update(json.load(open(f))) for f in sys.argv[1:]]
print(len(r),"houses; errors",sum("error" in a for h in r.values() for a in h.values()))
for arm in ("up","weak","always","two"):
    for what in ("peak","peak2h"):
        d=sorted(((max(max(0,q)-max(0,p) for p,q in zip(h["null"][what],h[arm][what])),k) for k,h in r.items() if "error" not in h[arm] and "error" not in h["null"]),reverse=True)
        if d: print(f"{arm:7s} {'to 22:00' if what=='peak2h' else 'whole plan'}: >0.3K {sum(x>.3 for x,_ in d)}, >1K {sum(x>1 for x,_ in d)}, most {d[0][0]:.2f}; top {[(k,round(x,2)) for x,k in d[:4]]}")
