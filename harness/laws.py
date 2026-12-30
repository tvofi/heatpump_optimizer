"""Do the two trees hold the same physics? The same random houses, 24 h in steps of 1 minute 53 s (0.25/8 h), written per tree, then compared.
    python laws.py run OUT [n]      python laws.py cmp A B"""
import sys, pickle, collections
import numpy as np
if sys.argv[1]=="cmp":
    a,b=[pickle.load(open(x,"rb")) for x in sys.argv[2:4]]; t=collections.defaultdict(list)
    for k in a:
        if k not in b or isinstance(a[k],str) or isinstance(b[k],str): t[k[1]+"  ERROR "+(a[k] if isinstance(a[k],str) else str(b.get(k)))[:60]].append((0,"")); continue
        d={q:float(np.abs(a[k][q]-b[k][q]).max()) for q in a[k]}; w=max((q for q in d if q!="buffer"),key=d.get); t[k[1]].append((d[w],w,d["buffer"]))
    print(f"{'kind of house':44s} houses  worst room or slab, K        worst tank, K   over 0.05 K")
    for l in sorted(t):
        v=t[l]
        if len(v[0])==2: print(l,len(v)); continue
        m=max(v); print(f"{l:44s} {len(v):4d}   {m[0]:8.4f} {m[1]:10s} {max(x[2] for x in v):14.4f} {sum(x[0]>.05 for x in v):8d}")
    sys.exit()
from heatpump_optimizer import const as C, emitters as em
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState, WeatherSeries
R_,F_=C.EMITTER_RADIATORS,C.EMITTER_FLOOR; rng=np.random.default_rng(99); U=lambda a,b: float(rng.uniform(a,b)); out={}
for k in range(int(sys.argv[3]) if len(sys.argv)>3 else 640):
    two=bool(k%2); valve=("none","manual","smart_read" if False else "manual","direct")[k//2%4]; up,low=[(None,None),(R_,R_),(R_,F_),(F_,R_),(F_,F_)][k//8%5]; both=k//40%4==3
    f=dict(two_zone_enabled=two,max_electrical_power=U(1,4),slab_thermal_mass=U(.3,1.) if low==R_ and k%3 else U(2,20),slab_heat_transfer=U(.3,2),internal_gains=U(0,.6),heat_loss_coefficient=U(.05,.35),
      room_thermal_mass=U(3,12),buffer_tank_volume=U(100,1000),radiator_power_fraction=U(.05,.95),upper_floor_area_ratio=U(.1,.9),upper_floor_thermal_mass=U(2,8),lower_floor_thermal_mass=U(2,8),
      upper_floor_heat_loss=U(.03,.2),lower_floor_heat_loss=U(.03,.2),inter_zone_transfer=U(.05,.5),wind_sensitivity=.02,upper_floor_emitter=up,lower_floor_emitter=low)
    tgt=U(20,23); s=dict(room_temperature=U(18,22),slab_temperature=U(20,27),upper_floor_temperature=U(18,22),lower_floor_temperature=U(18,22),buffer_tank_temperature=U(28,48)); o,ext,p1,p2=U(-15,8),float(k%5==0)*U(0,3),U(0,1),U(0,1)
    if valve!="none": f.update(mixing_valve_mode="manual",mixing_valve_target=tgt)
    if valve=="direct": f["topology_layout_override"]=C.TOPOLOGY_VALVE_UPPER_DIRECT_SLAB
    n=(f"two zones, {up or 'unset'} / {low or 'unset'}" if two else f"one zone, {low or 'unset'}")+(" + both lists" if both else "")+f", {valve}"
    try:
        p=ThermalParameters(**{a:b for a,b in f.items() if b is not None},**(dict(zone_emitters=em.read_zone_emitters({z:[{"kind":"radiators","size":3.},{"kind":"floor","size":30.}] for z in em.zone_ids(two)})[0]) if both else {}))
        N=96*8; kw=np.where(np.arange(N)//64%2==0,p1,p2)*p.max_electrical_power
        b=ThermalModel(p).simulate_trajectory_batch(ThermalState(**s),kw[None],WeatherSeries(outdoor_temps=np.full(N,o),wind_speeds=np.full(N,3.),external_heat_kw=np.full(N,ext)),dt_hours=.25/8)
        out[k,n]={q:np.array(b[q][0]) for q in ("room","upper","lower","slab","buffer")}
    except Exception as e: out[k,n]=f"{type(e).__name__} {e}"
pickle.dump(out,open(sys.argv[2],"wb"))
