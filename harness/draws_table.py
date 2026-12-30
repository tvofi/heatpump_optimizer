"""usage: draws_table.py <dir>; head minus head+anchor, paired by draw"""
import json,os,sys
for g in ("combi2","two"):
    R={t:[json.loads(l) for l in open(f"{sys.argv[1]}/{t}-{g}.jsonl")] for t in("head","anch")}
    by={}
    for h,a in zip(R["head"],R["anch"]):
        assert (h["day"],h["seed"])==(a["day"],a["seed"]); T=lambda x:x["obj"]+x["breach"]
        by.setdefault(h["day"],[]).append((100*(h["obj"]-a["obj"])/a["obj"],a["saving"]-h["saving"],h["breach"]-a["breach"],h["kh_floor"]-a["kh_floor"],a["obj"]))
    for d,v in by.items():
        o=[x[0] for x in v]; ob=[x[4] for x in v]
        print(g,d,"objective head-anch %:",[f"{x:+.2f}" for x in o],f"mean {sum(o)/len(o):+.2f}","money SEK mean %+.2f"%(sum(x[1] for x in v)/len(v)),"breach max %+.4f"%max(x[2] for x in v),"| anch own spread over draws %.2f %%"%(100*(max(ob)-min(ob))/min(ob)))
