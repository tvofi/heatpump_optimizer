import os,sys; sys.argv=["x","none:none"]; sys.path.insert(0,os.path.expanduser("~"))
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from probe_phys import *
from heatpump_optimizer import sysid as S, zone_learning as zl
n=0; worst=(0,);tw=0;errs=[]
for (u,l),lay,ev,v in itertools.product(mix,layouts,(0.,1.),("none","manual","smart_read","smart_write")):
    try: p=mk(u,l,ev,v,**{k:x for k,x in lay.items()})
    except Exception as e: errs.append(("mk",repr(e)[:80])); continue
    p=replace(p,mixing_valve_target=60.) if v!="none" else p
    m=ThermalModel(p)
    for ob,out in ((21.,-5.),(19.,-15.),(21.,8.)):
        try:
            s,q=S._held_groups(m,ob,out); n+=1
            cs=vs._valve_draw_circuits(m,s,out,0.,0.)
            # independent balance: heat into the house equals its loss, wide-open circuits at the driver
            loss=vs.zone_loss(m,[0.],[0.])[0]; air=np.array([s.upper_floor_temperature,s.lower_floor_temperature])
            need=float(loss@(air-out))-p.internal_gains
            stood=p.buffer_tank_heat_loss_coefficient*(s.buffer_tank_temperature-p.buffer_room_temp) if v!="none" else 0.
            e=abs(q-stood-need)
            if v!="none":
                sl=[s.upper_slab_temperature,s.slab_temperature]; g=sum(float(em.bent(c.ua*(s.buffer_tank_temperature-nd),s.buffer_tank_temperature-nd,c.bend)) for c in em.emitter_circuits(p) for nd in [air[c.zone] if c.slab is None else sl[c.zone]])
                e=max(e,abs(g-need))
            if e>worst[0]: worst=(e,u,l,lay,ev,v,ob,out)
            kw=zl.zone_emitter_heat_kw(p,s,s.buffer_tank_temperature)
            if kw: tw=max(tw,abs(sum(kw.values())-need))
            vs.valve_top_equilibrium(m,s,out,0.,0.,0.) if v!="none" else None
        except Exception as e: errs.append((u,l,lay,ev,v,repr(e)[:100]))
print(f"RESULT experiment_start n={n} worst_imbalance_kw={worst} zone_heat_read_off_by={tw} errors={len(errs)} {errs[:3]}")
