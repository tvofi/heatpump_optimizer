"""Mirror of #4655: a both step whose hot-water share is under 5 min is served as space only; its hot-water draw
stays booked. Production solves under duty control. Arg 'null': pump orders its own duties (observe).
Exit 1 when a published plan books hot-water kWh on a step with no hot-water leg."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from extract import load
ns = load("tests/features_plan.py", ["_un_solve"])
dl, om = ns["_ds_legs"], ns["_dsp_om"]
seen = []
base = ns["_UnOpt"]
class Spy(base):
    def optimize(self, *a, **k):
        res = super().optimize(*a, **k)
        s, d = np.asarray(res.power_schedule), np.asarray(res.dhw_power_schedule)
        floor, rule = om._duty_floor(self), om._leg_rule(self)
        legs = dl.plan_legs(s, d, floor, rule, 15)
        lost = [i for i in range(len(d)) if d[i] > 0.05 and s[i] > 0.05 and not any(l[0] == "dhw" for l in legs[i])]
        seen.append((lost, [(round(float(s[i]), 2), round(float(d[i]), 2)) for i in lost], rule.served))
        return res
ns["_un_solve"].__globals__["_UnOpt"] = Spy
duty = "observe" if "null" in sys.argv else "control"
tot = 0.0
for climate, mod, zones in (("winter_cold", "on_off", 1), ("winter_cold", "modulating", 1), ("summer_cool", "modulating", 1),
                            ("winter_mild", "modulating", 1), ("winter_cold", "modulating", 2)):
    ns["_un_solve"](climate, f"{climate.split('_')[0]}_typical", zones, compressor_modulation=mod, pump_duty_mode=duty)
    lost, pairs, served = seen[-1]
    kwh = sum(p[1] for p in pairs) * 0.25 if served else 0.0
    tot += kwh
    print(climate, mod, "served-rule", served, "steps with booked hot water and no hot-water leg:", len(lost), pairs[:5], f"{kwh:.3f} kWh uncommanded")
print(f"total {tot:.3f} kWh")
sys.exit(1 if tot > 1e-6 else 0)
