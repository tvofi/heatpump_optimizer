"""D5-s3-09, and the probe-window lead: cheap hours 23:00-05:00, one probe per interval and arm hour. Prints the first and last
command, the hours commanded, the sized hours and the result text. From the repository root: python3 <this file>"""
import sys; sys.path[:0]=["tests/hastub","custom_components","tests"]
from datetime import datetime,timedelta,timezone
import numpy as np
from heatpump_optimizer import sysid as S, flow_lift as F
from heatpump_optimizer.draw_range import DrawRange
from heatpump_optimizer.thermal_model import ThermalParameters
def probe(mins,start,price=lambda t:0.1):
    e=S.SystemIdentification(S.SysIdConfig()); p=ThermalParameters()
    t=start; assert e.arm(t,p,0,DrawRange()), e.result
    cmd=[]
    for i in range(40):
        hz=np.array([price(t+timedelta(minutes=15*k)) for k in range(96)])
        q=e.step(t,21.0,5.0,price(t),hz,0,5.0,3.0,1.0,S.HousePlant.of_params(p))
        if q: cmd.append((t.strftime("%H:%M"),q))
        t+=timedelta(minutes=mins)
        if not e.active: break
    return e.kind,cmd[:1]+cmd[-1:],len(cmd)*mins/60,e._step_hours,e.result.reason
# cheap 23-05, dear after 05
pr=lambda t:0.1 if (t.hour>=23 or t.hour<5) else (0.3 if t.hour<12 else 0.2)
for m in (15,30,60,90,120):
    for hh in (0,1,2,4):
        print("PROBE",m,"min armed %02d:00"%hh,*probe(m,datetime(2026,1,5,hh,tzinfo=timezone.utc),pr))
for C,bad in ((lambda:F.ChargeOffset(15.0),-9.0),(F.CouplingShare,5.0)):
    n=F.CHARGE_OFFSET_WINDOW
    c=C(); c.restore([bad]+[.5]*n); print("D5-s3-09 bad entry before window -> samples",len(c.samples))
    c=C(); c.samples=[.7]*6; c.restore([bad]); print("D5-s3-09 refusal keeps stale samples ->",len(c.samples))
