"""recount.py DESIGN_TREE: count the rows of proto/r3/compare.txt (compare_capped.txt replacing its namesakes) whose starts or hot-water shortfall grow, per yardstick."""
import re,sys,statistics as st
P={}
for f in("compare.txt","compare_capped.txt"):
    row=None
    for l in open(f"{sys.argv[1]}/proto/r3/{f}"):
        own="own yardstick" in l
        if not own:
            m=re.match(r"\s*(install|table)\s+(.*?)\s*(?:\||number|:)",l)
            if m: row=(m[1],m[2])
            elif not re.search(r"->",l): continue
        if row is None: continue
        d={}
        for k in("water","starts","cold","bill"):
            x=re.search(rf"\b{k}\s+(-?[\d.]+)\s*->\s*(-?[\d.]+)",l)
            if x: d[k]=(float(x[1]),float(x[2]))
        if d: P[row,own]=d
for own in(False,True):
    for s in("install","table"):
        R=[d for (r,o),d in P.items() if o==own and r[0]==s]
        for k in("water","starts","cold","bill"):
            w=[d[k][1]-d[k][0] for d in R if k in d]; up=[x for x in w if x>1e-9]
            print("spike's model" if own else "main's model",s,k,"rows",len(R),"worse",len(up),"better",sum(x<-1e-9 for x in w),"median/max worsening",(round(st.median(up),2),round(max(up),2)) if up else None)
