"""head minus main (and pre, anch) per cell from ab.py's rows: objective, booked money, comfort, hot water. usage: table.py <dir>"""
import json,os,sys,glob
A={}
for f in sorted(glob.glob(sys.argv[1]+"/*.jsonl")):
    t=os.path.basename(f).split("-")[0]
    for l in open(f): x=json.loads(l); A.setdefault((x["topo"],x["dhw"],x["day"],x["floor"]),{})[t]=x
print("topo dhw day floor | objective main, head-main (%), pre-main, anch-main | money head-main (SEK, -saving) | K h under floor main, head | K h under target main, head | dhw breach head-main | dhw min main, head | seconds main head")
T=lambda x:x["obj"]+x["breach"]
agg={}
for k,v in A.items():
    e=[(t,x["error"]) for t,x in v.items() if "error" in x]
    if e or len(v)<4: print(k,"ERROR/INCOMPLETE",e,list(v)); continue
    m,h,p,a=(v[t] for t in("main","head","pre","anch")); d=h["obj"]-m["obj"]; mo=m["saving"]-h["saving"]
    print(f'{k[0]:6} {int(k[1])} {k[2]:28} {k[3]:.0f} | {m["obj"]:8.3f} {d:+.3f} ({100*d/abs(m["obj"]):+.2f}%) {p["obj"]-m["obj"]:+.3f} {a["obj"]-m["obj"]:+.3f} | {mo:+.3f} | {m["kh_floor"]:.2f} {h["kh_floor"]:.2f} | {m["kh_target"]:.2f} {h["kh_target"]:.2f} | {h["breach"]-m["breach"]:+.4f} | {m["dhw_min"]:.2f} {h["dhw_min"]:.2f} | {m["sec"]:.1f} {h["sec"]:.1f}')
    g=agg.setdefault((k[0],k[1]),[]); g.append((d,100*d/abs(m["obj"]),mo,h["kh_floor"]-m["kh_floor"],h["obj"]-p["obj"],h["obj"]-a["obj"],h["breach"]-m["breach"]))
print("\ngroup: n, worse/better than main (>0.1 %), mean d objective %, worst %, mean money, mean K h under floor, mean head-pre, mean head-anch, sum breach")
for k,g in agg.items():
    n=len(g); c=list(zip(*g)); print(k,n,sum(x>.1 for x in c[1]),sum(x<-.1 for x in c[1]),*(round(x,3) for x in (sum(c[1])/n,max(c[1]),sum(c[2])/n,sum(c[3])/n,sum(c[4])/n,sum(c[5])/n,sum(c[6]))))
