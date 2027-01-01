import logging,sys
logging.basicConfig(level=logging.WARNING,stream=sys.stdout,format="%(levelname)s %(name)s %(message)s"); logging.captureWarnings(True)
import numpy as np
from custom_components.heatpump_optimizer import zone_learning as z, zone_groups as zg, room_history as rh
n=240; rng=np.random.default_rng(1); H=rh.History(times=[i*30 for i in range(n)])
for r in("climate.a","climate.b"):
    H.rooms[r]={"t":[None if i in(50,51) else 2100+int(rng.integers(-20,20)) for i in range(n)],"target":[None]*n,"call":[None if i in(50,51) else int(10000*rng.integers(0,2)) for i in range(n)]}
H.house={f:([200]*n if f=="outdoor" else [None]*n) for f in rh.HOUSE_FIELDS}
g=[zg.ZoneGroupSpec(k,k,thermal_mass_kwh_per_k=4.0,rooms=("climate."+k,)) for k in "ab"]
print(z.group_identifiability_report(H,g)["groups"])
