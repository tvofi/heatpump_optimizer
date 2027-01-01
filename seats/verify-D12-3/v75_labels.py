"""V2 of D12-s3-75. Run: python3 $HOME/verify-D12-3/v75_labels.py
Metric: wrong labels over every ordered pair of tabled platforms (A complete, B one table entity short of its signature),
truth = the platform owning the entity the role resolved to; plus whether roles/entity ids themselves are ever wrong."""
import common
from custom_components.heatpump_optimizer import device_prefill as d
def recs(p,full):
    t,sig,sep=d._SOURCES[p]; out=[]
    pairs=list(dict.fromkeys(list(t)+[x for g in sig for x in g]))
    return p,pairs,sig,sep
wrong=tot=badid=0
R=d.EntityRecord
def rec(p,pair,sep,i): 
    return R(p,f"dev{sep}{pair[1]}",f"{pair[0]}.{p}_{i}","n",device_class="temperature",unit="°C")
for a in d._SOURCES:
    for b in d._SOURCES:
        if a==b: continue
        _,pa,sa,sepa=recs(a,1); _,pb,sb,sepb=recs(b,0)
        ra=[rec(a,x,sepa,i) for i,x in enumerate(pa)]
        for miss in range(len(sb)):
            rb=[rec(b,x,sepb,i) for i,x in enumerate(pb) if x not in sb[miss]]
            if not rb: continue
            res=d.resolve_with_fallback(ra+rb); own={r.entity_id:r.platform for r in ra+rb}
            n=sum(res.source[k]!=own[v.entity_ids[0]] and res.source[k] in d._SOURCES for k,v in res.roles.items()); wrong+=n; tot+=len(res.roles)
            badid+=sum(own[v.entity_ids[0]]!=a for k,v in res.roles.items() if res.source[k] in d._SOURCES)
            print(f"RESULT complete={a} incomplete={b} missing_group={miss}: wrong={n} of {len(res.roles)} text={d.disclaimer(res)['matched_sources']!r}")
print(f"RESULT wrong_labels={wrong} of {tot}; roles resolved to the unmatched platform={badid}"); common.tail()
