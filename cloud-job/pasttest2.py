"""As pasttest, but harder and fairer. The truth differs in ways the model cannot know: hot-water use changes by the day (x0.5 to 1.6), sun x0.3 to 1 by the day,
the outdoor sensor is off by up to 1.5 C by the day, efficiency 8 % lower, and heat loss, mass and use differ from what is entered. Seven values tried per figure; is the best near the truth?
Only settings that keep the plant's shape."""
import sys; import checks as K; from pasttest import *; from collections import defaultdict
src=open("checks.py").read().split('if __name__')[0]
def sub(a,b):
    global src; assert a in src,a; src=src.replace(a,b,1)
sub("R[k].append(round(x,2))","R[k].append(round(x,2))\n        if i%96==95 and p.dhw_enabled: m=ThermalModel(dataclasses.replace(p,dhw_daily_consumption=use*rng.uniform(.5,1.6)))")
sub("onoff=cfg.get","use=p.dhw_daily_consumption; sun=rng.uniform(.3,1,days+1); bias=rng.uniform(-1.5,1.5,days+1)\n    onoff=cfg.get")
sub("solar_radiation=np.tile(W[3],days)[i:i+1]","solar_radiation=np.tile(W[3],days)[i:i+1]*sun[i//96]"); sub("(room+rng.normal(0,.1),out[i],","(room+rng.normal(0,.1),out[i]+bias[i//96],")
ns={}; exec(src,ns); F=(.5,.65,.8,1.,1.25,1.55,2.); T=defaultdict(list); t0=time.process_time(); n=0
one=["house_heat_loss_coefficient","house_thermal_mass"]; two=["upper_floor_heat_loss","lower_floor_heat_loss","upper_floor_thermal_mass","lower_floor_thermal_mass","inter_zone_heat_transfer"]
cap=lambda k,v: v
for hn,cfg in H.items():
    p,o=mk(cfg); g=lambda k:cfg.get(k,getattr(p,ATTR.get(k,k),None))
    keys=(two if p.two_zone_enabled else one)+["slab_thermal_mass","slab_heat_transfer","heat_pump_cop_nominal","window_area"]+(["dhw_daily_consumption","dhw_cooling_rate","dhw_tank_volume"] if p.dhw_enabled and not p.combi_tank_active else ["dhw_daily_consumption","buffer_tank_volume"] if p.dhw_enabled else [])
    for seed,cl in enumerate(("winter_cold","winter_mild","shoulder")):
        rng=np.random.default_rng(50+seed); tr=dict(cfg); mul={}
        for k in keys:
            if k in("slab_heat_transfer","inter_zone_heat_transfer","dhw_tank_volume","buffer_tank_volume"): continue
            mul[k]=.92 if "cop" in k else rng.uniform(.85,1.18); tr[k]=g(k)*mul[k]
        try: R=ns["series"](tr,cl,days=10,seed=seed)
        except Exception as e: print(hn,cl,repr(e)[:80]); continue
        for k in keys:
            j=1 if k[:4]=="dhw_" else 0; e=[]
            for f in F:
                c={**cfg,k:g(k)*f}
                try: e.append(replay(c,R,cl)[j])
                except Exception: e.append(np.inf)
                n+=1
            if max(e)-min(e)<.02: T[k].append((None,0)); continue
            b=int(np.argmin(e)); T[k].append((F[b]/mul.get(k,1.),e[b]/e[3]))
print("CPU s per try of ten days",round((time.process_time()-t0)/n,3))
for k,v in T.items():
    x=[a for a,_ in v if a]; print(f"{k:30} runs {len(v):2}  no effect {len(v)-len(x):2}  within 25 % {sum(.8<=a<=1.25 for a in x):2}  off by more than 1.5x {sum(a>1.5 or a<1/1.5 for a in x):2}")
