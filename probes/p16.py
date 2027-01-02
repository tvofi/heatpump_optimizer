"""CPU cost of one payload build and of the plan sensor's attributes, by number of zones."""
from lib import *
import time
A = za.ZoneAnswer
KINDS = ("slab", "direct", "none", "direct")
for k in (0, 1, 3, 8, 32):
    ans = tuple(A(f"Room {i}", (f"sensor.z{i}",), KINDS[i % 4] if k > 1 else "slab", 12.0 + i, day_c=18.0 + i % 5) for i in range(k))
    c, e = house(ans, {f"sensor.z{i}": 20.0 + i % 3 for i in range(k)})
    cycle(c)
    sensor = sn.SpaceHeatingPlanSensor(c, e)
    for name, fn in (("payload", c._build_data_dict), ("attributes", lambda: sensor.extra_state_attributes)):
        best = []
        for _ in range(7):
            t0 = time.process_time(); [fn() for _ in range(20)]; best.append((time.process_time() - t0) / 20 * 1000)
        print(f"{k:3d} zones {name}: {sorted(best)[1]:.2f} ms CPU")
