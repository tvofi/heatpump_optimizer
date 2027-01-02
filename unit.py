"""What the learnt shift does in the same hours: python3 ../h/unit.py from a tree's root (PYTHONPATH=custom_components:tests/hastub)."""
import sys; sys.path[:0] = ["custom_components", "tests/hastub"]
from heatpump_optimizer import valve_store as V


def day(error, set_k, curve=40.0, tank=46.0, n=48):
    sh, out = V.ValveCurveShift(), []
    for k in range(n):
        sh.observe(min(tank, curve + set_k) + error, tank, (20.0,), 21.0, curve, mode="manual", max_flow_c=60.0, now_h=k / 4)
        out.append(sh.current(k / 4)); tank = max(tank - 1.0, curve + out[-1])
    return min(out), max(out), out[-1], tank


s = V.ValveCurveShift(); s.observe(28.0, 30.0, (20.0,), 23.0, 40.0, mode="manual", max_flow_c=60.0, now_h=0.0)
print("one reading, outlet 28, tank 30, curve 40: shift", s.shift_k)
s = V.ValveCurveShift(); s.observe(29.0, 30.0, (20.0,), 23.0, 40.0, mode="manual", max_flow_c=60.0, now_h=0.0)
print("one reading, outlet 29, tank 30, curve 40: shift", s.shift_k)
print("twelve hours, tank 46 C cooling 1 K a quarter to the believed curve; lowest, highest, last shift, last tank")
for set_k in (0.0, -8.0, 5.0):
    for error in (0.0, -1.0, -2.0, -3.0, -5.0, 2.0):
        print(f"  valve {set_k:+.0f} K, probe {error:+.0f} K: " + " ".join(f"{x:+6.1f}" for x in day(error, set_k)))
