import re,collections,statistics as s
def load(n):
    d=collections.defaultdict(list)
    for l in open(f"<box>/wf/logs/hard-{n}.txt"):
        assert l.startswith("HARD "), l
        p=l.split(); d[p[1]].append({k:v for k,v in (x.split("=") for x in p[2:])})
    return d
f,b,b2=load("sepout"),load("base"),load("base2")
print("null", all(b[k]==v for k,v in b2.items()), len(b2), "rows")
print("base ratios all 1:", all(float(r['r2'])==1==float(r['r3']) for v in b.values() for r in v))
print("row free_r2/r3 free_err2/3 unl2/3 worse_groupseeds rmse_free rmse_gated level_free level_gated")
tot=collections.Counter()
for k,v in f.items():
    m=lambda d,c:s.mean(float(r[c]) for r in d)
    w=sum((float(r[f'err{g}'])>float(r[f'unl{g}']))  for r in v for g in (2,3))
    mw=sum((float(r['err2'])+float(r['err3']))>(float(r['unl2'])+float(r['unl3'])) for r in v)
    rw=sum(float(a['rmse'])>float(c['rmse']) for a,c in zip(v,b[k]))
    t=k[0]; tot[t,'gs']+=w; tot[t,'mean']+=mw; tot[t,'rmse']+=rw; tot[t,'n']+=len(v)
    print(f"{k} {m(v,'r2'):.2f}/{m(v,'r3'):.2f} {m(v,'err2'):.3f}/{m(v,'err3'):.3f} {m(v,'unl2'):.1f}/{m(v,'unl3'):.1f} {w}/6 {m(v,'rmse'):.3f} {m(b[k],'rmse'):.3f} {m(v,'level_err'):.3f} {m(b[k],'level_err'):.3f}")
for t in "TMN": print(t,"groupseeds_worse",tot[t,'gs'],"of",2*tot[t,'n'],"| seeds_mean_err_worse",tot[t,'mean'],"| seeds_rmse_worse_than_gated",tot[t,'rmse'],"of",tot[t,'n'])
