"""curve.py: a house with a commanded heat curve and a learned lowering of 2 K; its room stands 0.3 K under the comfort floor from hour 0 of a frost spell.
How many hours until the learner gives the lowering up? by minutes between defrosts (6 minutes each, +1 C), interval 30 or 60."""
import sys, os
sys.argv = ["x", "power45", "1"]
sys.path[:0] = ["tests", "custom_components", os.path.dirname(os.path.abspath(__file__))]
import season as S, numpy as np
from datetime import timedelta
from heatpump_optimizer.coordinator import dt_util
def run(period, step, seed, sensor=True, days=2):
    h = S.House(period=0, optimization_interval=float(step), curve_learning_enabled=True, heat_curve_displace_entity="number.displace", **({} if sensor else {"heat_pump_defrost_entity": None}))
    h.out = 1.0; L = h.co._learned; rng = np.random.default_rng(seed); nxt = int(rng.integers(0, max(period, 1))) if period else 10**9
    import heatpump_optimizer
    for i in range(3): h.cycle(); h.mean = 1.5; h.t += timedelta(minutes=step)
    L.curve_learner.bias = -2.0; t0 = h.t
    for i in range(days * 1440 // step):
        for m in range(step):
            mm = i * step + m
            if mm == nxt: h.flag("defrost", True, h.t + timedelta(minutes=m, seconds=20))
            if mm == nxt + 6: h.flag("defrost", False, h.t + timedelta(minutes=m, seconds=20)); nxt += period + int(rng.integers(-3, 4))
        h.t += timedelta(minutes=step)
        h.state = S.replace(h.state, room_temperature=FLOOR - 0.3)
        h.cycle()
        if L.curve_learner.bias == 0.0: return (h.t - t0).total_seconds() / 3600
    return float("inf")
h = S.House(period=0); FLOOR = min(float(h.co._ctx._opt_config.get_temp_bounds(x)[0]) for x in range(24))
for step in ((int(os.environ["STEP"]),)):
    for period in (0, 30, 35, 40, 45, 60):
        r = [run(period, step, s) for s in range(int(os.environ.get("N","10")))]
        print(f"{step} min, defrost every {period:2d}: hours, median {np.median(r):.1f}, worst {max(r):.1f}, never in two days {sum(x == float("inf") for x in r)} of {len(r)}", flush=True)

