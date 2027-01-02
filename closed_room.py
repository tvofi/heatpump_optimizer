"""A room whose thermostat stands at 12: does it matter that a room wish is read no lower than the room's minimum?

The approved design's spike, heat-told pump, room 1 of 4 closed by its own thermostat at 12, a winter day. The plan is made
with the wish read as `read` (19 is the band's lowest here, 12 what stands on the thermostat) and then judged by the house
itself. Metric: the bill, kWh of heat in the day, and the other rooms' mean temperature, wanted at 21.
Control: every thermostat open and every room wanted at 21, planned twice.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import spike as S  # noqa: E402


def plan(read, stands, link):
    h = S.house(want=(read, 21., 21., 21.), link=link)
    found = np.array([stands, S.FREE, S.FREE, S.FREE])
    s = S.Case(h, "direct", found=found, cop=3.5)
    return s, s.x0


for link in (0.03, 0.10):
    print(f"heat through the inner walls {link:.2f} kW/K")
    for name, read, stands in (("control: open, wanted at 21", 21., S.FREE), ("stands at 12, read as 12", 12., 12.), ("stands at 12, read as 19", 19., 12.), ("stands at 12, read as 21", 21., 12.)):
        s, x = plan(read, stands, link)
        r = s.eval(x, s.free, track=True)
        T = r[5][0]
        print(f"  {name:30s} heat {x[:S.N].sum() * S.DT:6.1f} kWh  bill {float(r[1][0]):6.2f}  other rooms {T[:, 1:].mean():6.2f}, warmest {T[:, 1:].max():6.2f}  room 1 {T[:, 0].mean():6.2f}")
