"""D6-s6-05 / -11 and the 20 narrative.py rows. Real optimize() (no classifier call), then narrative.build/render.
Run from a tree root: PYTHONPATH=tests/hastub:tests:custom_components python3 h_narr.py"""
import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[v]="1"
import numpy as np, profiles as PR
from datetime import datetime
from heatpump_optimizer import optimizer as O, narrative as N, thermal_model as TM
P=TM.ThermalParameters.from_config(PR.house(dhw=False, dhw_enabled=False))
n=96
def solve(wind,surplus,prices):
    opt=O.HeatPumpOptimizer(TM.ThermalModel(P),O.OptimizationConfig())
    st=TM.ThermalState(room_temperature=21.0,slab_temperature=23.0,outdoor_temperature=-3.0)
    r=opt.optimize(inputs=PR.solve_inputs(initial_state=st,prices=prices,outdoor_temps=np.full(n,-3.0),wind_speeds=wind,
        precipitation=np.zeros(n),solar_radiation=np.zeros(n),pv_surplus=surplus,start_time=datetime(2026,1,14)))
    return r
def items(r,prices):
    return N.build({"powers":list(r.power_schedule),"prices":list(prices),"reasons":list(r.space_reasons)},{"powers":[],"prices":[],"reasons":[]},0.25)
prices=np.asarray(PR.prices("winter_narrow" if False else "winter_moderate",datetime(2026,1,14)))[:n]
for label,wind in (("calm",np.full(n,1.0)),("burst_then_calm",None)):
    if wind is None:
        wind=np.full(n,1.0); wind[0:40]=12.0
    r=solve(wind,None,prices)
    it=items(r,prices)
    w=[i for i in it if i["reason"]=="preheat_weather"]
    idx=[i for i,c in enumerate(r.space_reasons) if c=="preheat_weather"]
    after=max(wind[idx[-1]+1:]) if idx and idx[-1]+1<n else None
    print(f"RESULT {label}_preheat_kwh={w[0]['kwh'] if w else 0:.2f} steps={len(idx)} first={idx[:1]} last={idx[-1:]} wind_during={[float(wind[i]) for i in idx[:1]]} max_wind_after_last={after}")
    for l in N.render(w,"en","SEK"): print("   ",l)
for label,s in (("nosun",None),("sun0.15",np.concatenate([np.zeros(32),np.full(32,0.15),np.zeros(32)]))):
    r=solve(np.full(n,1.0),s,prices); it=items(r,prices)
    x=[i for i in it if i["reason"]=="solar_surplus"]
    idx=[i for i,c in enumerate(r.space_reasons) if c=="solar_surplus"]
    can=sum(min(r.power_schedule[i],s[i]) for i in idx)*0.25 if s is not None else 0
    print(f"RESULT {label}_solar_told={x[0]['kwh'] if x else 0:.2f} covered_at_most={can:.2f} steps={len(idx)}")
    for l in N.render(x,"en","SEK"): print("   ",l)
# templates: every language, floor / weather / solar / measured-capacity wording
for code in ("preheat_weather","solar_surplus","room_floor","idle_coasting","idle_capped","idle_fuse"):
    for lang in sorted(N.TEMPLATES):
        if code in N.TEMPLATES[lang]: print("T",code,lang,N.TEMPLATES[lang][code])
print("codes",sorted(N.TEMPLATES["en"]))
