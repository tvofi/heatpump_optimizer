import sys,json
R={}
for f in sys.argv[1:]:
    for t in("v12","base","head"):
        try: L=open(f"{f}.{t}.out")
        except OSError: continue
        for l in L:
            r=json.loads(l); R.setdefault(json.dumps(r["job"]),{})[t]=r
for k,v in R.items():
    j=json.loads(k); print("##",j["kind"],j["truth"],j["valve"][:6],"out",j["out"],"dr",j.get("drift",0),{a:b for a,b in j.items() if a in("probe","days","tank","step","lag","loss0","leak","kw","loss","dhw","cfg") and not(a=="kw" and b==5 or a=="loss" and b==.15 or a=="days" and b==3)})
    for t,r in v.items():
        if "err" in r: print("  ",t,r["err"][-300:]); continue
        x=r["rows"]; print(f"   {t:4} cost",[y["cost"] for y in x],"lo",[min(y["lo"]) for y in x],"mean",x[-1]["mean"],"underKh",round(sum(y["under"] for y in x),1),"loss",[y["loss"] for y in x][-3:],"ratio",x[-1].get("ratio"),"flow",x[-1].get("flow"),"dhw",min([y.get("dhwlo",99) for y in x]),"trip",r["trips"],"rej",r["rej"],r["s"],"s")
