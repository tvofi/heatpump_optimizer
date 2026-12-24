"""How long each command of an experiment stands, when the next cycle comes the interval in force after this one
(as coordinator._schedule_next_cycle hands it to the scheduler). python sylast.py from a tree root."""
import sys
sys.path[:0]=["tests/hastub","custom_components","tests"]
from datetime import datetime,timedelta,timezone
import numpy as np
from heatpump_optimizer import sysid as S
from heatpump_optimizer.draw_range import DrawRange
from heatpump_optimizer.thermal_model import ThermalParameters
price=lambda t:0.1 if (t.hour>=23 or t.hour<5) else 0.3
def run(kind,mins,late=5):
    e=S.SystemIdentification(S.SysIdConfig()); p=ThermalParameters(); t=datetime(2026,1,5,23,0,tzinfo=timezone.utc)
    e.arm(t,p,0 if kind!="fit" else 0,DrawRange())
    e.kind=dict(probe=S.KIND_PROBE,sweep=S.KIND_SWEEP,fit=S.KIND_FIT)[kind]
    if kind=="sweep" and not e._sweep: e._sweep=((0,1.0),(0,1.6),(0,2.2),(0,2.8))
    out=[]; inforce=getattr(e,"interval_in_force",lambda c:c)
    for _ in range(80):
        hz=np.array([price(t+timedelta(minutes=15*k)) for k in range(96)])
        q=e.step(t,21.0,5.0,price(t),hz,0,5.0,3.0,1.0,S.HousePlant.of_params(p))
        nxt=inforce(float(mins),t)
        if q is not None: out.append((t.strftime("%H:%M"),round(q,2),e.phase,nxt))
        t+=timedelta(minutes=nxt,seconds=late)
        if not e.active: break
    return out,e.result.reason
for kind in("probe","sweep","fit"):
    for m in(30,60,120):
        o,r=run(kind,m); print(kind,m,"min configured:",r); print("    commands (start, kW, minutes until the next cycle):",[(a,b,d) for a,b,_,d in o])
