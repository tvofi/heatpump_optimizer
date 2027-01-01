"""S264: an ordinary solve, whose runs all carry a memo."""
import logging
from hx import *
o = opt_of(house(dhw=False), hours=24.0, minutes=15.0)
s = ThermalState(room_temperature=21.0, slab_temperature=24.0, outdoor_temperature=-3.0)
r = o.optimize(inputs=inputs(s, 96, -3.0, np.tile([1.0, 2.0, 0.5, 1.5], 24)))
print("status", r.status); show("plan", r)
