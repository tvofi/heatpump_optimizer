"""(a) a defrost while the clock runs <ahead> days ahead, then the clock is set right; (b) a 60 or 120 min interval, defrost every 90 min. Asks let through after it.
COMMAND: PYTHONPATH=tests/hastub python3 clock.py"""
import sys; sys.path.insert(0, "dev/audit/rounds/round13/D7/s2")
import m3_learner_freeze as M
from datetime import timedelta
M.watch(); KIND = ("metered_space_heat", "store", "ceiling", "space_heat")
def count(r, n, why, step=1, every=0):
    k0 = getattr(r, "k", 0)
    for i in range(n):
        M.ASKS.clear(); r.cycle()
        for _, k, w in M.ASKS:
            if k in KIND: d = why.setdefault(k, [0, 0]); d[w is None] += 1
        for j in range(step):
            r.interval(r.hold(), [("defrost", 10, 16)] if every and r.i % every == every - 1 else [])
H = {"heat_pump_supply_temp_entity": "sensor.supply", "heat_pump_thermal_power_entity": "sensor.heat"}
show = lambda d: {k: f"{v[1]}/{sum(v)}" for k, v in sorted(d.items())}
for days in (0, 400):
    r = M.Rig(**H); count(r, 6, {}); gap = timedelta(days=days); r.t += gap
    r.cycle(); r.interval(r.hold(), [("defrost", 10, 16)]); r.cycle(); r.t += timedelta(minutes=30) - gap
    why = {}; count(r, 96, why); a = r.co._learned.cop_samples
    print(f"CLOCK {days:3d} days ahead at one defrost, right again: two days later let through {show(why)}, cop folds {a}")
for step in (2, 4):
    for every in (0, 3):
        r = M.Rig(**H, optimization_interval=30.0 * step); why = {}; count(r, 100, why, step, every); L = r.co._learned
        print(f"INTERVAL {30 * step} min, defrost every {every * 30} min: {show(why)} house folds {L.house_heat_loss_samples} cop folds {L.cop_samples}")
