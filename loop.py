"""Does a pump under the power loop need the rooms' shift, and where?

The loop's own step (power_loop.step of its prototype), one pass a minute for 8 h, on a small plant: 50 l of water, circuits
that carry 0.4 kW/K open and `carry` as the rooms limit them, air 21, planned 1.2 kW at a COP of 3.5. The pump moves its draw
by 0.05 kW a minute for each kelvin its target stands over its water, between 0.5 and 3 kW, stops 2 K over the target and
starts 2 K under. The shift is the design's: the water the limited circuits need less the water all would need.
Metric: mean draw over the last 4 h against the 1.2 kW planned, water, and stops. Control: all circuits open, shift 0.
Run from the root of a tree with power_loop.py: PYTHONPATH=tests/hastub python3 loop.py
"""
import os
import sys
from datetime import datetime, timedelta, timezone

sys.path[:0] = [os.path.join(os.getcwd(), "tests"), os.path.join(os.getcwd(), "custom_components")]
from heatpump_optimizer import power_loop as L  # noqa: E402
from heatpump_optimizer.inputs import SetpointGrid  # noqa: E402

PLAN, COP, AIR, OPEN, C = 1.2, 3.5, 21.0, 0.4, 0.058
T0 = datetime(2027, 1, 13, 6, tzinfo=timezone.utc)
GRID = SetpointGrid("°C", 0.1, 7.0, 60.0)


def run(arm, carry):
    need = PLAN * COP
    base, shift = AIR + need / OPEN, need / carry - need / OPEN
    w, draw, state, written, stops, late = base, 0.0, L.LoopState(), None, 0, []
    for m in range(480):
        now = T0 + timedelta(minutes=m)
        told = {"less": w - shift, "plus": w + shift}.get(arm, w)
        if arm.startswith("curve"):
            target = base + (shift if arm == "curve + shift" else 0.0)
        else:
            first = base + (shift if arm == "start" else 0.0)
            target = L.step(state, L.LoopPass(now, first, w + 3.0, told, PLAN, 0.5, draw, 22.0, 22.0, None, (55.0, None, None), GRID,
                                              True, 2.0, timedelta(seconds=10), written))
            L.landed(state, target, written)
        written = target
        if draw and w > target + 2.0:
            draw, stops = 0.0, stops + 1
        elif not draw and w < target - 2.0 + 1e-9:
            draw = 0.5
        elif draw:
            draw = min(max(draw + 0.05 * (target - w), 0.5), 3.0)
        w += (draw * COP - carry * (w - AIR)) / C / 60
        if m >= 240:
            late.append((draw, w))
    return sum(d for d, _ in late) / len(late), sum(x for _, x in late) / len(late), stops


print("mean draw kW (planned 1.20), water, stops in 8 h")
print(f"{'':44s}{'all open':>22s}{'carry 0.3, shift 3.5 K':>26s}{'carry 0.2, shift 10.5 K':>26s}")
for arm, name in (("curve", "curve target, no shift"), ("curve + shift", "curve target + shift"), ("as it is", "loop, measured water, no shift"),
                  ("less", "loop, water_c less the shift"), ("plus", "loop, water_c plus the shift"), ("start", "loop, the shift on base_c only")):
    print(f"{name:44s}" + "".join("%12.2f %6.1f %3d    " % run(arm, c) for c in (0.4, 0.3, 0.2)))
