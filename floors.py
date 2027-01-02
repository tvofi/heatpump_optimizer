"""Every golden house solved once: a digest of the plan, and the settled comfort against each floor worked out by hand.
Run from a tree's root: floors.py <part> <parts>"""
import os,sys,json,hashlib,logging
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[v]="1"
sys.path[:0]=["tests","custom_components","tests/hastub"]
import numpy as np
logging.disable(logging.CRITICAL)
import golden as G
from heatpump_optimizer import optimizer as O
C=O.HeatPumpOptimizer; orig=C.optimize; got={}
def opt(self,*,inputs):
    r=orig(self,inputs=inputs); got.update(self=self,f=inputs.forecast,r=r,x=inputs); return r
C.optimize=opt
asked=[]; short=O.shortfall_kw   # the step targets the settlement is asked at: the schedule's, read where they enter
def spy(m,t,*a): asked.append(t); return short(m,t,*a)
O.shortfall_kw=spy
part,parts=int(sys.argv[1]),int(sys.argv[2])
names=sys.argv[3].split(",") if len(sys.argv)>3 else list(G.SCENARIOS)
for name in names[part::parts]:
    asked.clear()
    try: cap=G.capture(name,G.SCENARIOS[name])
    except BaseException as e: print(json.dumps(dict(home=name,error=repr(e)[:200])),flush=True); continue
    s,f,r=got["self"],got["f"],got["r"]; p=s.model.params; m=s.model
    dig=hashlib.sha256(json.dumps(cap,sort_keys=True,default=str).encode()).hexdigest()[:16]
    row=dict(home=name,capture=dig,two=bool(p.two_zone_enabled))
    st=r.settlement_schedule
    other=[{k:v for k,v in x.items() if k!="comfort_kw"} for x in st]
    row["settle_rest"]=hashlib.sha256(json.dumps(other).encode()).hexdigest()[:16]
    row["comfort"]=round(sum(x["comfort_kw"] for x in st),4)
    if p.two_zone_enabled and not p.nzone_active:
        ext=getattr(f,"external_heat_kw",None)
        a=p.upper_floor_area_ratio; su=p.solar_upper_fraction; hand=[0.,0.]
        for i in range(len(st)):
            w,pr,sun=float(f.wind_speeds[i]),float(f.precipitation[i]),0. if f.solar_radiation is None else float(f.solar_radiation[i])
            sol=m.compute_solar_gain(sun); out=float(f.outdoor_temps[i])
            for k,(ua,ar,ss,t,ex) in enumerate(((p.upper_floor_heat_loss,a,su,r.upper_temp_trajectory,1.),(p.lower_floor_heat_loss_learned,1-a,1-su,r.lower_temp_trajectory,.5))):  # ex: the lower floor stands half in the ground
                u=m.effective_heat_loss_coefficient(ua,w*ex,pr*ex); free=sol*ss+p.internal_gains*ar
                need=lambda T:max(0.,u*(T-out)-free)
                hand[k]+=(need(asked[-len(st)+i])-need((t[i]+t[i+1])/2))/st[i]["steady_cop"]
        row["hand_upper_lower"]=[round(x,4) for x in hand]; row["hand"]=round(sum(hand),4)
        row["mean_upper_lower"]=[round(float(np.mean(x)),2) for x in (r.upper_temp_trajectory,r.lower_temp_trajectory)]; row["target"]=s.target
    print(json.dumps(row),flush=True)
