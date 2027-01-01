"""The second half of limits.py: silent hours, a room under the pump's floor, settings, and loads that come and go."""
import sys
sys.path[:0] = ["tests", "../rv"]
from limits import *


def nodhw(c, now):
    c._thermal_params.dhw_enabled = False


if __name__ == "__main__":
    for s in (0.5, 0.25, 0.1):
        go(f"silent window at {s}", {"silent_mode_windows": "17:15-19:00", "silent_mode_power_fraction": s})
    for kw in (4.2, 4.8, 5.2, 5.4, 5.6):
        go(f"fuse 25 A x1, house {kw} kW", fuse(25, 1), {15: load(kw)})
    go("hot water off in the settings, new plan", None, {16: order(nodhw, True)})
    go("mode off and back 17:16-17:18", None, {16: order(lambda c, n: setattr(c, "_mode", "off")), 18: order(lambda c, n: setattr(c, "_mode", "auto"))})
    b = lambda on: (lambda c, n: boost.held_for(c).set("dhw", on, n, block=True))
    go("blocked and released 17:16-17:18", None, {16: order(b(True)), 18: order(b(False))})
    print("-- a charge the plan itself holds 17:00-17:15, entered 17:02, same flapping load")
    for every in (1, 2, 5):
        go(f"planned charge, fuse flaps every {every} min", fuse(25, 1),
           {3 + k * every: load(5.7 if k % 2 == 0 else 0.3) for k in range(0, 12 // every)}, enter=2, until=30)
    go("one flap: 5.7 at 17:15, 0.3 at 17:20", fuse(25, 1), {15: load(5.7), 20: load(0.3)})
    go("plan interval 30: 5.7 at 17:15 only", fuse(25, 1), {15: load(5.7), 45: load(0.3)}, until=60)
