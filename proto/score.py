"""One number per setup: the bill, plus the solver's own comfort terms on the plant's true floors, less the end heat at what it costs to
make again (25th-percentile price; tank at the tank's COP). usage: score.py <tree> <folder of rows.py's TRACKS files>; PYTHONPATH as rows.py.
Comfort is taken once an hour, as in the solves of rows.py; the product has no factor for the step's length, so shorter steps weigh it more."""
import glob, json, sys, dataclasses as dc
import numpy as np, heatpump_optimizer.thermal_model as tm
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
from profiles import house
def comfort(d, every=4):
    p = dc.replace(tm.ThermalParameters.from_config(house(two_zone=d["two"])))
    o = HeatPumpOptimizer(tm.ThermalModel(p), dc.replace(OptimizationConfig.from_mapping(house(two_zone=d["two"])), min_temp=20., target_temp=21., max_temp=23.))
    t = np.array(d["track"] + [[d["up"], d["lo"]]])[::every]; n = len(t) - 1; one = np.ones(n)
    return float(np.sum(o._comfort_terms(t.mean(1), t[:, 0], t[:, 1], 21. * one, 20. * one, 23. * one, one)))
def number(d):
    a, b, c = d["mass"]; q = float(np.percentile(d["prices"][:24], 25))
    held = (a * (d["up"] - 21) + b * (d["lo"] - 21) + c * (d["S"] - 21) + (.2326 * (d["hw"] - 52) if d["hw_min"] else 0.)) / d["cop_room"] + d["C"] * (d["Tb"] - 35) / d["cop_tank"]
    return d["bill"] - q * held, comfort(d)
if __name__ == "__main__":
    R = {}
    for f in glob.glob(sys.argv[2] + "/*.json"):
        d = json.load(open(f)); R.setdefault(d["row"], {})[d["variant"]] = d
    for k, v in sorted(R.items()):
        base = sum(number(v["today"])) if "today" in v else float("nan"); noise = abs(sum(number(v["noise"])) - base) if "noise" in v else float("nan")
        for name in ("today", "noise", "first", "evidence"):
            if name not in v: continue
            d = v[name]; m, c = number(d); w = m + c - base; over = sum(max(0., max(x) - 23.) for x in d["track"]) / 4
            print(f"{k:26s} {name:8s} number {m+c:8.1f} = bill {m:6.1f} + comfort {c:8.1f}  against today {w:+8.1f} (noise {noise:4.1f}) {'WORSE' if w > noise and name not in ('today', 'noise') else '     '}  under 20 C {d['under']:6.1f} Kh  over 23 C {over:5.2f} Kh  starts {d['starts']:2.0f}" + (f"  hot water min {d['hw_min']:.1f}" if d["hw_min"] else "") + (f"  position {d['position']:.1f}" if name in ("evidence") else ""))
