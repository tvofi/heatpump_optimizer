"""No power meter: the pump is taken as off because the plan says so, while it runs at a low level (frost hold, own thermostat)."""
import sys; import learner_sim as L; EL,E=L.EL,L.E; import math
def go(kind,true,hid,share):
    p=L.house(kind); lr=EL.EmitterLearner(); lr.ensure_specs(p); sp=EL.zone_specs(p)[0]; ua=sp.first_total; b=sp.first_values[0][2]; C=E.buffer_capacity(p); T=50.; h=0.; step=.25; ds=.01
    while h<24*10:
        runs=(h%24)<24*share; plan_on=T<=38 or getattr(go,'on',False); go.on=plan_on and T<50
        node=21.+(4.3/sp.slab_transfer_kw_per_k if sp.has_slab else 0)
        for _ in range(25):
            x=max(0,min(T,node+30*(4.3/(true*ua*30))**(1/(1+b)))-node); q=true*ua*x*((x/30)**b if x else 0)
            T+=ds*((9. if go.on else (hid if runs else 0))-q)/C
        h+=step
        s=EL.make_sample(p,h,tank_c=T,outlet_c=node+x,rooms_c=(21.,),outdoor_c=-8.,pump_heat_kw=None,pump_on=go.on,has_heat_meter=False,has_outlet=True,room_frozen=True)
        lr.observe(p,s)
    return float(lr.scales[0]),lr.count,lr.reason
for k in (E.EMITTER_RADIATORS,E.EMITTER_FLOOR):
    for hid,share in ((0,0),(1.5,.3),(3.,.1),(3.,.2),(3.,.3)):
        s,n,r=go(k,.3,hid,share); print(f"{k:10s} true 0.3, hidden {hid} kW in {share:.0%} of the day: learned {s:.3f} ({100*(s/.3-1):+.0f}%) windows {n} {r}")
