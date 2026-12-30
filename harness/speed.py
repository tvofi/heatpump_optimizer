import time, copy
from heatpump_optimizer import zone_physics as z
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
n=[0]; o=z._PreparedPlant.__init__
def i(s,*a): n[0]+=1; o(s,*a)
z._PreparedPlant.__init__=i
for nm,f in (("one zone",{}),("two zones",dict(two_zone_enabled=True)),("two zones, valve",dict(two_zone_enabled=True,mixing_valve_mode="manual"))):
    n[0]=0; m=ThermalModel(ThermalParameters(**f)); s=ThermalState(); m.simulate_step(s,1.,0.)
    best=9
    for _ in range(5):
        t=time.perf_counter()
        for _ in range(1500): m.simulate_step(s,1.,0.)
        best=min(best,(time.perf_counter()-t)/1500*1e6)
    print(f"{nm:18s} {best:6.1f} us a lone step, plants built {n[0]}")
