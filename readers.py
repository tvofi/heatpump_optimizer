"""Who takes a room thermostat's setpoint for what the person wants, and what does a room shift teach the curve learner?

One controlled room: wanted 21, air 21.4, our command 23. Control: the thermostat as the person left it, at 21.
Then `FlowCurveBias` fed the curve's own water until it is settled, and water 3 K over it as a room shift makes it, n folds long;
beside it the same with the shift taken off (the control). Run from the root of the tree: PYTHONPATH=tests/hastub python3 readers.py
"""
import os
import sys

sys.path[:0] = [os.path.join(os.getcwd(), "tests"), os.path.join(os.getcwd(), "custom_components")]
from heatpump_optimizer import flow_lift, rooms  # noqa: E402

for shown in (21.0, 23.0):
    got = [rooms.RoomReading("climate.a", 21.4, shown, False, "heat")]
    print(f"thermostat at {shown}: largest_shortfall {rooms.largest_shortfall(got)}, highest_target_c {rooms.highest_target_c(got, 25.0)}")
print("FlowCurveBias: weight of one fold", flow_lift.FLOW_BIAS_ALPHA, "after", flow_lift.FLOW_BIAS_MIN_SAMPLES)
for taken_off in (False, True):
    b, seen = flow_lift.FlowCurveBias(), []
    for _ in range(200):
        b.observe(35.0, 35.0)
    for n in range(1, 97):
        b.observe(38.0 - 3.0 * taken_off, 35.0)
        if n in (12, 24, 48, 96):
            seen.append(f"{n}: {b.bias_k:.2f} K")
    print("  shift taken off" if taken_off else "  shift left in", "; ".join(seen))
