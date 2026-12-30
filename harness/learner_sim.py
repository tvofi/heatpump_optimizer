"""Independent plant (own formulas) -> readings -> main's EmitterLearner. Usage: learner_sim.py <repo>"""
import sys, math, random
R=sys.argv[1]; sys.path[:0]=[R+"/tests/hastub",R+"/custom_components",R]
from custom_components.heatpump_optimizer.thermal_model import ThermalParameters
from custom_components.heatpump_optimizer import emitter_learning as EL, emitters as E
def house(kind="radiators",tank=0.58,loss=0.15):
    return ThermalParameters(heat_loss_coefficient=loss, lower_floor_emitter=kind, mixing_valve_mode="manual",
        buffer_tank_volume=tank/0.00116, max_electrical_power=4.0)
def run(p, true, days=14, step=0.25, pump_kw=9.0, on=40., off=45., q=0.0, noise=0.0, meter=True, solar=0.0, out=-8., seed=1, sep=True, qroom=0.0, curve=True, room=21.0, trace=None):
    rnd=random.Random(seed); lr=EL.EmitterLearner(); lr.ensure_specs(p); sp=EL.zone_specs(p)[0]
    ua1=sp.first_total; bend=sp.first_values[0][2]; C=E.buffer_capacity(p); loss=sp.configured_loss_kw_per_k; M=sp.air_mass_kwh_per_k
    T=on; pump=False; tr=room; h=0.0; dis=0; first=None; ds=0.01
    ts=tr+2
    rd=lambda x,k: round(x/k)*k if k else x
    while h<days*24:
        outd=out+4*math.sin(2*math.pi*h/24); hh=h%24
        # steady room: thermostat-like flow so rooms hold; outlet = what the curve needs, capped by tank
        need=max(0.0,loss*(tr-outd)-sp.internal_gain_kw+ (0.5*(room-tr)))
        x=30*(need/(true*ua1*30))**(1/(1+bend)) if need>0 else 0
        E_kwh=0; n=int(round(step/ds))
        for _ in range(n):
            if T<=on: pump=True
            if T>=off: pump=False
            node=ts if sp.has_slab else tr
            xx=min(x if not sp.has_slab else need/(true*ua1), max(0.,T-node))
            qd=true*ua1*xx*((xx/30)**bend if xx>0 else 0)
            hp=pump_kw if pump else 0.0; E_kwh+=hp*ds
            T+=ds*(hp-qd-p.buffer_tank_heat_loss_coefficient*(T-p.buffer_room_temp))/C
            sun=solar*max(0,math.sin(math.pi*(hh-9)/6)) if 9<hh<15 else 0
            if sp.has_slab:
                qs=sp.slab_transfer_kw_per_k*(ts-tr); ts+=ds*(qd-qs)/sp.slab_mass_kwh_per_k
            else: qs=qd
            tr+=ds*(qs+sp.internal_gain_kw+sun-loss*(tr-outd))/M
        h+=step
        node=ts if sp.has_slab else tr
        s=EL.make_sample(p,h,tank_c=rd(T+rnd.gauss(0,noise),q),outlet_c=node+xx,rooms_c=(rd(tr,qroom),),outdoor_c=outd,
            pump_heat_kw=(E_kwh/step) if meter or E_kwh==0 else None,pump_on=E_kwh>0,has_heat_meter=meter,has_outlet=True,separable=(sep,))
        lr.observe(p,s); dis+=lr.states_disagree
        if first is None and lr.states_disagree: first=h
        if trace is not None and int(h*4)%96==0: trace.append(round(float(lr.scales[0]),3))
    return lr,dis*step,first
if __name__=="__main__":
    print("kind true | scale err% windows days reason | hours held by states_disagree (first at h)")
    for kind in ("radiators","floor_heating"):
        for true in (0.15,0.3,0.6,1.0,2.0):
            for lab,kw in (("ideal",{}),("tank 0.5K steps",dict(q=0.5)),("noise .1K",dict(noise=.1)),("no meter",dict(meter=False)),("5min",dict(step=1/12))):
                p=house(E.EMITTER_FLOOR if kind!="radiators" else E.EMITTER_RADIATORS); tr=[]
                try: lr,d,f=run(p,true,trace=tr,**kw)
                except Exception as e: print(kind,true,lab,"EXC",repr(e)); continue
                s=float(lr.scales[0]); print(f"{kind:13s} {true:4} {lab:16s} {s:6.3f} {100*(s/true-1):+7.1f}% n={lr.count:4d} d={lr.zone_counts} {str(lr.reason):15s} dis={d:6.1f}h first={f} day1..3={tr[:3]}")
