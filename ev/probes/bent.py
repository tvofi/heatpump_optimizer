import os,sys; sys.argv=["x","none:none"]; sys.path.insert(0,os.path.expanduser("~"))
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from probe_phys import *
S={F:60.,R:5.,G:4.}
def sized(ks): return [em.Emitter(k,S[k]) for k in ks]
worst=(0,);n=0;nb=0;over=0;cmax=0
for (u,l),lay,ev,opt in itertools.product(mix,({},{"topology_layout":"valve_upper_direct_slab"},{"buffer_tank_volume":0.}),(.5,1.),("none","fan","stopped")):
    p=mk(u,l,ev,**lay); p=replace(p,zone_emitters=(tuple(sized(u)),tuple(sized(l))) if isinstance(p.zone_emitters[0],tuple) and p.zone_emitters[0] and isinstance(p.zone_emitters[0][0],em.Emitter) else p.zone_emitters)
    if opt=="fan": p=replace(p,still_fans=("upper",) if not isinstance(p.still_fans,frozenset) else frozenset({"upper"}))
    if opt=="stopped": p=replace(p,zone_water_moves=(("lower",False),))
    m=ThermalModel(p); cs0=em.emitter_circuits(p); nb+=any(c.bend for c in cs0); cmax=max(cmax,len(cs0))
    for sky in ((-5.,3.,0.,120.),(-18.,8.,1.,0.),(9.,1.,0.,500.)):
        cs=vs._valve_draw_circuits(m,st(),*sky[:3])
        for lev in np.linspace(20,60,9):
            h,kw=vs._settled_groups(m,st(),sky,cs,float(lev)); h.buffer_tank_temperature=float(lev); h.outdoor_temperature=sky[0]
            s=m.simulate_step(h,0.0,*sky,0.001); n+=1
            e=max(abs(getattr(s,a)-getattr(h,a)) for a in ("upper_floor_temperature","lower_floor_temperature","slab_temperature")+(("upper_slab_temperature",) if em.floor_slabs(p)[0] is not None else ()))/0.001
            over+=e>0.05
            if e>worst[0]: worst=(e,u,l,lay,ev,opt,sky,float(lev),kw,[(round(c.ua,3),c.bend) for c in cs0])
print(f"RESULT bent_settled n={n} houses_with_bend={nb} max_circuits={cmax} over_0.05={over} worst={worst}")
