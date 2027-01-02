"""D17-s1 r_known: do the two findings already on record still reproduce at this baseline?

METRIC: D17-s1-04: plan steps with 0 < power < heat_pump_min_power, modulation on_off; D17-s2-02: plan keys that differ
between outdoor sensor 8 C and -12 C under one forecast. RUN: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s1/r_known.py
NULL CONTROL: modulating arm. BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig, asyncio
from b_sweep import find
from l_seeded import entry, go
from f_pages import step
k, s = find(step(rig.new_flow(rig.BASE_DATA, {})[0], "thermal_model"), "compressor_modulation"); print("values", s.config["options"])
for v in [x["value"] if isinstance(x, dict) else x for x in s.config["options"]]:
    e = entry("thermal_model", "compressor_modulation", v, {"heat_pump_min_power": 2.0}, {}); h, c, d = go(e, {}); p = [a + b for a, b in zip(d["horizon"]["space_power"], d["horizon"]["dhw_power"])]
    print(f"RESULT sub_min_steps_{v}={sum(0.05 < x < 1.95 for x in p)} count")
o = []
for t in ("8", "-12"):
    e = entry("comfort", None, None, {}, {}); h, c, d = go(e, {"sensor.outdoor": t}); o.append([round(x, 2) for x in d["horizon"]["outdoor"]]); print(t, o[-1][:8], o[-1][8:12], round(d["predicted_cost"], 2))
print(f"RESULT outdoor_steps_moved={sum(a != b for a, b in zip(*o))} count"); print(f"RESULT thread_factor={rig.thread_factor()}"); print(f"RESULT load1={rig.load1()}")
