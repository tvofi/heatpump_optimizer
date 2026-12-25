"""How much could figures suggested by a language model add, at best? No model is called.
"perfect" stands for the best model there can be: it always suggests the TRUE value. "bad" suggests 1.7 times or 1/1.7 of the truth.
"arithmetic" tries seven values and takes the best. All three must pass the same proof before the user sees them: over ten past days the room (or tank) error
falls by at least 10 % and 0.05 C against the typed value. Truth and days as in pasttest2: use and sun change by the day, sensor off, efficiency 8 % lower.
Typed: right, 0.65 or 1.55 times the truth.
READING, written before the run: a model's figures are truly helpful for a setting only if BOTH hold with a wrong typed value:
 (1) perfect is shown in at least 80 % of runs and bad in at most 10 %  (the proof can carry a suggestion), and
 (2) perfect is shown at least 20 percentage points more often than arithmetic ends within 25 % of the truth (there is room for a model).
If (1) fails, no figure for that setting can be proven, whoever suggests it. If (2) fails, arithmetic does it without a model."""
src=open("pasttest2.py").read(); exec(src[:src.index("for hn,cfg in H.items():")])
import json
KEYS=one+two+["slab_thermal_mass","slab_heat_transfer","heat_pump_cop_nominal","window_area","dhw_daily_consumption","dhw_cooling_rate","dhw_tank_volume","buffer_tank_volume"]
def main(houses=None):
    C=defaultdict(lambda:defaultdict(int))
    for hn,cfg in H.items():
        if houses and hn.split()[0] not in houses: continue
        p,o=mk(cfg); g=lambda k:cfg.get(k,getattr(p,ATTR.get(k,k),None))
        keys=[k for k in KEYS if g(k) is not None and not(k in one and p.two_zone_enabled) and not(k in two and not p.two_zone_enabled) and not(k[:4]=="dhw_" and not p.dhw_enabled) and not(k in("dhw_cooling_rate","dhw_tank_volume") and p.combi_tank_active)]
        for seed,cl in enumerate(("winter_cold","winter_mild","shoulder")):
            rng=np.random.default_rng(50+seed); mul={k:.92 if "cop" in k else rng.uniform(.85,1.18) for k in keys if k not in("slab_heat_transfer","inter_zone_heat_transfer","dhw_tank_volume","buffer_tank_volume")}
            R=ns["series"]({**cfg,**{k:g(k)*m for k,m in mul.items()}},cl,days=10,seed=seed)
            for k in keys:
                j=1 if k[:4]=="dhw_" else 0; T=g(k)*mul.get(k,1.); memo={}
                def err(x):   # x = value as a multiple of the truth; every other setting stays as typed
                    x=round(x,4)
                    if x not in memo:
                        try: memo[x]=replay({**cfg,k:T*x},R,cl)[j]
                        except Exception: memo[x]=float("inf")
                    return memo[x]
                for w in(1.,.65,1.55):
                    e0=err(w); shown=lambda x:err(x)<.9*e0 and err(x)<e0-.05; c=C[k,w]; c["runs"]+=1
                    b=w*F[int(np.argmin([err(w*f) for f in F]))]; near=.79<=b<=1.26
                    c["perfect"]+=shown(1.) and w!=1; c["bad"]+=shown(1.7) if w<=1 else shown(1/1.7) if w>1 else 0; c["arith_right"]+=shown(b) and near; c["arith_wrong"]+=shown(b) and not near
                    print(json.dumps(dict(house=hn.split()[0],clim=cl,key=k,typed=w,e_typed=round(e0,3),e_true=round(err(1.),3),arith=round(b,2),e_arith=round(err(b),3))),flush=True)
    for k in KEYS:
        r=C[k,.65]; q=C[k,1.55]; n=r["runs"]+q["runs"]; z=C[k,1.]
        if not n: continue
        s=lambda a:r[a]+q[a]; one_=s("perfect")>=.8*n and s("bad")<=.1*n; room=s("perfect")-s("arith_right")>=.2*n
        print(f"# {k:28} wrong typed {n:2}: perfect shown {s('perfect'):2} bad shown {s('bad'):2} arithmetic shown right {s('arith_right'):2} wrong {s('arith_wrong'):2} | right typed {z['runs']:2}: arithmetic spoils {z['arith_wrong']:2} bad shown {z['bad']:2} | "+("MODEL COULD HELP" if one_ and room else "arithmetic does it" if one_ else "cannot be proven"),flush=True)
if __name__=="__main__": main(sys.argv[1:])
