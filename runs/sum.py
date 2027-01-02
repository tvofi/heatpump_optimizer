import json,collections
seen={}
for f in "akm":
    for l in open(f"{f}.jsonl"):
        d=json.loads(l)
        if "error" in d: print("ERR",d); continue
        j=d["job"].split(); opt=[x for x in j[3:] if not x.startswith("ARMS")]
        for t,a in d["arms"].items(): seen[(tuple(j[:3]),tuple(opt),t)]=a
keys={k[:2] for k in seen}
T=collections.defaultdict(lambda:collections.Counter())
def h(a): return sum(max(0,0) for _ in ())
for k in sorted(keys):
    m,r=seen[(*k,"main")],seen[(*k,"rule")]
    for g in (k[0][0],"ALL"+("+opt" if k[1] else ""), "lead "+k[0][1]):
        t=T[g]; t["n"]+=1
        for n,a in (("m",m),("r",r)):
            t[n+"_st"]+=a["starts"]; t[n+"_over"]+=a["over"]; t[n+"_cost"]+=a["cost"]; t[n+"_uh"]+=a["under_h"]; t[n+"_hrs"]+=sum(x>0.05 for x in a["drawn"])/4
        t["lv"]+=r["level"]; t["push"]+=len(r["push"])
for g,t in T.items(): print(f"{g:20s} n {t['n']} starts {t['m_st']}>{t['r_st']} over {t['m_over']:.1f}>{t['r_over']:.1f} cost {t['r_cost']-t['m_cost']:+.2f} of {t['m_cost']:.0f} running h {t['m_hrs']:.0f}>{t['r_hrs']:.0f} level {t['lv']} push {t['push']} uh {t['m_uh']:.1f} {t['r_uh']:.1f}")
for alt in ("nocount_noreach","noreach","nocount","nomean","drop","price0.3","price1.0"):
    ks=[k for k in keys if (*k,alt) in seen]; f=lambda t,n:sum(seen[(*k,t)][n] for k in ks)
    print(f"{alt}: rows {len(ks)}; main/rule/alt starts {f('main','starts')}/{f('rule','starts')}/{f(alt,'starts')} over {f('main','over'):.1f}/{f('rule','over'):.1f}/{f(alt,'over'):.1f} cost rule {f('rule','cost')-f('main','cost'):+.2f} alt {f(alt,'cost')-f('main','cost'):+.2f} push alt {sum(len(seen[(*k,alt)]['push']) for k in ks)} max {max([max(seen[(*k,alt)]['push'],default=0) for k in ks])} same as rule {sum(seen[(*k,alt)]['drawn']==seen[(*k,'rule')]['drawn'] for k in ks)}")
