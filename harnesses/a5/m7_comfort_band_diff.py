"""Differential: comfort_band.violations at HEAD (git show) vs the working tree, on random option dicts."""
import importlib.util, random, subprocess, sys, types
sys.path.insert(0, "tests/hastub"); sys.path.insert(0, ".")
import custom_components.heatpump_optimizer.comfort_band as new
src = subprocess.run(["git", "show", "HEAD:custom_components/heatpump_optimizer/comfort_band.py"], capture_output=True, text=True, check=True).stdout
old = types.ModuleType("custom_components.heatpump_optimizer._cb_old"); old.__package__ = "custom_components.heatpump_optimizer"
sys.modules[old.__name__] = old
exec(compile(src, "old_comfort_band.py", "exec"), old.__dict__)
from custom_components.heatpump_optimizer import const as c
keys = [k for k in dir(c) if k.startswith("CONF_") and any(t in k for t in ("COMFORT", "DAY_START", "DAY_END", "MIN_TEMP", "MAX_TEMP", "TARGET_TEMP"))]
keys = [getattr(c, k) for k in keys]
rng = random.Random(1); n = diff = sched = 0
SCHED = {c.CONF_COMFORT_TEMP_DAY_WEEKEND, c.CONF_COMFORT_TEMP_NIGHT_WEEKEND, c.CONF_DAY_END_HOUR_WEEKEND, c.CONF_HOLIDAY_COMFORT_DAY, c.CONF_HOLIDAY_COMFORT_NIGHT, c.CONF_HOLIDAY_DAY_END_HOUR}
if "--plant" in sys.argv:  # null control: the holiday pair floored, as the everyday pair is
    new._SCHEDULE_PAIRS = tuple((k, True) for k, _f in new._SCHEDULE_PAIRS)
for _ in range(40000):
    cand = {k: rng.choice([rng.uniform(5, 30), rng.randint(0, 24), "x", None, float("nan")]) for k in rng.sample(keys, rng.randint(0, len(keys)))}
    cur = {k: rng.choice([rng.uniform(5, 30), rng.randint(0, 24)]) for k in rng.sample(keys, rng.randint(0, len(keys)))}
    a = [(v.field, v.code, v.message, v.numbers) for v in old.violations(cand, cur)]
    b = [(v.field, v.code, v.message, v.numbers) for v in new.violations(cand, cur)]
    n += 1; diff += a != b
    sched += any(x[0] in SCHED for x in a)
print(f"RESULT cases={n} differing={diff} schedule_pair_cases={sched} keys={len(keys)}")
