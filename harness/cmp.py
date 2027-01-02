import json,sys
a,b=[json.load(open(f)) for f in sys.argv[1:3]]; full="-a" in sys.argv
for n in a:
    x,y=a[n],b[n]
    if "ERR" in x or "ERR" in y: print("ERR",n,x.get("ERR"),y.get("ERR")); continue
    key=lambda r:[r["switch"],r["every"]]
    nx,ny=len(x["log"]),len(y["log"])
    if key(x)==key(y) and nx==ny and [l[:3] for l in x["log"]]==[l[:3] for l in y["log"]]: 
        if full: print("same",n)
        continue
    print("DIFF",n)
    print("   sw",x["switch"],"\n   ->",y["switch"]) if x["switch"]!=y["switch"] else print("   sw same",x["switch"])
    for e in x["every"]:
        if x["every"][e]!=y["every"][e]: print("     ",e,x["every"][e],"->",y["every"][e])
    print("   calls",nx,ny,"stuck",x["stuck"],y["stuck"],x["err"][:80],y["err"][:80])
