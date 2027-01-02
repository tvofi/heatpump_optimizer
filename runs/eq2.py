"""Commit 4 in kinds of house the note did not run: the reference's own walk has to save 0 on a flat day."""
import sys,json,os
sys.path.insert(0,'./dev/audit/harnesses/r13_objective')
import lived, equal
from concurrent.futures import ProcessPoolExecutor
V={"mixing_valve_mode":"manual"}
K={}
for d in (False,True):
    t=' dhw' if d else ''
    for u,l in (("radiators","radiators"),("floor","floor"),("radiators","floor")):
        K[f'2z {u}/{l} 500 valve{t}']=dict(two_zone=True,dhw=d,buffer_tank_volume=500.0,upper_floor_emitter=u,lower_floor_emitter=l,**V)
    K[f'1z 90 l valve{t}']=dict(two_zone=False,dhw=d,buffer_tank_volume=90.0,**V)
    K[f'2z 90 l valve{t}']=dict(two_zone=True,dhw=d,buffer_tank_volume=90.0,**V)
    K[f'2z 1000 l smart_read{t}']=dict(two_zone=True,dhw=d,buffer_tank_volume=1000.0,mixing_valve_mode="smart_read")
    K[f'2z pump 1.5 kW valve{t}']=dict(two_zone=True,dhw=d,buffer_tank_volume=500.0,heat_pump_max_power=1.5,heat_pump_min_power=0.4,**V)
    K[f'2z small pump gas{t}']=dict(two_zone=True,dhw=d,buffer_tank_volume=500.0,heat_pump_max_power=2.5,heat_pump_min_power=0.5,gas=True,**V)
lived.houses=lambda:K
def go(job):
    der,(h,d)=job
    if der: os.environ['DERATE']=str(der)
    else: os.environ.pop('DERATE',None)
    a=dict(mode="plan",step=15,every=30,hours=24,day_temp=21.0,by_target=False,label="equal")
    return dict(derate=der,**equal.one((h,d,0,a)))
if __name__=='__main__':
    J=[(der,(h,d)) for der in (0,0.3) for d in ('flat','cold') for h in K]
    with ProcessPoolExecutor(4) as ex, open(sys.argv[1],'w') as f:
        for r in ex.map(go,J): f.write(json.dumps(r)+'\n'); f.flush()
