import sys,json
a,b=[json.load(open(p)) for p in sys.argv[1:3]]
for k in a:
    A={(m,s):(v,r,p,d) for m,s,v,r,p,d in a[k]["writes"]}; B={(m,s):(v,r,p,d) for m,s,v,r,p,d in b[k]["writes"]}
    d=sorted(t for t in set(A)|set(B) if A.get(t,(0,))[0]!=B.get(t,(0,))[0])
    f=lambda x:(x["kwh"],x["starts"],len(x["writes"]),max(w[2] for w in x["writes"]))
    print(k,"| plan",a[k]["plan"],"| base kWh,starts,writes,max",f(a[k]),"head",f(b[k]),"| differing writes",len(d),"passes changed by",{n:sum(c[1]==n for c in b[k]["cause"]) for n in("placed","unplanned")})
    for t in d[:4]: print("    day",t[0]//1440,"min",t[0]%1440,"base",A.get(t),"head",B.get(t))
    for c in b[k]["cause"][:2]: print("    cause",c)
