"""learner.py <tree>: what the emitter learner makes of floors and radiators of known strength. The real house is this file's own (minute steps); the learner is the tree's.
Each row: house, true strength as a part of the pump's rating, heat meter yes or no, top of the tank: learned / true after 1, 2, 4 days, windows."""
import sys,os,json,warnings
for k in("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS"): os.environ[k]="1"
warnings.filterwarnings("ignore"); tree=sys.argv[1]; R=os.environ["WT"]+"/"+tree
sys.path[:0]=[R+"/tests",R+"/tests/hastub",R+"/custom_components"]
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from heatpump_optimizer.thermal_model import ThermalParameters as P
from heatpump_optimizer import emitter_learning as EL, emitters as E, valve_store as VS
def house(kind,kw,loss,tank):
    return P(mixing_valve_mode="manual",max_electrical_power=kw,cop_nominal=3.5,internal_gains=0.,heat_loss_coefficient=loss,wind_sensitivity=0.,mixing_valve_target=21.,
      lower_floor_emitter="floor" if kind=="floor" else "radiators",zone_emitters=(("house",(E.Emitter(kind),)),),buffer_tank_volume=tank,slab_heat_transfer=.5,slab_thermal_mass=6.)
def go(a):
    (kind,kw,loss,tank,out),part,meter,margin=a; p=house(kind,kw,loss,tank); lr=EL.EmitterLearner(); sp=EL.zone_specs(p)[0]; floor=kind=="floor"
    rated=p.max_electrical_power*3.5/p.emitter_design_delta_t; ua=part*rated; first=sp.first_total; G=p.slab_heat_transfer; M=p.slab_thermal_mass; cap=E.buffer_capacity(p)
    room=20.; need=loss*(20-out); node=20+need/G if floor else 20.; true=ua/first
    def draw(w,n): return true*EL._zone_unit_draw(sp,w,n,n if floor else None,1.)[0]
    lo,hi=node,95.
    for _ in range(40): mid=(lo+hi)/2; lo,hi=(mid,hi) if draw(mid,node)<need*1.1 else (lo,mid)
    curve=hi; top=curve+margin; tk=curve; res=[]; S=5   # the valve's curve fits this house; the room is simulated and the valve follows it by 2 K per K
    for k in range(4*48):
        on=(k%48) in range(6,18) or (k%48) in range(30,36); Q=0.
        for _ in range(S*6 if k else 0):
            w=min(tk,curve-2*(room-20)); d=draw(max(w,node if floor else room),node if floor else room); h=1/(2*S*6)
            if floor: o=G*(node-room); node+=(d-o)*h/M
            else: o=d
            room+=(o-loss*(room-out))*h/10.
            q=min(3.2*kw,cap*max(0.,top-tk)/h) if on else 0.; Q+=q*h*2
            tk+=(q-d-VS.buffer_loss_kw(p,tk))*h/cap
        w=min(tk,curve-2*(room-20))
        lr.observe(p,EL.make_sample(p,k*.5,tank_c=tk,outlet_c=w,rooms_c=(room,),outdoor_c=out,pump_heat_kw=(Q if meter else None) if on else 0.,pump_on=on,has_heat_meter=meter,has_outlet=True))
        if k in(47,95,191): res.append(round(float(lr.scales[0])/true,2))
    return f"{kind} {kw} kW {loss} {tank:.0f} l {out} C | true {part} | meter {int(meter)} margin {margin} curve {curve:.0f} | {res} n={lr.count} room {room:.1f}"
J=[(h,t,m,d) for h in(("floor",5.,.15,500.,-5.),("floor",7.,.22,300.,-10.),("floor",4.,.1,750.,2.)) for t in(.25,.5,1.,1.5) for m in(False,True) for d in(15.,3.,0.)]
J+=[(h,t,m,d) for h in(("radiators",5.,.15,500.,-5.),("fan_convectors",7.,.22,300.,-10.)) for t in(.25,1.,1.5) for m in(False,True) for d in(10.,1.)]
if __name__=="__main__":
    with ProcessPoolExecutor(2) as x: print("\n".join(x.map(go,J)))
